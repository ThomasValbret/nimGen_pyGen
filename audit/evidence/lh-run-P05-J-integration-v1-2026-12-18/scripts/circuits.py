"""Executable intervention scenarios combining the unchanged upstream functions."""
from copy import deepcopy
from dataclasses import asdict
from fractions import Fraction

from ledger import Ledger, MAX_INT, QUANTUM, canonical, require, sha, stamp
from trace import Trace


class Checks:
    def __init__(self):
        self.rows = []

    def eq(self, name, actual, expected):
        self.rows.append({"test": name, "pass": actual == expected, "actual": actual, "expected": expected})

    def reject(self, name, action, state, message=None):
        before = canonical(state())
        try:
            action()
        except (ValueError, KeyError) as exc:
            observed = str(exc)
            self.eq(name, [message is None or message in observed, canonical(state()) == before], [True, True])
            self.rows[-1]["rejection"] = observed
        else:
            self.eq(name, "accepted", "rejected")

    def total(self):
        return sum(row["pass"] for row in self.rows), len(self.rows)


def new_transport(h, cargo, amount=2, capacity=2):
    return h.Transport(0, {"ab": h.Link("a", "b", capacity, 1, 2, 0),
                           "bc": h.Link("b", "c", capacity, 2, 3, 0)},
                       {cargo: ("a", amount)}, {}, 20)


def access_links(transport):
    return [(edge.start, edge.end, edge.duration) for edge in transport.links.values() if edge.available]


def rules(actor, purpose, target):
    scope = [[purpose, "j", target]]
    mandate = {"principal": "registry", "agent": actor, "scope": scope, "start": 0,
               "end": 10 * QUANTUM, "parent": None, "root_authorized": True}
    right = {"id": target, "subject": actor, "jurisdiction": "j", "status": "recognized",
             "start": 0, "end": 10 * QUANTUM}
    return {"start": 0, "end": 10 * QUANTUM, "scope": scope}, {"m": mandate}, [right]


def authorize(g, actor, purpose, target, tick, rule, mandates, rights):
    now = tick * QUANTUM
    return (target in g.rights_at(rights, actor, now, "j")
            and g.competence(rule, mandates, "m", actor, purpose, "j", target, now))


