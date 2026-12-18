"""Pure P05-C delta reference fixtures, not a G1R runtime adapter."""
from dataclasses import dataclass
from math import exp, expm1, isfinite

def probability(x):
    if not isfinite(x) or not 0 <= x <= 1:
        raise ValueError('invalid probability')
    return float(x)

def belief(p, likelihood_true, likelihood_false):
    p,a,b=map(probability,(p,likelihood_true,likelihood_false))
    z=p*a+(1-p)*b
    if z==0: raise ValueError('impossible observation')
    return p*a/z

def directional_posterior(p, message, sensitivity, specificity):
    if type(message) is not bool: raise ValueError('non-binary message')
    s,c=map(probability,(sensitivity,specificity))
    return belief(p,s if message else 1-s,1-c if message else c)

def ou_moments(x, target, rate, sigma, dt):
    if not all(isfinite(v) for v in (x,target,rate,sigma,dt)) or min(rate,sigma,dt)<0:
        raise ValueError('invalid OU parameters')
    if dt == 0: return x, 0.0
    if rate == 0: return x, sigma*sigma*dt
    variance=sigma*sigma*(-expm1(-2*rate*dt))/(2*rate)
    return x+(target-x)*(-expm1(-rate*dt)), variance

@dataclass(frozen=True)
class Observation:
    origin: str
    receiver: str
    proposition: str
    domain: str
    value: bool
    received: int
    dependence: str  # explicit condition: independence cluster; empty = unknown
    def key(self): return self.origin,self.receiver,self.proposition,self.domain

def accept(ledger, obs, now):
    if type(now) is not int or type(obs.received) is not int or not 0<=obs.received<=now or not all(obs.key()) or type(obs.value) is not bool:
        raise ValueError('invalid or premature receipt')
    for old in ledger:
        if old.key()==obs.key():
            if old.value!=obs.value or old.dependence!=obs.dependence:
                raise ValueError('conflicting provenance: adjudicate explicitly')
            return tuple(ledger),False
    # A new observed report may be retained, but is not automatically independent.
    independent=bool(obs.dependence) and all(old.dependence and old.dependence!=obs.dependence for old in ledger if old.key()[1:]==obs.key()[1:])
    return tuple(ledger)+(obs,),independent

@dataclass(frozen=True)
class Outcome:
    commitment: str
    relation: tuple
    context: str
    status: str
    verified_tick: int

def promise_counts(outcomes, relation, context, now):
    """Conditional fixture projection. Input must already be authoritative adjudications.
    Unresolved/unknown excluded, contradictory final adjudications rejected.
    No automatic interpretation of message truth or mutation of canonical state.
    """
    if type(now) is not int or now<0: raise ValueError('invalid as-of')
    seen={}
    for x in outcomes:
        if (not x.commitment or len(x.relation)!=2 or not all(x.relation) or not x.context or type(x.verified_tick) is not int or x.verified_tick<0 or x.status not in ('kept','broken','unresolved')):
            raise ValueError('invalid adjudication')
        if x.verified_tick>now or x.status=='unresolved': continue
        old=seen.get(x.commitment)
        signature=(x.relation,x.context,x.status)
        if old is not None and old!=signature: raise ValueError('conflicting authoritative outcome')
        seen[x.commitment]=signature
    return tuple(sum(v==(relation,context,status) for v in seen.values()) for status in ('kept','broken'))
