"""Additional counterfactual witnesses. These are designed scenarios, not measurements."""
import json, math, itertools
from pathlib import Path
from fractions import Fraction as Q
from reference import active_crossing, eligible, knowledge_gap, stage, places, enroll, nonschooled, cohort_success
ROOT=Path(__file__).resolve().parents[1]
checks=[]; traces=[]
def check(name, observed, expected):
    checks.append(dict(name=name, observed=observed, expected=expected, passed=observed==expected))
def trace(name, **values):traces.append(dict(name=name, **values))
def load(name):return json.loads((ROOT/'models'/f'{name}.json').read_text())
def model(name,x):
    m=load(name);a,b,c=x
    f={'affine':[a,b,c],'bottleneck_mix':[min(x),sum(x)/3],'complementarity':[min(x),a*b*c,sum(x)/3]}[m['form']]
    return 0. if m['hard_zero_on_missing_reserved_resource'] and min(x)==0 else sum(t*v for t,v in zip(m['theta'],f))
# Exogenous, already validated resource reservations; identical draws per counterfactual.
# Midpoint quantiles are deterministic quadrature, not random samples or a production RNG.
thresholds=[-math.log1p(-(i+.5)/128) for i in range(128)]
scenarios={'baseline':(.6,.7,.7),'more_funding_only':(1,.7,.7),'no_instruments':(1,.7,0),'weak_team':(1,.15,.7),'complementary_team':(.6,.9,.7),'no_hard_prerequisite':(.6,.9,.7),'soft_accelerator_absent':(.6,.9,.7)}
counts={}
for name,x in scenarios.items():
    # The last scenario uses an illustrative soft multiplier; no calibration or adoption.
    raw=model('active_discovery_rate',x);hard=(name!='no_hard_prerequisite');soft=.65 if name=='soft_accelerator_absent' else 1
    rate=raw*soft if eligible([hard],True) else 0.
    hits=sum(t<=rate*4 for t in thresholds);counts[name]=hits
    trace(name,inputs=x,eligible=hard,rate_per_fixture_interval=rate,discovery_quantile_count=hits,total_quantiles=128,horizon=4,thresholds=thresholds)
check('hard_guard_blocks',counts['no_hard_prerequisite'],0)
check('zero_reserved_equipment_blocks',counts['no_instruments'],0)
check('soft_absence_not_hard_gate',0<counts['soft_accelerator_absent']<=counts['complementary_team'],True)
check('higher_funding_not_guaranteed_discovery',counts['more_funding_only']<128,True)
check('funds_not_substitute_for_team',counts['weak_team']<counts['baseline'],True)
# A two-period knowledge inventory with independently provided successful practice events.
# No learning curve: the practitioner set is supplied by the owning learning/demography ports.
known={'method_A','method_B'}
for name,practitioners in [('before',{'method_A','method_B'}),('expert_loss',{'method_A'}),('archive_only',set()),('mentored_successor',{'method_A','method_B'})]:
    gap=knowledge_gap(known,practitioners);trace(name,known=sorted(known),practitioners=sorted(practitioners),local_gap=gap)
    check(name,len(gap),{'before':0,'expert_loss':1,'archive_only':2,'mentored_successor':0}[name])
# Equal total seat-equivalent capacity, different placement and loss vulnerability.
central={'A':12,'B':0,'C':0};distributed={'A':4,'B':4,'C':4}
for topology,sites in [('central',central),('distributed',distributed)]:
    trace(topology,total_seats=sum(sites.values()),surviving_after_A_loss=sum(v for k,v in sites.items() if k!='A'))
check('same_pre_shock_total',sum(central.values()),sum(distributed.values()))
check('centralized_shock_survivors',sum(v for k,v in central.items() if k!='A'),0)
check('distributed_shock_survivors',sum(v for k,v in distributed.items() if k!='A'),8)
# Centralization may nevertheless be necessary for a costly installation that needs contiguous capacity.
check('centralized_indivisible_capacity',max(central.values())>=8,True)
check('distributed_indivisible_capacity',max(distributed.values())>=8,False)
# Distinct skill complementarity and redundant teams; no team-size empirical law.
for name,x in [('balanced',(.6,.6,.6)),('specialty_missing',(.9,.9,0))]:trace(name,coverage=x,mean=sum(x)/3,quality=model('team_quality',x))
check('same_mean_not_same_quality',model('team_quality',(.6,.6,.6))>model('team_quality',(.9,.9,0)),True)
# No adoption ownership: test distinct transitions, not historical adoption record erasure.
check('negative_validation_permitted',stage(True,False,True,True,False)['capacity'],False)
check('validated_without_local_reproducibility',stage(True,True,True,False,False)['capacity'],False)
check('capacity_without_new_adoption',stage(True,True,True,True,False)['adoption_external'],False)
# Exact rational active clock resumes without resetting threshold.
check('pause_resume_with_same_residual',str(active_crossing([(1,Q(1,2)),(10,0),(2,Q(1,2))],1)),str(Q(12)))
# Demonstrate unequal access with the same total city supply; admissions remain external ranked inputs.
for name,caps in [('broad',(4,4,4)),('scarce_staff',(4,1,4)),('scarce_material',(4,4,1))]:
    n=places(caps);selected=enroll(range(5),list(range(5)),n);trace(name,seats=n,enrolled=list(selected),nonschooled=nonschooled(range(5),selected))
check('capacity_not_learning','competence' not in stage(True,False,True,False,False),True)
# Same total skills but different co-location: marginals insufficient for joint task.
check('marginal_equivalence_not_joint',cohort_success([(1,1),(0,0)])!=cohort_success([(1,0),(0,1)]),True)
result={'status':'PASS_FIXTURE_ONLY' if all(r['passed'] for r in checks) else 'FAIL','passed':sum(r['passed'] for r in checks),'total':len(checks),'checks':checks,'traces':traces,'limitations':['synthetic quadrature and hypothetical capacity; no estimated effect','one active interval scale, no canonical RNG','external authorizations, skill updates and adoption not implemented','small/large team causal effect remains uncalibrated','not human playability']}
(ROOT/'evidence'/'discrimination_raw.json').write_text(json.dumps(result,sort_keys=True,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({k:result[k] for k in ('status','passed','total')},sort_keys=True));assert result['passed']==result['total']