def market_circuit(ref, contracts, ck, *, closed, revoked, late_revoke, observe, reverse=False,
                   cash=10, stock=2, quantity=2, price=3, closure_tick=1, reopen_tick=2, compact=True):
    market, g, h, d, xw = (ref[key] for key in ("market_fixture", "g", "h", "d", "xw"))
    name = f"market/{int(closed)}/{int(revoked)}/{int(late_revoke)}/{int(observe)}/{int(reverse)}"
    if not compact:
        name += "/detail"
    trace = Trace(name, contracts)
    rule, mandates, rights = rules("b", "purchase", "food")
    book = market.open_book(cash, stock)
    ledger = Ledger({"book": ("F", "book/X", book),
                     "mandate": ("G", "institutional-record", {"version": 0, "mandates": mandates}),
                     "transport": ("H", "custody/food", None)})
    order = {"id": "o1", "buyer": "b", "seller": "s", "currency": "X",
             "good": "food", "qty": quantity, "price": price, "authorized": True}
    competing = order | {"id": "o2", "buyer": "c", "qty": quantity}
    orders = [competing, order] if reverse else [order, competing]
    permit = authorize(g, "b", "purchase", "food", 0, rule, mandates, rights)
    right_node = trace.node("G.right", 0, permit)
    candidate = market.propose(book, orders, ["o1", "o2"])
    ck.eq(name+"/tie_without_policy", market.propose(book, orders)["status"], "nonunique")
    ck.eq(name+"/priority", list(candidate["selected"]), ["o1"])
    proposed_book = market.commit_batch(book, "reserve", QUANTUM, orders, candidate, ["o1", "o2"])
    p = ledger.proposal("reserve", 0, {"book": proposed_book}, {"book": "F"}, {"book": "book/X"},
                        read=("mandate",), horizon=1)
    if revoked:
        new = g.revoke(ledger.read("mandate"), 0, "m", "registry", 0, 3 * QUANTUM, "emit")
        gp = ledger.proposal("revoke", 0, {"mandate": new}, {"mandate": "G"}, {"mandate": "institutional-record"})
        ledger.commit(gp, stamp(0))
        ck.reject(name+"/stale_authorization", lambda: ledger.commit(p, stamp(1)), ledger.snapshot, "stale")
        ck.eq(name+"/normative_before_notice", [authorize(g, "b", "purchase", "food", 1, rule, new["mandates"], rights),
              new["mandates"]["m"]["notice_at"]], [False, 3 * QUANTUM])
        ck.eq(name+"/no_reservation", ledger.read("book")["orders"], {})
        return {"status": "refused", "state": ledger.snapshot()}, trace

    ledger.commit(p, stamp(1), add={"id": "settle:o1", "key": "book", "due_us": 4 * QUANTUM})
    reserved = trace.node("F.reserve", 1, {"order": "o1", "quantity": quantity}, right_node)
    require(permit, "fixture rights")
    transport = new_transport(h, "o1", quantity, quantity)
    transport, admission = transport.admit("o1", ("ab","bc"), permit)
    ck.eq(name+"/admission_and_unique_custody", [admission, list(transport.trips), transport.custody],
          ["committed", ["o1"], {}])
    _, refused = transport.admit("o1", ("ab","bc"), permit)
    ck.eq(name+"/double_admit", refused, "custody")
    rival = h.Transport(transport.tick, transport.links, {"o2": ("a", 1)}, transport.trips, transport.energy)
    ck.eq(name+"/transport_contention", rival.admit("o2", ("ab","bc"), True)[1], "capacity")
    book = market.step(ledger.read("book"), "dispatch", 1, QUANTUM, "o1", "dispatch", True)
    p = ledger.proposal("dispatch", 1, {"book": book, "transport": asdict(transport)},
                        {"book": "F", "transport": "H"}, {"book": "book/X", "transport": "custody/food"}, microstep=1)
    ledger.commit(p, stamp(1, microstep=1))
    dispatch = trace.node("H.dispatch", 1, {"energy": transport.energy, "remaining": 3}, reserved)
    view = None
    trace_step = dispatch
    saved = None
    for tick in range(1, 5):
        h_tick = tick - 1
        if closed and h_tick == closure_tick:
            transport = transport.toggle("bc", False)
        if closed and h_tick == reopen_tick:
            transport = transport.toggle("bc", True)
        if late_revoke and tick == 2:
            new = g.revoke(ledger.read("mandate"), 0, "m", "registry", tick*QUANTUM, 4*QUANTUM, "emit")
            gp = ledger.proposal("late-revoke", tick, {"mandate": new}, {"mandate": "G"},
                                 {"mandate": "institutional-record"})
            ledger.commit(gp, stamp(tick))
            ck.eq(name+"/late_right_changes_future", authorize(g,"b","purchase","food",tick,rule,new["mandates"],rights), False)
        if observe or h_tick == reopen_tick:
            before = sha(asdict(transport))
            view = xw.observe_service((quantity, quantity), quantity, access_links(transport), ["a"], "c")
            ck.eq(name+"/passive_"+str(tick), sha(asdict(transport)), before)
            if h_tick == reopen_tick:
                trace.node("Xw.access", tick, view, trace_step)
                saved = [view["access_times"]["a"], transport.trips["o1"].remaining, tick]
        transport = transport.advance()
        ck.eq(name+"/conservation_"+str(tick), transport.mass(), quantity)
        hp = ledger.proposal(f"progress-{tick}", tick, {"transport": asdict(transport)},
                             {"transport": ledger.cells["transport"]["owner"]},
                             {"transport": "custody/food"}, microstep=3)
        ledger.commit(hp, stamp(tick, microstep=3))
        trace_step = trace.node("H.advance", tick, {"remaining": (transport.trips["o1"].remaining
                               if "o1" in transport.trips else None), "custody": transport.custody}, trace_step)
        if closed and compact and tick == closure_tick + 1:
            before = sha(ledger.snapshot())
            ck.reject(name+"/partial_authority_transfer",
                      lambda: ledger.partition_at_boundary(["book", "transport"], tick, {"book": "F@compact"}, 4),
                      ledger.snapshot, "omitted")
            ck.eq(name+"/transfer_refusal_is_atomic", sha(ledger.snapshot()), before)
            packet = ledger.partition(["book"])
            contaminated = deepcopy(packet)
            contaminated["residual"]["book"] = packet["anchors"]["book"]
            ck.reject(name+"/R1_duplicate", lambda: Ledger.restore(contaminated), ledger.snapshot, "duplicate")
            restored = Ledger.restore(packet)
            ck.eq(name+"/R1_exact_partition_roundtrip", sha(restored.snapshot()), before)
            ck.reject(name+"/stale_multikey_transfer",
                      lambda: ledger.transfer({"book": ledger.version("book"), "transport": [0, 0]},
                                              {"book": "F@compact", "transport": "H@compact"}, stamp(tick, microstep=4)),
                      ledger.snapshot, "stale")
            pending = deepcopy(ledger.pending)
            commitment = deepcopy(ledger.read("book"))
            ledger.partition_at_boundary(["book","transport"], tick, {"book":"F@compact","transport":"H@compact"},4)
            ck.eq(name+"/pending_across_transfer", [ledger.pending, ledger.read("book")], [pending, commitment])
        if "o1" in transport.custody:
            break

    arrival = tick + 1
    ck.eq(name+"/due_from_progress", arrival, 5 if closed else 4)
    ck.eq(name+"/civil_snapshot_vs_arrival", saved[:2], [3, 2 if closed else 1])
    before = ledger.read("book")
    finished = market.step(before, "settle", before["version"], arrival*QUANTUM, "o1", "deliver", True)
    fp = ledger.proposal("settle", arrival, {"book": finished}, {"book": ledger.cells["book"]["owner"]},
                         {"book": "book/X"}, read=("transport",))
    ledger.commit(fp, stamp(arrival), finish="settle:o1")
    ck.eq(name+"/replay_not_double_settle", ledger.commit(fp, stamp(arrival), finish="settle:o1"), "duplicate")
    ck.eq(name+"/settled_once_and_separate_units", [finished["money"]["b|X"], finished["money"]["s|X"],
          finished["money"]["b|Y"], finished["stock"]["b|food"]], [cash-quantity*price, quantity*price, 9, quantity])
    f = trace.node("F.delivery", arrival, {"paid": quantity*price, "arrival": arrival}, trace_step, reserved)
    c = d.ration(cash, [price], [quantity], [finished["stock"]["b|food"]], "priority")
    group = d.project_group({"accounts": finished["money"], "members": ["b"], "obligations": ledger.pending})
    trace.node("D.consume", arrival, {"ration": c, "obligations": group["obligations"]}, f)
    ck.eq(name+"/household_consumes_once", [c["quantity"], c["stock_remaining"], group["obligations"]],
          [[quantity], [0], 0])
    return {"arrival": arrival, "book": finished, "state": ledger.snapshot(), "civil_sample": saved,
            "ration": c}, trace


