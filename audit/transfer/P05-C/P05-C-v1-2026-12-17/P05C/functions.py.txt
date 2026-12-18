"""P05-C candidate pure functions. No scheduler, world writes, or RNG inside."""
from dataclasses import dataclass
import math

def prob(x):
    if not math.isfinite(x) or not 0 <= x <= 1:
        raise ValueError('expected finite [0,1]')
    return float(x)

def relax(x, target, rate, dt):
    x,target=prob(x),prob(target)
    if not all(math.isfinite(z) and z>=0 for z in (rate,dt)):
        raise ValueError('negative/nonfinite rate or duration')
    return prob(x+(target-x)*(-math.expm1(-rate*dt)))

def belief(p, likelihood_true, likelihood_false):
    p,a,b=map(prob,(p,likelihood_true,likelihood_false))
    z=p*a+(1-p)*b
    if z==0: raise ValueError('impossible evidence')
    return p*a/z

def beta_update(a,b,success):
    if not all(math.isfinite(z) and z>0 for z in (a,b)) or type(success) is not bool:
        raise ValueError('invalid beta state or nonbinary verified outcome')
    return a+int(success),b+int(not success)

@dataclass(frozen=True)
class Receipt:
    origin: str
    receiver: str
    proposition: str
    domain: str
    value: bool
    due_tick: int
    delivery_tick: int

    def key(self):
        return self.origin,self.receiver,self.proposition,self.domain

def evidence_accept(previous, r, now):
    # exact provenance key; different origin is NOT automatically independence
    if not all(type(t) is int and t>=0 for t in (now,r.due_tick,r.delivery_tick)):
        raise ValueError('invalid time')
    if r.delivery_tick<r.due_tick or now<r.delivery_tick:
        raise ValueError('premature evidence')
    if type(r.value) is not bool or not all(r.key()): raise ValueError('invalid receipt')
    for old in previous:
        if old.key()==r.key():
            if old.value!=r.value: raise ValueError('conflicting provenance; resolve explicitly')
            return tuple(previous),False
    return tuple(previous)+(r,),True

def directed_key(actor, partner, domain):
    if not actor or not partner or not domain: raise ValueError('unbound key')
    return actor,partner,domain
