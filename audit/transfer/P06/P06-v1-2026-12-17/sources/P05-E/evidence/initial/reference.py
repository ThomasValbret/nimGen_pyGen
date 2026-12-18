"""Pure local reference functions; fixture profiles, not production G1R adapters."""
from copy import deepcopy
from math import exp, expm1, isfinite, fsum

DAY_US=86400000000

def prob(rate, dt):
    if not (isfinite(rate) and isfinite(dt) and rate>=0 and dt>=0): raise ValueError('invalid hazard or duration')
    return -expm1(-rate*dt)

def competing(rates,dt):
    if not all(isfinite(x) and x>=0 for x in rates) or not isfinite(dt) or dt<0: raise ValueError('invalid hazard')
    s=fsum(rates)
    if not isfinite(s): raise ValueError('hazard overflow')
    q=prob(s,dt)
    return [q*x/s if s else 0. for x in rates]+[exp(-s*dt)]

def residual(budget,rate,dt):
    if not all(isfinite(x) and x>=0 for x in (budget,rate,dt)): raise ValueError('invalid budget')
    return max(0.,budget-rate*dt)

def choose_probs(utilities, admissible):
    if len(utilities)!=len(admissible) or not any(admissible) or any(not isfinite(u) for u,ok in zip(utilities,admissible) if ok): raise ValueError('no valid choice set')
    m=max(u for u,ok in zip(utilities,admissible) if ok)
    w=[exp(u-m) if ok else 0. for u,ok in zip(utilities,admissible)]; total=fsum(w)
    return [x/total for x in w]

def reproductive_guard(person,consent,eligible):
    return bool(person['alive'] and person['gestation'] is None and consent is True and eligible is True)

def init_state():
    return {'now':0,'people':{},'events':[],'event_ids':[],'filiation':{},'initial':0}

def person(residence,location=None):
    return {'alive':True,'residence':residence,'location':location if location is not None else residence,'journey':None,'gestation':None}

def count_world(s): return sum(p['alive'] for p in s['people'].values())
def count_residents(s,r): return sum(p['alive'] and p['residence']==r for p in s['people'].values())
def count_physical(s,r): return sum(p['alive'] and p['location']==r for p in s['people'].values())
def event_count(s,kind,r=None,lo=0,hi=2**63-1):
    return sum(e['kind']==kind and lo<=e['tick']<hi and (r is None or e.get('residence')==r) for e in s['events'])

def transition(s,e):
    """Return a new state only on success. Explicit fixture semantics for residence, not a G2 mutation."""
    t=e['tick']; k=e['kind']; uid=e['uid']; eid=e['id']
    if type(t) is not int or not (s['now']<=t<=2**63-1) or not eid or eid in s['event_ids']: raise ValueError('bad time or duplicate event')
    n=deepcopy(s); p=n['people'].get(uid); record=dict(e)
    if k=='entry':
        if p is not None: raise ValueError('UID reuse')
        if not e.get('residence'): raise ValueError('entry requires residence')
        n['people'][uid]=person(e['residence'])
    elif k=='birth':
        if p is not None: raise ValueError('UID reuse')
        mother=n['people'].get(e['parent']); other=n['people'].get(e['other_parent'])
        if not mother or not mother['alive'] or not mother['gestation'] or mother['gestation']['due']!=t or not other: raise ValueError('no valid gestation/parents')
        if mother['gestation']['other_parent']!=e['other_parent'] or mother['gestation']['id']!=e.get('gestation_id'): raise ValueError('parent or gestation mismatch')
        # Fixture convention: keep mother's registered residence until a distinct registration event.
        record['residence']=mother['residence']; n['people'][uid]=person(mother['residence'],mother['location']); n['filiation'][uid]=[e['parent'],e['other_parent']]; mother['gestation']=None
    else:
        if not p or not p['alive']: raise ValueError('not alive or unknown person')
        record['residence']=p['residence']
        if k=='death': p.update(alive=False,gestation=None,journey=None)
        elif k=='exit':
            if p['journey']: raise ValueError('resolve pending travel before exit')
            p.update(alive=False,gestation=None,journey=None); record['reason']='outside simulated boundary, not death'
        elif k=='conception':
            other=n['people'].get(e['other_parent'])
            if not other or not other['alive'] or e['other_parent']==uid or not reproductive_guard(p,e.get('consent'),e.get('eligible')) or type(e.get('due')) is not int or not t<e['due']<=2**63-1: raise ValueError('conception guard')
            p['gestation']={'id':eid,'due':e['due'],'other_parent':e['other_parent']}
        elif k=='loss':
            if not p['gestation'] or p['gestation']['id']!=e.get('gestation_id') or t>p['gestation']['due']: raise ValueError('no matching pregnancy')
            p['gestation']=None
        elif k=='depart':
            if p['journey'] or p['location']!=p['residence'] or e['destination']==p['location'] or not e.get('authorized') or type(e.get('arrival')) is not int or not t<e['arrival']<=2**63-1: raise ValueError('invalid journey')
            p['journey']={'id':eid,'destination':e['destination'],'arrival':e['arrival']};p['location']='TRANSIT:'+eid
        elif k=='arrive':
            if not p['journey'] or p['journey']['id']!=e.get('journey_id') or t!=p['journey']['arrival']: raise ValueError('wrong arrival')
            p['location']=p['journey']['destination'];p['journey']=None
        elif k=='settle':
            if p['journey'] or p['location']!=e['destination'] or p['residence']==e['destination'] or not e.get('authorized'): raise ValueError('invalid settlement')
            record['origin']=p['residence'];p['residence']=e['destination'];record['destination']=p['residence']
        else: raise ValueError('unknown event')
    n['now']=t;n['events'].append(record);n['event_ids'].append(eid)
    expected=n['initial']+sum(x['kind'] in ('entry','birth') for x in n['events'])-sum(x['kind'] in ('exit','death') for x in n['events'])
    if count_world(n)!=expected: raise ValueError('population ledger mismatch')
    return n

def resident_ledger(s,r):
    """Counts by registered residence; half-open window selection in event_count."""
    births=event_count(s,'birth',r);deaths=event_count(s,'death',r)
    entries=event_count(s,'entry',r)+sum(e['kind']=='settle' and e['destination']==r for e in s['events'])
    exits=event_count(s,'exit',r)+sum(e['kind']=='settle' and e['origin']==r for e in s['events'])
    return dict(births=births,deaths=deaths,entries=entries,exits=exits,residents=count_residents(s,r),residual=count_residents(s,r)-(births-deaths+entries-exits))