def house_circuit(ref, contracts, ck, *, mandate=True, time=True, piece=True, route=True,
                  care_window=3, supply=2, amount=1, delay=2):
    a,d,e,h,g = (ref[key] for key in ("a","d","e","h","g"))
    name = f"care/{int(mandate)}{int(time)}{int(piece)}{int(route)}"
    trace = Trace(name, contracts)
    need = trace.node("A.need", 0, {"functional_deficit": "assistance", "quantity": amount})
    rule, mandates, rights = rules("helper","care","pat")
    permission = mandate and authorize(g,"helper","care","pat",0,rule,mandates,rights)
    auth = trace.node("G.right", 0, permission)
    tasks = d.care_tasks({"assistance": amount}, {"assistance":{"skill":"care","minutes":1}})
    agent = {"uid":"helper","skills":["care"],"blocked":[] if time else [(0,10)],"horizon":10}
    request = {"uid":"care01","start":care_window,"end":care_window+tasks[0]["minutes"],"skill":"care",
               "kind":"care","priority":1,"authorized":permission}
    allocation = d.allocate_exact({"uid":"house","kind":"household","members":["helper"]}, [agent], [request])
    agenda = trace.node("D.care", 0, allocation, need, auth)
    trans = new_transport(h, "care-kit", supply if piece else amount, capacity=supply)
    if not route:
        trans = trans.toggle("bc",False)
    trans, refusal = trans.admit("care-kit", ("ab","bc"), piece)
    move = trace.node("H.dispatch", 0, {"decision":refusal}, agenda)
    for tick in range(1,care_window+1):
        trans = trans.advance()
        move = trace.node("H.advance",tick,{"mass":trans.mass(),"at_c":trans.custody.get("care-kit")==("c",supply)},move)
    received = int(trans.custody.get("care-kit")==("c",supply))
    people=e.init_state()
    people=e.transition(people,{"id":"enter","uid":"pat","kind":"entry","tick":0,"residence":"a"})
    projected=deepcopy(people)
    if received:
        projected["people"]["pat"]["location"]="c"
    residents = e.count_residents(projected,"a")
    physical = e.count_physical(projected,"c")
    presence = trace.node("E.present",care_window,{"registered_a":residents,"physical_c":physical},move)
    ledger=Ledger({"body":("A","care/receipt",{"effects":0,"stock":0})})
    should_treat=mandate and time and piece and route
    ck.eq(name+"/residence_is_distinct",[residents,physical],[1,int(piece and route)])
    ck.eq(name+"/care_allocation",bool(allocation["assigned"]),mandate and time)
    if not should_treat:
        ck.reject(name+"/care_requires_all",lambda:a.care_proposal(
            {"lot":supply if received else 0,"received":0}, amount,
            consented=True, authorized=permission, staff_available=bool(allocation["assigned"]),
            now_tick=care_window*QUANTUM, delay_tick=delay*QUANTUM),ledger.snapshot)
        ck.eq(name+"/need_remains_open",[ledger.read("body")["effects"],bool(allocation["uncovered"])],
              [0,not(mandate and time)])
        return {"uncovered_effect": True, "refusal":refusal, "schedule":allocation},trace

    result=a.care_proposal({"lot":supply,"received":0},amount,consented=True,authorized=permission,
                           staff_available=True,now_tick=care_window*QUANTUM,delay_tick=delay*QUANTUM)
    ck.eq(name+"/stock_conservation",sum(result["ledger"].values()),supply)
    due = result["due_tick"] // QUANTUM
    p=ledger.proposal("care",care_window,{"body":{"effects":0,"stock":amount}},
                      {"body":"A"},{"body":"care/receipt"})
    ledger.commit(p,stamp(care_window),add={"id":"effect","key":"body","due_us":result["due_tick"]})
    care=trace.node("A.care",care_window,{"due_us":result["due_tick"]},agenda,presence,move)
    ep=ledger.proposal("effect",due-1,{"body":{"effects":1,"stock":0}},
                       {"body":"A"},{"body":"care/receipt"})
    ck.reject(name+"/early_effect",lambda:ledger.commit(ep,stamp(due-1),finish="effect"),ledger.snapshot,"pending")
    ledger.partition_at_boundary(["body"],due-1,{"body":"A@compact"})
    ck.eq(name+"/pending_after_change",[ledger.read("body")["effects"],ledger.pending["effect"]["due_us"]],
          [0,result["due_tick"]])
    residual=int(a.stock_balance(ledger.read("body")["stock"],0,amount))
    support_effect=a.delayed_effect(delay,1,delay,1)
    ep=ledger.proposal("effect",due,{"body":{"effects":int(support_effect),"stock":residual}},
                       {"body":"A@compact"},{"body":"care/receipt"})
    ledger.commit(ep,stamp(due),finish="effect")
    trace.node("A.effect",due,ledger.read("body"),care)
    ck.eq(name+"/effect_once", [ledger.commit(ep,stamp(due),finish="effect"),ledger.read("body"),ledger.pending],
          ["duplicate",{"effects":1,"stock":0},{}])
    return {"uncovered_effect":False,"body":ledger.read("body"),"person":projected["people"]["pat"],"state":ledger.snapshot()},trace


