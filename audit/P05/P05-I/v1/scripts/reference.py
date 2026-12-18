"""P05-I independent fixture operators; no instance bindings, no P05-B learning law."""
from fractions import Fraction
from hashlib import sha256
from math import expm1, isfinite
import json

def nonnegative_int(*xs):
    if any(type(x) is not int or x < 0 for x in xs): raise ValueError('nonnegative integer expected')

def opportunities(eligible, seats, teacher_minutes, lesson_minutes, equipment_slots):
    nonnegative_int(eligible,seats,teacher_minutes,lesson_minutes,equipment_slots)
    if lesson_minutes == 0: raise ValueError('zero lesson duration')
    admitted=min(eligible,seats)
    delivered=min(admitted,teacher_minutes//lesson_minutes,equipment_slots)
    return {'admitted':admitted,'unserved':eligible-admitted,'instruction_received':delivered,
            'admitted_without_instruction':admitted-delivered,'teacher_minutes_used':delivered*lesson_minutes}

def research_capacity(funds, cost, researcher_minutes, task_minutes, equipment_slots):
    nonnegative_int(funds,cost,researcher_minutes,task_minutes,equipment_slots)
    if not cost or not task_minutes: raise ValueError('positive costs and time required')
    attempts=min(funds//cost,researcher_minutes//task_minutes,equipment_slots)
    return {'attempts':attempts,'spent':attempts*cost,'remaining':funds-attempts*cost,
            'researcher_minutes_used':attempts*task_minutes,'equipment_slots_used':attempts}

def eligible(hard, soft):
    if any(type(x) is not bool for x in hard): raise ValueError('explicit hard guards')
    if not hard: raise ValueError('missing hard guard specification')
    if not isfinite(soft) or soft < 0: raise ValueError('invalid accelerator')
    return all(hard),soft

def hazard(rate, exposure, hard):
    if not all(isfinite(x) and x >= 0 for x in (rate,exposure)): raise ValueError('invalid rate/exposure')
    if type(hard) is not bool: raise ValueError('unbound guard')
    return -expm1(-rate*exposure) if hard else 0.

def draw(seed, project, occurrence, purpose):
    # Separate local fixture protocol. No claim to implement historical G1R codec.
    raw=json.dumps(['P05-I-fixture-v1',seed,project,occurrence,purpose],ensure_ascii=False,separators=(',',':')).encode()
    return (int.from_bytes(sha256(raw).digest()[:8],'big')>>11)/2**53

def discover(seed, project, occurrence, rate, exposure, hard):
    return draw(seed,project,occurrence,'discovery') < hazard(rate,exposure,hard)

def validate(candidate, independent, evidence_passed):
    if any(type(x) is not bool for x in (candidate,independent,evidence_passed)): raise ValueError('explicit evidence')
    return candidate and independent and evidence_passed

def readiness(validated, skilled, equipment, infrastructure):
    # Read-only candidate projection, not a P06 adoption write.
    if any(type(x) is not bool for x in (validated,skilled,equipment,infrastructure)): raise ValueError('explicit conditions')
    return validated and skilled and equipment and infrastructure

def holders_after(holders, departed, trained):
    # Exact set algebra; distinct person tokens are only local fixture identifiers.
    if not departed <= holders: raise ValueError('unknown departed holder')
    if trained & departed: raise ValueError('incompatible same-interval training/departure')
    return (holders-departed)|trained

def capability(archive, holders, equipment):
    # Required documentation here is a scoped fixture guard, not universal.
    return bool(archive and holders and equipment)

def distinct_count(groups):
    return len(set().union(*groups))

def distribution(records):
    # read-only exact histogram from unique records (person, skill class)
    seen={}
    for person,level in records:
        if person in seen and seen[person]!=level: raise ValueError('conflicting projection')
        seen[person]=level
    return {k:sum(v==k for v in seen.values()) for k in sorted(set(seen.values()))}

def policy_view(acts, at, institution):
    # effective scoped instructions: immutable log, explicit order; no legal writer.
    result={}
    for a in sorted(acts,key=lambda a:(a['tick'],a['order'])):
        if a['institution']!=institution or a['tick']>at:continue
        k=a['key']
        if a['op']=='set':result[k]=a['value']
        elif a['op']=='revoke':result.pop(k,None)
        else:raise ValueError('unknown operation')
    return result

def commit_budget(funds, requests):
    # Separate reference fixture for atomic admission: deterministic ordering by declared rank only.
    nonnegative_int(funds,*[r['cost'] for r in requests]); ids=[r['id'] for r in requests]; ranks=[r['rank'] for r in requests]
    if len(set(ids))!=len(ids) or len(set(ranks))!=len(ranks):raise ValueError('duplicate or ambiguous priority')
    approved=[]; rejected=[]; remaining=funds
    for r in sorted(requests,key=lambda r:r['rank']):
        if r['cost']<=remaining:approved.append(r['id']); remaining-=r['cost']
        else:rejected.append(r['id'])
    return {'approved':approved,'rejected':rejected,'remaining':remaining,'spent':funds-remaining}
