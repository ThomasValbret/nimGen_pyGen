"""Offline evaluation of exported synthetic models. Not a clinical runtime API."""
from math import exp
from models.physiology import delayed_effect, require

def evaluate_fixture(model, row):
    p=model['coefficients']; ex=model['experiment']; name=model['model']
    require(model['qualification']=='SYNTHETIC_ONLY','unqualified model')
    if ex=='E-A':
        x=row['delta_energy'];f=row['fraction'];require(0<=f<=1,'fraction domain')
        b={'scalar':[x],'affine_plus_context':[x,f],'two_pools':[x*f,x*(1-f)]}[name]
    elif ex=='E-B':
        b={'debt':[1,row['debt']],'homeostasis':[1,row['homeostasis']],'two_process':[1,row['homeostasis'],row['circadian']]}[name]
    elif ex=='E-D':
        t=row['t'];d=row['dose'];a,k=p;require(t>=0 and d>=0,'kinetic domain')
        if name=='one_compartment':return d*a*exp(-k*t)
        if name=='saturating':return d*a*(1-exp(-k*t))
        return d*a*(exp(-k*t)-exp(-a*t))/(a-k) if abs(a-k)>1e-7 else d*a*t*exp(-a*t)
    elif ex=='E-F':
        t=row['t'];a=row['input'];require(a>=0,'effect domain')
        b={'instant_linear':[a],'delayed_linear':[delayed_effect(t,a,2,4)],'delayed_saturating':[delayed_effect(t,a/(.5+a),2,4)]}[name]
    else:raise ValueError('unknown model')
    return sum(x*y for x,y in zip(p,b,strict=True))