def learning_circuit(ref, contracts, ck, *, rights=True, budget=True, equipment=True, cancel=False,
                     pause=False, observe=False, prior=Fraction(1,4), feedback=Fraction(3,4), weight=Fraction(1,2)):
    g,i,b,d,ic = (ref[key] for key in ("g","i","b","d","i_complement"))
    name=f"learning/{int(rights)}{int(budget)}{int(equipment)}{int(cancel)}{int(pause)}{int(observe)}"
    trace=Trace(name,contracts)
    rule,mandates,recognized=rules("learner","practice","seat")
    ok=rights and authorize(g,"learner","practice","seat",0,rule,mandates,recognized)
    consent=trace.node("G.right",0,ok)
    spots=i.places([1,int(budget),int(equipment)])
    ranked=["learner","alternate"]
    enrolled=i.enroll(ranked,ranked,spots) if ok else ()
    initial=trace.node("I.capacity",0,{"places":spots,"enrolled":list(enrolled)},consent)
    ledger=Ledger({"seat":("I","reservation",[]),"score":("B","fixture/score",float(prior))})
    may_complete=bool(enrolled) and not cancel
    if enrolled:
        order={"uid":"seat1","quantity":1,"authorized":True,"start":1,"end":5}
        value=d.reserve([],order,spots)
        attempt=ledger.proposal("enroll",0,{"seat":value},{"seat":"I"},{"seat":"reservation"})
        ledger.commit(attempt,stamp(0))
        ck.reject(name+"/double_allocation",lambda:d.reserve(value,order|{"uid":"other"},spots),ledger.snapshot,"capacity")
    if cancel and enrolled:
        canceled=ledger.proposal("cancel",1,{"seat":[]},{"seat":"I"},{"seat":"reservation"})
        ledger.commit(canceled,stamp(1))
    segments=[(1,1),(2,0),(1,1)] if pause else [(2,1)]
    threshold=Fraction(2)
    due=1+int(i.active_crossing(segments,threshold))
    hazard={"remaining":str(threshold),"elapsed":"0","event_time":None}
    for dt,rate in segments:
        hazard=ic.advance_hazard(hazard,dt,rate)
    ck.eq(name+"/same_hazard_crossing_two_parents",int(hazard["event_time"]),due-1)
    ck.eq(name+"/pause_preserves_crossing",due,5 if pause else 3)
    current=ledger.read("score")
    if observe:
        before=sha(ledger.snapshot())
        ledger.read("seat")
        ledger.read("score")
        ck.eq(name+"/observation_purity",sha(ledger.snapshot()),before)
    if not may_complete:
        ck.eq(name+"/no_completed_practice",[ledger.read("score"),"learn" in ledger.committed],
              [float(prior),False])
        return {"score":current,"completed":False,"enrolled":list(enrolled),"due":None},trace
    active=i.eligible([ok,budget,equipment], bool(ledger.read("seat")))
    require(active,"practice must be eligible at execution")
    receipt=trace.node("I.practice",due,{"practice":"completed","due":due},initial)
    stale=ledger.proposal("stale-learn",due,{"score":float(prior)},{"score":"B"},{"score":"fixture/score"},read=("seat",))
    ledger.partition_at_boundary(["seat"],due,{"seat":"I@compact"},0)
    ck.reject(name+"/no_stale_seat_after_handoff",lambda:ledger.commit(stale,stamp(due)),ledger.snapshot,"stale")
    observed=b.learn(current,float(feedback),float(weight))
    expected=(1-weight)*prior+weight*feedback
    p=ledger.proposal("learn",due,{"score":observed},{"score":"B"},{"score":"fixture/score"},read=("seat",),microstep=1)
    ledger.commit(p,stamp(due,microstep=1))
    learned=trace.node("B.learning",due,{"score":observed,"version":ledger.version("score")},receipt)
    after=ic.local_capability(["method"],["method"] if ledger.read("score")>=0.5 else [],equipment,ok)
    ck.eq(name+"/downstream_typed_capability",after["executable"],["method"] if expected>=Fraction(1,2) else [])
    trace.node("F/H.use",due,after,learned)
    trace.node("I.capacity",due+1,{"eligible_follow_on":ledger.read("score")>=0.5},learned)
    ck.eq(name+"/single_feedback",[ledger.read("score"),ledger.commit(p,stamp(due,microstep=1))],
          [float(expected),"duplicate"])
    return {"score":observed,"completed":True,"enrolled":list(enrolled),"due":due,"state":ledger.snapshot()},trace


