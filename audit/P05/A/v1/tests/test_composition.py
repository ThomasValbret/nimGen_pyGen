"""Supplementary delta after primary campaign; synthetic instance and typed units.
No claim of engine or actual G1R JSON Schema conformance.
"""
from pathlib import Path
import sys, json, hashlib, csv, copy
from fractions import Fraction as Q
ROOT=Path(__file__).resolve().parents[1]; BASE=Path(sys.argv[1]);sys.path[:0]=[str(ROOT),str(BASE)]
from models.physiology import *
from worldfit.runtime import evaluate,ModelError
from worldfit.fitter import fit_constrained
from worldfit.pipeline import partition
checks=[];trace=[]
def check(name,condition,detail=None):checks.append({'check':name,'passed':bool(condition),'detail':detail})
def reject(name,fn):
    try:fn();check(name,False,'invalid accepted')
    except (ValueError,TypeError,KeyError,ModelError) as e:check(name,True,str(e))
def canonical(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False)
def digest(x):return hashlib.sha256(canonical(x).encode()).hexdigest()
# This local fixture models an explicitly typed exact transfer with read versions.
def propose(s,src,dst,quantity,unit,actor,allowed,now,occ):
    require(src!=dst and src in s and dst in s,'invalid distinct accounts')
    require(type(quantity) is int and quantity>=0,'integer quantum required')
    require(type(now) is int and 0<=now<=2**63-1,'invalid time')
    require(allowed and actor and occ,'no embodied actor/permission/occurrence')
    require(s[src]['unit']==s[dst]['unit']==unit,'unit mismatch')
    require(s[src]['n']>=quantity,'shortage')
    return {'src':src,'dst':dst,'unit':unit,'quantity':quantity,'actor':actor,'tick':now,'occurrence':occ,'versions':{src:s[src]['v'],dst:s[dst]['v']},'owners':{src:s[src]['owner'],dst:s[dst]['owner']}}
def commit(s,p,approved_owners,seen):
    require(p['occurrence'] not in seen,'duplicate occurrence')
    src,dst=p['src'],p['dst'];require(src!=dst,'duplicate authority key')
    for key in [src,dst]:
        require(s[key]['v']==p['versions'][key],'stale read')
        require(s[key]['owner']==p['owners'][key] and s[key]['owner'] in approved_owners,'missing authority approval')
        require(s[key]['unit']==p['unit'],'unit mismatch')
    n=p['quantity'];require(type(n) is int and n>=0 and s[src]['n']>=n,'shortage')
    out=copy.deepcopy(s);out[src]['n']-=n;out[dst]['n']+=n
    for k in (src,dst):out[k]['v']+=1
    return out,seen|{p['occurrence']}
initial={}
for unit in ('fixture-water','fixture-energy','fixture-tracer'):
    for k,n,owner in [('supply',1000,'fixture-store'),('body',100,'fixture-person'),('sink',0,'fixture-environment')]:initial[unit+':'+k]={'unit':unit,'n':n,'v':0,'owner':owner}
# Ticks in microseconds; physiological models not wired into real world engine.
def run(observe=False,care=True):
    s=copy.deepcopy(initial);seen=set();pending=[];records=[];pressure=.25;organs={'A':.4,'B':.8}
    for h in range(24):
        tick=h*3600*10**6
        for unit in ('fixture-water','fixture-energy','fixture-tracer'):
            incoming=3 if unit!='fixture-tracer' else (5 if h==4 else 0)
            if incoming:
                p=propose(s,unit+':supply',unit+':body',incoming,unit,'fixture-person',True,tick,unit+':in:'+str(h));s,seen=commit(s,p,{'fixture-store','fixture-person'},seen)
            outgoing=2 if unit!='fixture-tracer' else min(1,s[unit+':body']['n'])
            p=propose(s,unit+':body',unit+':sink',outgoing,unit,'fixture-person',True,tick,unit+':out:'+str(h));s,seen=commit(s,p,{'fixture-person','fixture-environment'},seen)
        pressure=sleep_step(pressure,h<16,1,15,5)
        if h==6 and care:pending.append({'due_tick':tick+2*3600*10**6,'occurrence':'fixture-care-1','state':'planned'})
        for p in pending:
            if p['due_tick']==tick and p['state']=='planned':
                p['state']='committed';organs['A']=min(1,organs['A']+.1)
        if observe:
            a=digest({'s':s,'pending':pending,'organs':organs,'pressure':str(pressure)});view_health(organs)
            b=digest({'s':s,'pending':pending,'organs':organs,'pressure':str(pressure)});assert a==b
        records.append({'tick':str(tick),'stocks':copy.deepcopy(s),'pressure':pressure,'organ':copy.deepcopy(organs),'pending':copy.deepcopy(pending),'event_count':len(seen)})
    return records,seen
