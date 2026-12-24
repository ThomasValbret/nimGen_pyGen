"""Jurisdiction predicates from the P05-G reference, scoped to its fixture."""

from copy import deepcopy


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def tick(t):
    require(type(t) is int and 0 <= t < 2**63, 'invalid tick')
    return t


def active(r, t):
    tick(t)
    return tick(r['start']) <= t < tick(r['end'])


def mandate_valid(records, mid, actor, action, jurisdiction, target, t, seen=()):
    tick(t)
    if mid not in records or mid in seen:
        return False
    r = records[mid]
    if not active(r, t) or r['agent'] != actor or (action, jurisdiction, target) not in map(tuple, r['scope']):
        return False
    if r.get('revoked_at') is not None and t >= r['revoked_at']:
        return False
    if r.get('parent') is None:
        return r.get('root_authorized') is True
    return mandate_valid(records, r['parent'], r['principal'], action, jurisdiction, target, t, seen + (mid,))


def competence(rule, records, mid, actor, act, place, target, t):
    return (active(rule, t) and (act, place, target) in map(tuple, rule['scope'])
            and mandate_valid(records, mid, actor, act, place, target, t))


def rights_at(records, subject, t, jurisdiction):
    return sorted(r['id'] for r in records if r['subject'] == subject and r['jurisdiction'] == jurisdiction
                  and r['status'] == 'recognized' and active(r, t))


def revoke(state, expected, mid, issuer, emit, receipt, policy):
    require(state['version'] == expected, 'stale')
    require(mid in state['mandates'], 'unknown mandate')
    r = state['mandates'][mid]
    require(issuer == r['principal'], 'no revocation authority')
    require(tick(emit) <= tick(receipt), 'backdated reception')
    require(policy in ('emit', 'receipt'), 'unknown effect rule')
    require(r.get('revoked_at') is None, 'already revoked')
    s = deepcopy(state)
    s['mandates'][mid].update(revoked_at=emit if policy == 'emit' else receipt, notice_at=receipt)
    s['version'] += 1
    return s