def civil_circuit(ref, contracts, ck, *, observe=False, allowed=True, conflicting=False,
                  case="civil-case-1", effective=3, notification_due=5):
    xp,c,cd,g,d,b=(ref[key] for key in ("xp","c","c_delta","g","d","b"))
    name=f"civil/{int(observe)}{int(allowed)}{int(conflicting)}"
    trace=Trace(name,contracts)
    token={"holder":"p","purpose":"activity","start":0,"end":2,"revoked":not allowed}
    can_act=xp.permission(token,"p","activity",0)
    option=xp.decide(True,can_act,2,1)
    choice=trace.node("B.option",0,option)
    if not can_act:
        ck.eq(name+"/permission_changes_option",option["selected"],"wait")
        return {"executions":0,"choice":"wait"},trace
    slots=d.reserve([],{"uid":"action","quantity":1,"authorized":True,"start":0,"end":1},1)
    activity=trace.node("D.activity",0,slots,choice)
    ck.eq(name+"/time_not_double_counted",b.available(5,[(0,1),(0,1)]),4)
    received=c.Receipt("event","g","reported-activity","civil",True,1,2)
    ck.reject(name+"/pre_delivery",lambda:c.evidence_accept((),received,1),lambda:{})
    reports,new=c.evidence_accept((),received,2)
    copied,unique=c.evidence_accept(reports,received,2)
    ck.eq(name+"/same_origin",[len(copied),new,unique],[1,True,False])
    receive=trace.node("C.receive",2,{"new":new,"key":list(received.key())},activity)
    if conflicting:
        other=c.Receipt("event","g","reported-activity","civil",False,1,2)
        ck.reject(name+"/conflicting_content",lambda:c.evidence_accept(reports,other,2),lambda:{"count":len(reports)},"conflicting")
    packet=trace.node("Xp.report",2,{"case":case,"provenance":list(received.key())},receive)
    prepared=g.case_service([{"id":case,"arrival":2*QUANTUM,"remaining":1}],1,2*QUANTUM)
    ck.eq(name+"/single_case_completion",prepared["completed"],[case])
    ledger=Ledger({"case":("G","case/register",{"executions":0,"decisions":0})})
    p=ledger.proposal("case-decision",2,{"case":{"executions":0,"decisions":1}},{"case":"G"},{"case":"case/register"})
    ledger.commit(p,stamp(2),add={"id":"execute","key":"case","due_us":effective*QUANTUM})
    decision=trace.node("G.process",2,ledger.read("case"),packet)
    if observe:
        before=sha(ledger.snapshot())
        ck.eq(name+"/projection_is_pending",xp.pending_projection([{"kind":"decision","case":case,"due":effective,"end":6}]),
              [(case,effective,6)])
        ck.eq(name+"/no_active_observation",before,sha(ledger.snapshot()))
    ledger.partition_at_boundary(["case"],effective,{"case":"G@detail"})
    x=ledger.proposal("case-execute",effective,{"case":{"executions":1,"decisions":1}},
                      {"case":"G@detail"},{"case":"case/register"},microstep=1)
    ledger.commit(x,stamp(effective,microstep=1),finish="execute")
    ck.eq(name+"/execute_only_once",ledger.commit(x,stamp(effective,microstep=1),finish="execute"),"duplicate")
    notice=c.Receipt("decision","p","effective","civil",True,effective,notification_due)
    ck.reject(name+"/no_early_notification",lambda:c.evidence_accept((),notice,effective),ledger.snapshot,"premature")
    notes,received_now=c.evidence_accept((),notice,notification_due)
    observed=cd.Observation("decision","p","effective","civil",True,notification_due,"case-cluster")
    ck.reject(name+"/C_complement_refuses_early",lambda:cd.accept((),observed,effective),ledger.snapshot,"premature")
    ledger_c, admissible=cd.accept((),observed,notification_due)
    duplicate, second_weight=cd.accept(ledger_c,observed,notification_due)
    related=cd.Observation("forward","p","effective","civil",True,notification_due,"case-cluster")
    related_receipts, adds_independent=cd.accept(ledger_c,related,notification_due)
    ck.eq(name+"/C_complement_provenance",
          [admissible,len(duplicate),second_weight,len(related_receipts),adds_independent],[True,1,False,2,False])
    ck.eq(name+"/normative_vs_known",[ledger.read("case")["executions"],received_now,len(notes)],[1,True,1])
    notify=trace.node("G.notify",notification_due,{"known":True,"effective":effective},decision)
    final=trace.node("C.receive",notification_due,{"received_notice":True},notify)
    trace.node("B.option",notification_due+1,{"new_view":"notified"},final)
    return {"executions":1,"choice":"activity","notice_at":notification_due,"case":ledger.read("case"),"state":ledger.snapshot()},trace