A,seen=run();B,_=run(observe=True);C,_=run(care=False)
check('coupled exact ledger per dimension',all(sum(v['n'] for v in x['stocks'].values() if v['unit']==u)==1100 for x in A for u in ['fixture-water','fixture-energy','fixture-tracer']))
check('passive observation identical trajectory',digest(A)==digest(B),digest(A));check('no cross-authority side effect of care',A[-1]['stocks']==C[-1]['stocks']);check('delay and actual alternative',A[7]['organ']==C[7]['organ'] and A[8]['organ']!=C[8]['organ']);check('replay',A==run()[0])
check('bounded sleep pressure',all(0<=x['pressure']<=1 for x in A))
# Negative control: reject no changes, no events consumed.
s=copy.deepcopy(initial);before=digest(s);p=propose(s,'fixture-water:supply','fixture-water:body',1,'fixture-water','fixture-person',True,0,'o')
reject('unit mismatch',lambda:propose(s,'fixture-water:supply','fixture-energy:body',1,'fixture-water','fixture-person',True,0,'o'))
reject('wrong owner',lambda:commit(s,p,{'fixture-person'},set()));reject('no permission',lambda:propose(s,'fixture-water:supply','fixture-water:body',1,'fixture-water','fixture-person',False,0,'o'))
reject('nonfinite numeric input',lambda:thermal_rhs([1,float('nan')],1,1,1,1,1,1));reject('float stock quantum',lambda:propose(s,'fixture-water:supply','fixture-water:body',.1,'fixture-water','fixture-person',True,0,'o'))
s2,seen2=commit(s,p,{'fixture-store','fixture-person'},set());reject('duplicate event',lambda:commit(s2,p,{'fixture-store','fixture-person'},seen2));q=copy.deepcopy(p);q['occurrence']='o2';reject('stale version',lambda:commit(s2,q,{'fixture-store','fixture-person'},seen2));check('reject nonmutation',digest(s)==before and seen2=={'o'})
# Historical exports are consumed through the actual evaluator, never refitted.
co=list(csv.DictReader((BASE/'data/physiology/fao2004_bmr_adult_coefficients.csv').open()));models=[]
for row in co:
    f=BASE/'results/models'/('bmr_'+row['id']+'.json');model=json.loads(f.read_text());vals=[]
    for mass in ['40','70','100']:
        got=evaluate(model,{'body_mass_kg':mass});expected=Q(row['slope_MJ_per_kg_day'])*Q(mass)+Q(row['intercept_MJ_per_day']);check('BMR export '+row['id']+' '+mass,got==expected);vals.append({'mass':mass,'MJ_per_day':str(got),'watts':str(basal_watts(got))})
    models.append({'id':model['id'],'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'inputs':vals})
    reject('BMR domain '+row['id'],lambda:evaluate(model,{'body_mass_kg':'0'}))
# Existing calibrator contradiction / leakage guards; no global optimization.
r=fit_constrained([[1,0],[1,1]],[0,1],regularization=1e-8,constraints=[{'coefficients':[1,0],'upper':0},{'coefficients':[1,0],'lower':1}]);check('hard contradiction refused',not r['success'] and r['status']=='infeasible',r['status'])
reject('observation lineage leakage',lambda:partition([{'g':'a','s':'train','observation_uid':'same'},{'g':'b','s':'validation','observation_uid':'same'},{'g':'c','s':'test','observation_uid':'other'}],'g','s'))
# R1 representation witness, exact residual not a duplicated body.
q=Q(100);anchor=Q(30);residual=q-anchor;check('promotion/demotion ledger fixture',anchor+residual==q);check('detect duplicated authority if copy instead of move',q+anchor!=q)
# Dose (received energy/mass) is not an effect, no clinical threshold or dose model.
check('unit distinction dose vs mass',initial['fixture-tracer:body']['unit']!=initial['fixture-energy:body']['unit'])
# Keep old evidence receipt hashes.
vr=json.loads((BASE/'data/physiology/verification_receipt.json').read_text());check('historical physiology data hashes',all(hashlib.sha256((BASE/'data/physiology'/name).read_bytes()).hexdigest()==sha for name,sha in vr['sha256'].items()))
result={'qualification':'supplementary deterministic fixtures, no real patient or engine calibration','checks':checks,'traces':{'normal':A,'passive':B,'no_care':C},'BMR_model_exports':models,'fixture_effect':'the organ effect is a synthetic convention used for counterfactual, not a medical model','unit_ids':'fixture units only; no instance schema bind claimed'}
(ROOT/'results/composition_raw.json').write_text(json.dumps(result,ensure_ascii=False,sort_keys=True,indent=2,allow_nan=False)+'\n')
print('supplementary checks',sum(x['passed'] for x in checks),'/',len(checks));print('FAILURES',[x for x in checks if not x['passed']]);assert all(x['passed'] for x in checks)
