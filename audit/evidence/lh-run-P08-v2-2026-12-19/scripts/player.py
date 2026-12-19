"""Paired executable P07 actions with a durable question known to the actor."""
from dataclasses import replace
import importlib.util
import json
from pathlib import Path
import resource
import sys

from store import Store, canonical, state_hash
from workload import clocked


def run(base, p07, qualify, scratch, checks, repetitions):
    sys.path[:0] = [str(base), str(p07 / "scripts"), str(qualify / "scripts")]
    from incarnation import Game, Mandate, Refusal, Session
    from session import new_session
    from worldfit.social_life import SocialWorld

    def snapshot(game):
        return game.save_world()

    def move_to(game, tick):
        while game.tick < tick:
            game.step()

    def history(world, actor):
        return world["environment"]["social_life"]["knowledge"][actor]

    def events(world):
        return {event["id"]:event for event in world["events"]}

    def find_claim(world, actor, sender, after):
        return next((record for record in history(world,actor) if record["tick"] >= after
                     and record["source"]==sender and record["proposition"]=="declared_schedule"),None)

    lead_session=new_session(base,"p08-v2-late-inquiry","foyer")
    lead_session.submit("social.ask",{"target":lead_session.other})
    move_to(lead_session.game,4)
    past=snapshot(lead_session.game)
    prior=find_claim(past,lead_session.actor,lead_session.other,0)
    if prior is None:
        raise ValueError("published action produced no initial observation for the selected seed")
    past_fact=events(past)[prior["source_event"]]
    move_to(lead_session.game,prior["tick"]+48)
    frozen=snapshot(lead_session.game)
    if prior["id"] not in {e["id"] for e in lead_session.game.view(lead_session.session)["received"]}:
        raise ValueError("historical testimony no longer available to the actor")

    focal=lead_session.actor
    other=lead_session.other
    at=lead_session.game.tick
    ident=f"p08-v2-inquiry-fixture-{at}"
    intent={"id":ident,"actor":focal,"role":"direct","verb":"social.ask",
            "time":at,"knowledge":[prior["id"]],"args":{"target":other}}
    mandate=Mandate(other,focal,"social.ask",at,at+1,other)

    def fresh(world):
        return Game(SocialWorld.from_snapshot(world))

    # Knowledge validation is against the actual actor view. The authored evidence id is
    # stored in the input book and the answer carries its separate causal parent.
    wrong=intent | {"knowledge":[past_fact["id"]]}
    before_hash=state_hash(frozen)
    for name, request, permission in (
        ("hidden-source",wrong,mandate),("revoked",intent | {"role":"delegated","knowledge":[]},replace(mandate,end=at))
    ):
        candidate=fresh(frozen)
        try:
            candidate.step([(Session(other if name=="revoked" else focal),request)],mandates=[permission])
        except Refusal as exc:
            checks(f"{name}/refusal-is-atomic",state_hash(snapshot(candidate))==before_hash,True)
            checks(f"{name}/reason-sensitive",("information" if name=="hidden-source" else "mandat") in str(exc),True)
        else:
            raise ValueError(f"{name} unexpectedly admitted")

    live=fresh(frozen)
    accepted, admission_cost=clocked(lambda: live.step([(Session(focal),intent)],mandates=[mandate]))
    checks("inquiry/real-P07-act-admitted",accepted["admitted"],[ident])
    inflight=snapshot(live)
    messages=inflight["environment"]["social_life"]["messages"]
    pending=next((msg for msg in messages if msg["kind"]=="question" and msg["sender"]==focal),None)
    if pending is None:
        raise ValueError("question not pending at cutoff")
    act=inflight["book"][-1]
    checks("inquiry/historical-reference-in-book",act["admission"]["knowledge"],[prior["id"]])
    checks("inquiry/no-early-answer",find_claim(inflight,focal,other,at),None)
    control=fresh(frozen)
    source=events(inflight)[pending["source_event"]]
    holders=[focal,other]
    history_entry={"public":{"id":prior["id"],"proposition":prior["proposition"],
                            "value":prior["value"],"source":prior["source"]},
                   "audience":{focal:prior["tick"]},"kind":"P07-historical-reception",
                   "authored_source":prior["source_event"],"source_at":past_fact["tick"]}
    store_path=scratch/"p07-saved.sqlite"
    frame={"world":past,"session":{"principal":focal,"authorized_context":holders},"host_mandate":{"epoch":0}}
    db=Store(store_path,create=True,initial=frame,period=4)
    db.append("p08-v2-history-fixture",frame,frame,prior["tick"],history_entry)
    ready=frame | {"world":frozen,"host_mandate":{"epoch":1,"interval":[at,at+1]}}
    db.append("p08-v2-session-ready",frame,ready,at,{"kind":"host-fixture-authorize"})
    active=ready | {"world":inflight}
    db.append(ident,ready,active,at,{"kind":"P07-active-question","parent_receipt":prior["id"]})
    checks("inquiry/active-commit-is-idempotent",db.append(ident,ready,active,at,
             {"kind":"P07-active-question","parent_receipt":prior["id"]}),"duplicate")
    db.compact()
    db.close()
    db=Store(store_path)
    restored, restore_cost=clocked(db.restore)
    checks("inquiry/reopened-state",state_hash(restored),state_hash(active))
    checks("inquiry/archived-evidence-visible-at-time",bool(db.visible(focal,at)),True)
    checks("inquiry/archived-evidence-closed-to-other",db.visible(other,at),[])
    checks("inquiry/past-receipt-not-backdated",db.visible(focal,prior["tick"]-1),[])
    resumed=fresh(restored["world"])
    move_to(resumed,at+4)
    move_to(live,at+4)
    move_to(control,at+4)
    resumed_world=snapshot(resumed)
    observed=find_claim(resumed_world,focal,other,at)
    checks("inquiry/saved-and-continuous-state-equal",state_hash(resumed_world),state_hash(snapshot(live)))
    checks("inquiry/admissible-act-distinguishes-control",bool(observed),True)
    checks("inquiry/no-matching-answer-for-inaction",find_claim(snapshot(control),focal,other,at),None)
    if not observed:
        raise ValueError("no response after resumption")
    response=events(resumed_world)[observed["source_event"]]
    checks("inquiry/provenance-links-through-emission",source["id"] in response["facts"]["causal_event_ids"],True)
    checks("inquiry/receipt-strictly-after-authored-statement",observed["tick"]>response["tick"],True)
    checks("inquiry/own-view-has-receipt",observed["id"] in {e["id"] for e in resumed.view(Session(focal))["received"]},True)
    checks("inquiry/own-view-omits-hidden-statement",response["id"] in {e["id"] for e in resumed.view(Session(focal))["received"]},False)
    head=db.head()
    db.verify_archive()
    db.visible(focal,at)
    checks("inquiry/passive-view-neutral",db.head(),head)
    db.close()

    # A second P07 action exercises the household accounting edge.
    care=new_session(base,"p08-v2-care","garde")
    at_care=care.game.tick
    care_id=f"p07-fixture-{care.actor}-{at_care}"
    first=snapshot(care.game)
    result, care_cost=clocked(lambda: care.submit("social.childcare",{"hours":2}))
    after=snapshot(care.game)
    checks("care/admission",result["admitted"],[care_id])
    care_event=next(e for e in after["events"] if e["type"]=="social_childcare_reserved")
    checks("care/distinct-reservation-duration",care_event["facts"]["hours"],2)
    idle_care=fresh(first)
    idle_care.step()
    idle_balance=snapshot(idle_care)["accounts"][care.actor]
    checks("care/marginal-debit-against-matched-tick",idle_balance-after["accounts"][care.actor],
           care_event["facts"]["cost"])
    observations=[]
    care_initial=new_session(base,"p08-v2-care","garde")
    # Keep one action per fresh game. Both storage strategies see the same scope.
    for variant,period in (("full",1),("diff",16)):
        for kind in ("ask","childcare"):
            for rep in range(repetitions):
                if kind=="ask":
                    start=frozen
                    game=fresh(start)
                    argument=(Session(focal),intent)
                    expected=inflight
                else:
                    start=care_initial.game.save_world()
                    game=fresh(start)
                    argument=(Session(care.actor),{"id":care_id,"actor":care.actor,"role":"direct",
                              "verb":"social.childcare","time":at_care,"knowledge":[],"args":{"hours":2}})
                    expected=after
                _,action_time=clocked(lambda: game.step([argument]))
                later=snapshot(game)
                if state_hash(later)!=state_hash(expected):
                    raise ValueError(f"{kind}/paired action changed")
                sample=scratch/f"p07-{variant}-{kind}-{rep}.sqlite"
                local=Store(sample,create=True,initial=start,period=period)
                _,store_time=clocked(lambda: local.append(argument[1]["id"],start,later,
                                                           argument[1]["time"],{"kind":kind}))
                local.close()
                def reopen():
                    opened=Store(sample)
                    value=opened.restore()
                    opened.close()
                    return value
                recovered,reopen_time=clocked(reopen)
                if state_hash(recovered)!=state_hash(later):
                    raise ValueError("P07 benchmark restore mismatch")
                view_game=fresh(recovered)
                _, view_time=clocked(lambda: view_game.view(argument[0]))
                observations.append({"variant":variant,"action":kind,"repetition":rep,
                                     "action_time":action_time,"commit_time":store_time,"warm_reopen":reopen_time,
                                     "view_time":view_time,"allocated_bytes":sample.stat().st_blocks*512,
                                     "process_peak_rss_kib":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                                     "final_state_hash":state_hash(later)})
    return {"scope":"actual P07 admitted acts in the locked synthetic SocialWorld",
            "actor":focal,"recipient":other,"intent":intent,"past_receipt":prior,"past_emission":past_fact,
            "inflight_message":pending,"question":source,"answer":response,"receipt":observed,
            "old_reference_age_hours":at-prior["tick"],"archive_head":list(head),
            "continuous_hash":state_hash(snapshot(live)),"restored_hash":state_hash(resumed_world),
            "timing_single_examples":{"admission_and_tick":admission_cost,"warm_reopen_state":restore_cost,
                                       "care_admission_and_tick":care_cost},
            "care":{"event":care_event,"before_balance":first["accounts"][care.actor],
                    "after_balance":after["accounts"][care.actor], "idle_same_tick":idle_balance}, "benchmark":observations,"frozen":frozen,"queued":inflight}