def contract_negatives(ck):
    ledger=Ledger({"x":("host","Q:food",2),"y":("host","Q:food",0)})
    proposal=ledger.proposal("move",0,{"x":1,"y":1},{"x":"host","y":"host"},{"x":"Q:food","y":"Q:food"})
    ck.reject("guard/wrong-phase",lambda:ledger.commit(proposal,stamp(0,"resolve")),ledger.snapshot,"phase")
    wrong=ledger.proposal("bad",0,{"x":1},{"x":"host"},{"x":"X:currency"})
    ck.reject("guard/wrong-unit",lambda:ledger.commit(wrong,stamp(0)),ledger.snapshot,"unit")
    wrong=ledger.proposal("bad",0,{"x":MAX_INT+1},{"x":"host"},{"x":"Q:food"})
    ck.reject("guard/overflow",lambda:ledger.commit(wrong,stamp(0)),ledger.snapshot,"integer")
    wrong=ledger.proposal("bad",0,{"x":1},{"x":"stranger"},{"x":"Q:food"})
    ck.reject("guard/wrong-owner",lambda:ledger.commit(wrong,stamp(0)),ledger.snapshot,"owner")
    ck.reject("guard/expired",lambda:ledger.commit(proposal,stamp(1)),ledger.snapshot,"expired")
    conflict=ledger.proposal("move",0,{"x":0,"y":2},{"x":"host","y":"host"},{"x":"Q:food","y":"Q:food"})
    ledger.commit(proposal,stamp(0))
    ck.reject("guard/conflicting-occurrence",lambda:ledger.commit(conflict,stamp(0)),ledger.snapshot,"conflicting")
    overlap=ledger.proposal("next",1,{"x":0,"y":2},{"x":"host","y":"host"},{"x":"Q:food","y":"Q:food"})
    late=ledger.proposal("overlap",1,{"x":1},{"x":"host"},{"x":"Q:food"})
    ledger.commit(overlap,stamp(1))
    ck.reject("guard/overlapping-stale-proposal",lambda:ledger.commit(late,stamp(1)),ledger.snapshot,"stale")
    ck.eq("guard/balance_no_double_write",[ledger.read("x"),ledger.read("y")],[0,2])


