"""Local exact reference under a deliberately narrow fixture contract; NOT runtime authority."""
from copy import deepcopy
from fractions import Fraction

def require(ok, msg):
    if not ok: raise ValueError(msg)

def tick(t):
    require(type(t) is int and 0 <= t < 2**63, 'invalid tick'); return t

def active(r,t):
    tick(t); return tick(r['start']) <= t < tick(r['end'])

def mandate_valid(records, mid, actor, action, jurisdiction, target, t, seen=()):
    tick(t)
    if mid not in records or mid in seen: return False
    r=records[mid]
    if not active(r,t) or r['agent']!=actor or (action,jurisdiction,target) not in map(tuple,r['scope']): return False
    if r.get('revoked_at') is not None and t>=r['revoked_at']: return False
    if r.get('parent') is None: return r.get('root_authorized') is True
    return mandate_valid(records,r['parent'],r['principal'],action,jurisdiction,target,t,seen+(mid,))

def competence(rule, records, mid, actor, act, place, target, t):
    return active(rule,t) and (act,place,target) in map(tuple,rule['scope']) and mandate_valid(records,mid,actor,act,place,target,t)

def delegate(state, expected, parent, issuer, mid, agent, scope, start,end):
    require(state['version']==expected,'stale'); require(mid not in state['mandates'],'duplicate mandate'); require(tick(start)<tick(end),'interval')
    p=state['mandates'].get(parent); require(p is not None and p['agent']==issuer and p.get('may_delegate') is True,'no delegation authority')
    require(end<=p['end'] and bool(scope),'scope or duration')
    require(all(mandate_valid(state['mandates'],parent,issuer,*s,start) for s in scope),'amplified mandate')
    result=deepcopy(state); result['mandates'][mid]={'principal':issuer,'agent':agent,'scope':list(map(list,scope)),'start':start,'end':end,'parent':parent,'may_delegate':False}; result['version']+=1; return result

def revoke(state,expected,mid,issuer,emit,receipt,policy):
    require(state['version']==expected,'stale'); require(mid in state['mandates'],'unknown mandate'); r=state['mandates'][mid]
    require(issuer==r['principal'],'no revocation authority'); require(tick(emit)<=tick(receipt),'backdated reception'); require(policy in ('emit','receipt'),'unknown effect rule'); require(r.get('revoked_at') is None,'already revoked')
    s=deepcopy(state); s['mandates'][mid].update(revoked_at=emit if policy=='emit' else receipt,notice_at=receipt); s['version']+=1; return s

def occupied_mandates(records,t):
    return sorted(k for k,r in records.items() if active(r,t) and any(mandate_valid(records,k,r['agent'],*a,t) for a in r['scope']))

def rights_at(records,subject,t,jurisdiction):
    return sorted(r['id'] for r in records if r['subject']==subject and r['jurisdiction']==jurisdiction and r['status']=='recognized' and active(r,t))

def claim_vs_decision(records, subject,t,jurisdiction):
    return {'claimed':sorted(r['id'] for r in records if r['subject']==subject and r['jurisdiction']==jurisdiction and r['status']=='claimed' and active(r,t)), 'recognized':rights_at(records,subject,t,jurisdiction)}

def collective_decision(eligible,ballots,quorum,threshold,denominator,strict=False):
    require(len(eligible)==len(set(eligible)),'duplicate electorate'); require(denominator in ('eligible','expressed'),'denominator required')
    require(0<=quorum<=1 and 0<=threshold<=1,'fraction range'); seen=set(); yes=no=abst=0
    for voter,vote in ballots:
        require(voter in eligible and voter not in seen,'inadmissible ballot'); require(vote in ('yes','no','abstain'),'ballot type'); seen.add(voter)
        yes+=vote=='yes'; no+=vote=='no'; abst+=vote=='abstain'
    n=len(eligible); den=n if denominator=='eligible' else yes+no
    q=n>0 and Fraction(len(seen),n)>=quorum; passed=q and den>0 and (Fraction(yes,den)>threshold if strict else Fraction(yes,den)>=threshold)
    return {'quorum':q,'yes':yes,'no':no,'abstain':abst,'denominator':den,'passed':passed}

def rule_version_commit(state,expected,rule_id,decision):
    require(state['version']==expected,'stale rule'); require(decision['passed'] is True,'no ratification'); require(rule_id not in state['rules'],'rule version exists')
    s=deepcopy(state); s['rules'].append(rule_id); s['version']+=1; return s

def appeal_route(edges,origin,t):
    return sorted({e['to'] for e in edges if e['from']==origin and active(e,t) and e['admissible']})

def case_service(queue,capacity,t):
    tick(t); require(type(capacity) is int and capacity>=0,'capacity unit'); require(len({x['id'] for x in queue})==len(queue),'duplicate case')
    q=deepcopy(queue); initial=sum(x['remaining'] for x in q); done=[]; left=capacity
    for r in sorted(q,key=lambda x:(x['arrival'],x['id'])): # explicit fixture ordering; production contention OPEN
        require(type(r['remaining']) is int and r['remaining']>=0,'work unit'); tick(r['arrival'])
        if r['arrival']>t or r['remaining']==0: continue
        spend=min(left,r['remaining']); r['remaining']-=spend; left-=spend
        if r['remaining']==0: done.append(r['id'])
    require(initial==sum(x['remaining'] for x in q)+capacity-left,'work conservation')
    return {'queue':q,'completed':sorted(done),'used':capacity-left,'unused':left}

def unresolved_cases(queue):return sorted(x['id'] for x in queue if x['remaining']>0)
def unresolved_case_count(queue):return len(unresolved_cases(queue))
def pending_execution(decisions):return sorted(x['id'] for x in decisions if x['status']=='decided' and not x['executed'])
def law_application_gap(decisions):return sorted(x['id'] for x in decisions if x['legal_verdict']!=x['applied_verdict'])

def succession(state,expected,title,successors,adjudication):
    require(state['version']==expected,'stale succession'); require(title in state['titles'],'unknown title'); require(len(successors)==len(set(successors)),'duplicate claim')
    require(adjudication in successors,'unresolved competing claims'); s=deepcopy(state); s['titles'][title]=adjudication; s['version']+=1; return s

def de_facto_control(requirements,resources):
    return sorted(a for a,needs in requirements.items() if all(resources.get(r,0)>=q for r,q in needs.items()))

def commons_rule(eligible,actor,stock,quota,requested):
    require(all(type(x) is int and x>=0 for x in (stock,quota,requested)),'invalid physical unit')
    return actor in eligible and requested<=quota and requested<=stock
