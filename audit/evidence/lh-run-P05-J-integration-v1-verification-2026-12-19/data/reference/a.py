"""P05-A candidate kernels for controlled synthetic fixtures; not clinical laws.
Pure functions: no wall clock, shared RNG, or authority mutations.
Exact quantities use Fraction; approximate model states never auto-commit.
"""
from fractions import Fraction as Q
from math import exp, isfinite, pi, sin
from dataclasses import dataclass

def require(condition, reason):
    if not condition: raise ValueError(reason)

def exact(x):
    require(isinstance(x,(str,int,Q)) and not isinstance(x,bool), 'exact quantity required')
    return Q(x)

def transfer(stock, src, dst, amount):
    """One-substance exact transfer; caller must resolve simultaneous proposals."""
    a=exact(amount); require(src!=dst and src in stock and dst in stock,'invalid accounts')
    s={k:exact(v) for k,v in stock.items()}
    require(all(v>=0 for v in s.values()) and a>=0 and s[src]>=a,'insufficient or invalid stock')
    s[src]-=a;s[dst]+=a
    return s

def stock_balance(previous, incoming, outgoing):
    q, i, o=map(exact,(previous,incoming,outgoing));require(min(q,i,o)>=0 and q+i>=o,'invalid balance')
    return q+i-o

def reserve_energy(mass_and_density):
    """Exact energy projection for caller-declared usable pools, common units."""
    pairs=[(exact(m),exact(d)) for m,d in mass_and_density]
    require(all(m>=0 and d>=0 for m,d in pairs),'negative mass/density')
    return sum((m*d for m,d in pairs),Q(0))

def basal_watts(mj_day):
    x=exact(mj_day);require(x>=0,'negative basal power');return x*Q(625,54)

def relax(x,target,tau,dt):
    require(all(isfinite(float(z)) for z in (x,target,tau,dt)) and tau>0 and dt>=0,'invalid relaxation')
    return target+(x-target)*exp(-dt/tau)

def sleep_step(s,awake,dt,tau_w,tau_s):
    require(0<=s<=1 and isinstance(awake,bool),'invalid sleep state')
    return relax(s,1.0 if awake else 0.0,tau_w if awake else tau_s,dt)

def circadian(t,phase,period):
    require(period>0 and all(isfinite(float(z)) for z in (t,phase,period)),'invalid phase')
    return sin(2*pi*(t-phase)/period)

def regime_step(level,x,up,down):
    """Ordered multiregime guard fixture; scheduler separately brackets crossings."""
    require(isinstance(level,int) and 0<=level<=len(up) and len(up)==len(down),'invalid regime')
    require(all(isfinite(float(z)) for z in [x,*up,*down]) and all(a>b for a,b in zip(up,down)) and all(a<b for a,b in zip(up,up[1:])) and all(a<b for a,b in zip(down,down[1:])),'invalid guards')
    while level<len(up) and x>=up[level]:level+=1
    while level>0 and x<=down[level-1]:level-=1
    return level

def energy_mass(delta_energy,rho):
    require(isfinite(delta_energy) and isfinite(rho) and rho>0,'invalid density')
    return delta_energy/rho

def energy_mass_two(delta_energy,fraction,rho1,rho2):
    require(0<=fraction<=1,'invalid allocation fraction')
    return energy_mass(delta_energy*fraction,rho1)+energy_mass(delta_energy*(1-fraction),rho2)

def thermal_rhs(state, ambient, heat, C1,C2,k12,k2):
    """Two nodes; temperature differences, abstract thermal units in fixtures."""
    require(len(state)==2 and all(isfinite(float(x)) for x in [*state,ambient,heat,C1,C2,k12,k2]) and min(C1,C2)>0 and min(k12,k2)>=0,'invalid thermal state')
    core,skin=state;internal=k12*(core-skin);out=k2*(skin-ambient)
    return ((heat-internal)/C1,(internal-out)/C2,out)

def kinetic_rhs(state,rate,ka,ke):
    require(len(state)==2 and all(isfinite(float(x)) for x in [*state,rate,ka,ke]) and min(*state,rate,ka,ke)>=0,'invalid kinetic state')
    gut,central=state;absorbed=ka*gut;out=ke*central
    return (rate-absorbed,absorbed-out,out)

def delayed_effect(t,amplitude,delay,tau):
    require(all(isfinite(float(z)) for z in (t,amplitude,delay,tau)) and min(amplitude,delay)>=0 and tau>0,'invalid effect')
    return 0.0 if t<delay else amplitude*exp(-(t-delay)/tau)

def emax(exposure,maximum,half):
    require(all(isfinite(float(z)) for z in (exposure,maximum,half)) and min(exposure,maximum)>=0 and half>0,'invalid response')
    return maximum*exposure/(half+exposure)

def care_proposal(stock,amount,*,consented,authorized,staff_available,now_tick,delay_tick):
    """Synthetic event contract. Reject rather than directly changing health."""
    require(all(isinstance(x,int) and not isinstance(x,bool) and x>=0 for x in (now_tick,delay_tick)),'invalid ticks')
    require(now_tick+delay_tick<=2**63-1,'tick overflow')
    require(consented is True and authorized is True and staff_available is True,'care precondition missing')
    next_stock=transfer(stock,'lot','received',amount)
    return {'ledger':next_stock,'due_tick':now_tick+delay_tick,'effect_pending':True}

def view_health(state):
    """A lossy read-only view, never an authoritative state or clinical score."""
    require(len(state)>0 and all(isfinite(float(x)) and 0<=x<=1 for x in state.values()),'invalid view')
    return sum(state.values())/len(state)