def authority_checks(ck, matrix):
    """Apply the common boundary to every multi-producer schema, under synthetic bindings."""
    for row in matrix:
        uid = row["uid"]
        if row["role"] == "READ_ONLY_PROJECTION":
            ledger = Ledger({"snapshot": ("owner", "relation", {"value": 2, "epoch": 1})})
            views = [ledger.read("snapshot") for _ in row["mechanisms"]]
            views[0]["value"] = -1
            ck.eq(uid+"/projection_has_no_commit_authority",ledger.read("snapshot"),{"value":2,"epoch":1})
            ck.eq(uid+"/sources_coherent_same_snapshot",len({sha(view) for view in views[1:]}),1)
            for mech in row["mechanisms"]:
                p=ledger.proposal(mech,0,{"snapshot":{"value":3}},{"snapshot":mech},{"snapshot":"relation"})
                ck.reject(uid+"/projector_cannot_write/"+mech,lambda:ledger.commit(p,stamp(0)),ledger.snapshot,"owner")
            continue
        ledger=Ledger({"target": ("owner","relation",{"state":"prior"})})
        updates = [ledger.proposal(f"proposal:{mech}",0,{"target":{"state":mech}},
                   {"target":"owner"},{"target":"relation"}) for mech in row["mechanisms"]]
        for mech in row["mechanisms"]:
            p=ledger.proposal(f"direct:{mech}",0,{"target":{"state":mech}},
                              {"target":mech},{"target":"relation"})
            ck.reject(uid+"/callee_cannot_commit/"+mech,lambda:ledger.commit(p,stamp(0)),ledger.snapshot,"owner")
        # A supplied explicit winner is a test of the boundary, not a production priority.
        ledger.commit(updates[0],stamp(0))
        for p in updates[1:]:
            ck.reject(uid+"/stale_after_single_commit/"+p.occurrence,lambda:ledger.commit(p,stamp(0)),ledger.snapshot,"stale")
        ck.eq(uid+"/one_version",[ledger.cells["target"]["version"],len(ledger.committed)],[1,1])
