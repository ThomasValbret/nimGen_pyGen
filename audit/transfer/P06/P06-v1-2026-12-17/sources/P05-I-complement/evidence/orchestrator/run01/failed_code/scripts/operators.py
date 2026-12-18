"""Pure, conditional fixture operators. No production port, RNG or world writes."""
from fractions import Fraction as Q
import itertools
import math
import numpy as np

def unit_vector(values):
    if not values or any(type(v) not in (int,float) or not math.isfinite(v) or not 0<=v<=1 for v in values):
        raise ValueError('finite normalized fixture ratios required')
    return tuple(float(v) for v in values)

def features(task, form, values):
    x=unit_vector(values)
    if len(x)!=(4 if task=='discovery_rate' else 3):raise ValueError('fixture input arity')
    gate=0. if task=='discovery_rate' and min(x[:3])==0 else 1.
    if form=='scalar':f=[x[0]]
    elif form=='affine':f=[1.,*x]
    elif form=='structured':
        if task=='access_ratio':f=[min(x[0],x[1])*x[2]]
        elif task=='discovery_rate':f=[min(x[:3]),min(x[:3])*x[3]]
        else:
            f=[math.prod(x[i] for i in range(len(x)) if mask&(1<<i)) for mask in range(1<<len(x))]
    else:raise ValueError('unknown fixture form')
    return np.array(f)*gate

def predict(model, values):
    f=features(model['output'],model['form'],values)
    y=float(f@np.array(model['coefficients']))
    if not -1e-7<=y<=1+1e-7:raise ValueError('frozen model outside declared bounds')
    return y # numerical output is not silently clipped

def supplied_rate(model, values, hard_prerequisites, active=True):
    if type(active) is not bool or any(type(x) is not bool for x in hard_prerequisites):raise ValueError('boolean guards required')
    value=predict(model,values) # invalid inputs are refused even behind an inactive guard
    return value if active and all(hard_prerequisites) else 0.

def validation_state(events, independent_positive_required=2):
    """Evidence ledger under an explicitly chosen fixture policy, not scientific truth."""
    if type(independent_positive_required) is not int or independent_positive_required<2:raise ValueError('policy must distinguish a single result from corroboration')
    seen=set();rows=[]
    for e in events:
        if e['id'] in seen:raise ValueError('duplicate evidence id')
        seen.add(e['id'])
        if type(e['tick']) is not int or e['tick']<0 or e['outcome'] not in ('positive','negative','publication'):raise ValueError('evidence event')
        if e['outcome']!='publication' and (not e['lab'] or not e['dataset']):raise ValueError('provenance required')
        rows.append(dict(e))
    rows.sort(key=lambda e:(e['tick'],e['id']))
    labs=set();data=set();positive=negative=0
    for e in rows:
        if e['outcome']=='publication':continue
        if e['lab'] in labs or e['dataset'] in data:continue
        labs.add(e['lab']);data.add(e['dataset'])
        positive+=e['outcome']=='positive';negative+=e['outcome']=='negative'
    if negative>=independent_positive_required:status='REFUTED_UNDER_FIXTURE_POLICY'
    elif negative and positive:status='CONTESTED'
    elif positive>=independent_positive_required:status='SUPPORTED_UNDER_FIXTURE_POLICY'
    elif positive:status='CANDIDATE'
    else:status='UNRESOLVED'
    return dict(status=status,independent_positive=positive,independent_negative=negative,
                ledger=rows,policy='synthetic corroboration rule, not a rate or truth classifier')

def local_capability(archive, practitioners, instruments, permission):
    if permission is not None and type(permission) is not bool:raise ValueError('externally resolved permission or explicit unknown')
    if type(instruments) is not bool:raise ValueError('externally supplied instrument availability')
    if any(type(x) is not str for x in (*archive,*practitioners)):raise ValueError('fixture method identities')
    known=set(archive)|set(practitioners)
    practical=set(practitioners) if instruments else set()
    executable=practical if permission is True else set()
    return dict(codified=sorted(set(archive)),practiced=sorted(set(practitioners)),
                known=sorted(known),executable=sorted(executable),
                unavailable_locally=sorted(known-executable),rights_binding='OPEN' if permission is None else 'SUPPLIED')

def read_permission(snapshot, expected_version):
    if set(snapshot)!=set(('version','permission','source_owner')):raise ValueError('unknown snapshot field')
    if snapshot['source_owner']!='P05-G':raise ValueError('wrong rights owner')
    if snapshot['version']!=expected_version:raise ValueError('stale version')
    p=snapshot['permission']
    if p is not None and type(p) is not bool:raise ValueError('permission must not be inferred')
    return p

def advance_hazard(state, duration, rate):
    """Exact rational recurrence with a supplied threshold, no random draw here."""
    remaining,elapsed=Q(state['remaining']),Q(state['elapsed'])
    dt,lam=Q(duration),Q(rate)
    if remaining<=0 or elapsed<0 or dt<0 or lam<0:raise ValueError('invalid hazard state')
    if state.get('event_time') is not None:return dict(state)
    if lam and dt*lam>=remaining:
        t=elapsed+remaining/lam
        return dict(remaining=str(remaining),elapsed=str(t),event_time=str(t))
    return dict(remaining=str(remaining-dt*lam),elapsed=str(elapsed+dt),event_time=None)

def frozen_snapshot(state):
    # Passive read has no random stream or mutable hidden iterator.
    return dict(state)

def sector_exposure(visible_content, external_permission, external_staff_available):
    """A conditional incidence view, not a new rights, funding or adoption law."""
    if not all(type(v) is bool for v in (visible_content,external_permission,external_staff_available)):raise ValueError('typed external inputs')
    return int(visible_content and external_permission and external_staff_available)
