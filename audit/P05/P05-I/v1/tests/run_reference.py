"""Deterministic fixture campaign, standalone; no production scheduling."""
import itertools, json, sys, math
from pathlib import Path
from fractions import Fraction as Q
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from reference import *
rows=[]
def check(group,case,observed,expected):
    rows.append({'group':group,'case':case,'observed':observed,'expected':expected,'pass':observed==expected})
def rejects(group,case,fn):
    try:fn(); result=False
    except (ValueError,TypeError,KeyError,ZeroDivisionError):result=True
    check(group,case,result,True)
# Capacity is a conditional fixture: each resource already in seat-equivalent units.
for caps in itertools.product(range(5),repeat=3):
    n=places(caps);check('capacity',str(caps),n,min(caps))
    e=tuple(range(5)); r=tuple(reversed(e)); enrolled=enroll(e,r,n)
    check('allocation',str(caps),[len(enrolled),len(nonschooled(e,enrolled)),len(set(enrolled))],[n,5-n,n])
for bad in [(-1,1),(True,1),(1.2,2)]:rejects('negative',repr(bad),lambda:places(bad))
rejects('negative','duplicate applicant',lambda:enroll([1,2],[1,1],2))
rejects('negative','uneligible',lambda:nonschooled([1,2],[3]))
# Publication, tacit mastery and local technical capacity are distinct.
for a,b,c,d,e in itertools.product((False,True),repeat=5):
    if (b and not a) or (e and not (b and c and d)):
        rejects('invalid_stage',str((a,b,c,d,e)),lambda:stage(a,b,c,d,e))
    else:check('stage',str((a,b,c,d,e)),stage(a,b,c,d,e)['capacity'],b and c and d)
check('tacit','archives after loss of practitioners',knowledge_gap(['procedure'],[]),['procedure'])
check('tacit','trained successor restores capability',knowledge_gap(['procedure'],['procedure']),[])
check('joint','same marginals joint A',cohort_success([(1,1),(0,0)]),1)
check('joint','same marginals joint B',cohort_success([(1,0),(0,1)]),0)
# Policies from a resolved external authority, order & expiry, not a normative rule.
events=[{'target':'lab_A','field':'allocation','value':2,'start':2,'end':9,'order':1},{'target':'lab_A','field':'allocation','value':3,'start':4,'end':6,'order':2}]
for t in range(12):
    expected=3 if 4<=t<6 else 2 if 2<=t<9 else 1
    check('policy',f'A:{t}',apply_policy({'allocation':1},events,'lab_A',t)['allocation'],expected)
    check('policy',f'B:{t}',apply_policy({'allocation':1},events,'lab_B',t)['allocation'],1)
    check('policy_order',str(t),apply_policy({'allocation':1},events,'lab_A',t),apply_policy({'allocation':1},list(reversed(events)),'lab_A',t))
rejects('negative','duplicate act order',lambda:apply_policy({},events+[events[0]],'lab_A',4))
# Endogenous hazard: compare subdivisions and pausing. Supplied threshold, no RNG claim.
for hard in itertools.product((False,True),repeat=3):
    for active in (False,True):check('eligibility',str((hard,active)),eligible(hard,active),active and all(hard))
for rate in (Q(1,10),Q(1,2),Q(1),Q(2)):
    for th in (Q(1,10),Q(1,2),Q(1),Q(2),Q(5)):
        ref=th/rate if th<=4*rate else None
        for partition in (1,2,4,8,16):
            v=active_crossing([(Q(4,partition),rate)]*partition,th)
            check('hazard_partition',f'{rate}:{th}:{partition}',str(v),str(ref))
        x=active_crossing([(2,rate),(3,0),(2,rate)],th)
        wanted=None if ref is None else ref+(3 if ref>2 else 0)
        check('hazard_pause',f'{rate}:{th}',str(x),str(wanted))
for rate in (0,.1,.5,1):
    check('probability',str(rate),abs(active_probability(rate,2)-(1-math.exp(-rate*2)))<1e-14,True)
rejects('negative','negative duration',lambda:active_crossing([(-1,1)],1))
rejects('negative','negative rate',lambda:active_crossing([(1,-1)],1))
rejects('negative','zero threshold',lambda:active_crossing([(1,1)],0))
# Counterexamples to unsafe simplifications: equal average, missing specialty; identical documents, distinct practical ability.
check('counterexample','same mean / bottleneck A',min([1,1,0]),0)
check('counterexample','same mean / bottleneck B',min([Q(2,3)]*3)==Q(2,3),True)
check('counterexample','mean not sufficient',sum([1,1,0])==sum([Q(2,3)]*3),True)
# Composition uses frozen calibrated outputs and does not refit.
def model(name, x):
    m=json.loads((ROOT/'models'/f'{name}.json').read_text());a,b,c=x
    f={'affine':[a,b,c],'bottleneck_mix':[min(x),sum(x)/3],'complementarity':[min(x),a*b*c,sum(x)/3]}[m['form']]
    return 0.0 if m['hard_zero_on_missing_reserved_resource'] and min(x)==0 else sum(t*v for t,v in zip(m['theta'],f))
for scenario,x in {'balanced':(.8,.8,.8),'missing_specialty':(.8,.8,0),'weak_specialty':(.8,.8,.2),'no_budget':(0,.8,.8),'no_instruments':(.8,.8,0),'isolated_school':(.8,0,.8)}.items():
    team=model('team_quality',x); access=model('local_access',x); fidelity=model('execution_fidelity',x)
    rate=model('active_discovery_rate',(x[0],team,x[2]))
    check('composition_bounds',scenario,all(0<=v<=1 for v in (team,access,fidelity,rate)),True)
    rows.append({'group':'composition_trace','case':scenario,'observed':{'team':team,'access':access,'fidelity':fidelity,'rate':rate},'expected':None,'pass':None})
check('composition','budget zero',model('active_discovery_rate',(0,.8,.8)),0.0)
check('composition','instrument zero',model('active_discovery_rate',(.8,.8,0)),0.0)
check('composition','budget not sufficient',model('active_discovery_rate',(1,.1,.1))<model('active_discovery_rate',(.8,.8,.8)),True)
check('composition','access does not update competence',nonschooled(['p'],[]),['p'])
checks=[r for r in rows if r['pass'] is not None]; summary={'total':len(checks),'passed':sum(r['pass'] for r in checks),'failed':[r for r in checks if not r['pass']],'groups':{g:sum(r['group']==g for r in checks) for g in sorted(set(r['group'] for r in checks))},'status':'PASS_FIXTURE_ONLY' if all(r['pass'] for r in checks) else 'FAIL','limits':'synthetic, no empirical calibration or runtime authority; supplied hazard threshold; no production RNG/clock, no human playtest'}
(ROOT/'evidence'/'reference_raw.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2,sort_keys=True)+'\n')
(ROOT/'evidence'/'reference_receipt.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2,sort_keys=True)+'\n')
print(json.dumps(summary,ensure_ascii=False,sort_keys=True));sys.exit(bool(summary['failed']))
