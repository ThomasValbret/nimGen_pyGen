"""Pure P05-I fixture suboperators. No production port, no world mutation."""
from fractions import Fraction as Q
from math import isfinite, exp, log


def require(ok):
    if not ok:
        raise ValueError('invalid fixture input')


def places(capacities):
    require(all(type(x) is int and x >= 0 for x in capacities))
    return min(capacities) if capacities else 0


def enroll(eligible, ranked, capacity):
    require(type(capacity) is int and capacity >= 0)
    require(len(ranked) == len(set(ranked)) and set(ranked) == set(eligible))
    return tuple(ranked[:capacity])


def nonschooled(eligible, enrolled):
    require(set(enrolled) <= set(eligible) and len(enrolled) == len(set(enrolled)))
    return sorted(set(eligible) - set(enrolled))


def knowledge_gap(known, reproducible):
    return sorted(set(known) - set(reproducible))


def eligible(hard, active):
    require(type(active) is bool and all(type(x) is bool for x in hard))
    return active and all(hard)


def stage(candidate, validated, prerequisites, practical, adoption):
    require(all(type(x) is bool for x in (candidate, validated, prerequisites, practical, adoption)))
    require(not validated or candidate)
    capacity = validated and prerequisites and practical
    require(not adoption or capacity)
    return {'candidate': candidate, 'validated': validated, 'capacity': capacity, 'adoption_external': adoption}


def apply_policy(base, events, establishment, tick):
    # Effective, already-authorized acts supplied by G; no mandate resolution.
    require(type(tick) is int and tick >= 0)
    require(len({e['order'] for e in events}) == len(events))
    current = dict(base)
    for e in sorted(events, key=lambda a: a['order']):
        require(e['start'] < e['end'])
        if e['target'] == establishment and e['start'] <= tick < e['end']:
            current[e['field']] = e['value']
    return current


def active_crossing(segments, threshold):
    # Exact rational integrated hazard on piecewise-constant fixture intervals.
    # threshold supplied once by caller, not an RNG generator or canonical clock.
    remaining = Q(threshold)
    require(remaining > 0)
    elapsed = Q(0)
    for dt, rate in segments:
        dt, rate = Q(dt), Q(rate)
        require(dt >= 0 and rate >= 0)
        if rate and dt * rate >= remaining:
            return elapsed + remaining / rate
        remaining -= dt * rate
        elapsed += dt
    return None


def active_probability(rate, duration):
    require(isfinite(rate) and isfinite(duration) and rate >= 0 and duration >= 0)
    return -__import__('math').expm1(-rate * duration)


def cohort_success(persons):
    # P04x witness: need both qualifications on the same actor.
    return sum(bool(a) and bool(b) for a, b in persons)
