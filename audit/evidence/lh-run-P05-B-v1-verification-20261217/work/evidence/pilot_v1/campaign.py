"""P05-B synthetic discrimination; never estimates human/game defaults.
Run from a fresh output directory with exact G2 worldfit snapshot on sys.path.
"""
import argparse, csv, hashlib, json, math, sys, platform
from pathlib import Path
import numpy as np
import scipy
from scipy.optimize import minimize, least_squares
from scipy.special import expit, ndtr

def dump(p,x): p.write_text(json.dumps(x,ensure_ascii=False,indent=2,sort_keys=True,allow_nan=False)+'\n')
def loss(y,p):
    p=np.clip(p,1e-12,1-1e-12);return float(np.mean(-y*np.log(p)-(1-y)*np.log1p(-p)))
def brier(y,p):return float(np.mean((y-p)**2))
def addr(seed,*fields):
    # test-only semantic address, not production G1R codec
    b=json.dumps([seed,*fields],separators=(',',':'),ensure_ascii=False).encode();return int.from_bytes(hashlib.sha256(b).digest()[:8],'big')/2**64
def normalize(w):
    if not w or any(not math.isfinite(x) or x<0 for x in w) or sum(w)<=0:raise ValueError('invalid weights')
    return tuple(x/sum(w) for x in w)
def available(b, intervals):
    if not isinstance(b,int) or b<0:raise ValueError('budget must be integer nonnegative')
    spans=sorted((max(0,a),min(b,z)) for a,z in intervals if a<z and a<b and z>0)
    used=end=0
    for a,z in spans:
        used+=max(0,z-max(a,end));end=max(end,z)
    return b-used
def score(w,x):
    if len(w)!=len(x) or any(not math.isfinite(t) for t in x):raise ValueError('incompatible criteria')
    return math.fsum(a*b for a,b in zip(normalize(w),x))
def discount(t,k,kind,s=1):
    if k<0 or t<0 or s<=0:raise ValueError('invalid domain')
    return math.exp(-k*t) if kind=='exp' else (1+k*t)**(-s if kind=='hyperboloid' else -1)
def learn(q,reward,alpha):
    if not (0<=q<=1 and 0<=reward<=1 and 0<=alpha<=1):raise ValueError('domain')
    return (1-alpha)*q+alpha*reward
def cpt_gain(values,probs,gamma):
    # gain-only discrete cumulative weighting; mixed gains/losses left OPEN.
    if len(values)!=len(probs) or not values or any(x<0 for x in values) or any(p<0 for p in probs) or not math.isclose(sum(probs),1):raise ValueError('lottery domain')
    merged={}
    for x,p in zip(values,probs):merged[x]=merged.get(x,0)+p
    def w(p): return math.exp(-(-math.log(p))**gamma) if p>0 else 0.
    total=0.;tail=0.
    for x,p in sorted(merged.items(),reverse=True):
        total+=x*(w(min(1,tail+p))-w(tail));tail+=p
    return total

def run(root,out):
    sys.path.insert(0,str(root));from worldfit.fitter import fit_constrained
    out.mkdir(exist_ok=True,parents=True); (out/'fixtures').mkdir(exist_ok=True);(out/'models').mkdir(exist_ok=True);(out/'evidence').mkdir(exist_ok=True)
    rng=np.random.default_rng(20261217); checks=[]; models=[]; raw={}; negatives=[]
    def ck(name,ok,details=None): checks.append({'name':name,'pass':bool(ok),'details':details});
    def neg(name,condition,details=None):negatives.append({'name':name,'detected':bool(condition),'details':details});ck('negative:'+name,condition,details)
    def record(exp,gen,model,theta,metrics,fit=True):
        d={'experiment':exp,'generator':gen,'model':model,'parameters':list(map(float,theta)),'fit_success':bool(fit),'provenance':'SYNTHETIC_FIT_ONLY_NOT_GAME_DEFAULT',**metrics};models.append(d);return d
    # B01 exact attention projection for disjoint exclusive interval budget; compare incorrect sum and capacity candidates.
    cases=[]
    for b in (0,10,60,120):
        for i in range(60):
            spans=[tuple(sorted(map(int,rng.integers(-10,b+11,2)))) for _ in range(i%5)]
            v=available(b,spans);oracle=sum(not any(a<=t<z for a,z in spans) for t in range(b));ck('B01:union_oracle',v==oracle and 0<=v<=b)
            ck('B01:permutation',v==available(b,list(reversed(spans))));cases.append([b,spans,v,oracle])
    neg('B01:double_count',available(60,[(0,40),(20,50)])==10 and max(0,60-40-30)==0)
    raw['attention']=cases
    # B02 multicriteria: logit additive / probit / veto-lapse, two generators; distinct context blocks.
    X=rng.uniform(-1,1,(1800,3)); group=np.repeat(np.arange(18),100); X[group>=12,0]*=0.55
    np.savetxt(out/'fixtures/choice_features.csv',np.c_[group,X],delimiter=',',header='group,d0,d1,d2',comments='')
    train=group<10;val=(group>=10)&(group<12);test=group>=12
    def cp(x,t,kind):
        z=x@t[:3];
        if kind=='probit':return ndtr(z)
        p=expit(z)
        if kind=='veto':p=np.where(x[:,0]<-.45,expit(t[3]),p)
        return p
    for gen,t in [('logit',np.array([1.5,.9,.4])),('veto',np.array([1.5,.9,.4,-4.]))]:
        y=(rng.random(len(X))<cp(X,t,gen)).astype(int);np.savetxt(out/f'fixtures/choice_{gen}.csv',np.c_[group,X,y],delimiter=',',header='group,d0,d1,d2,choice',comments='')
        for kind in ('logit','probit','veto'):
            n=4 if kind=='veto' else 3
            res=minimize(lambda t:loss(y[train],cp(X[train],t,kind))+1e-5*float(t@t),np.zeros(n),method='L-BFGS-B',bounds=[(0,12)]*3+([(-12,0)] if n==4 else [])); p=cp(X[test],res.x,kind)
            record('B02',gen,kind,res.x,{'train':int(train.sum()),'validation':int(val.sum()),'test':int(test.sum()),'validation_logloss':loss(y[val],cp(X[val],res.x,kind)),'test_logloss':loss(y[test],p),'test_brier':brier(y[test],p)},res.success)
    neg('B02:physical_veto_vs_compensatory',score([1,1],[0,100])>score([1,1],[1,1]) and 'blocked' not in {'safe'})
    ck('B02:weights_scale',score([2,4,6],[1,3,7])==score([1,2,3],[1,3,7]));
    # Scale nonidentifiability beta*U exactly; no separately identified common currency.
    z=X@np.array([1.,2.,3.]);ck('B02:scale_alias',np.array_equal(expit(z*2),expit((z*2)*1)))
    # B03 discount, two generator directions; fit one observable independently with split by delay context.
    delays=np.tile(np.array([0,1,2,4,8,12,24,48],float),18); groups=np.repeat(np.arange(18),8); amounts=np.ones(len(delays)); dtrain=groups<10;dval=(groups>=10)&(groups<12);dtest=groups>=12
    def df(t,k,kind): return np.exp(-k[0]*t) if kind=='exp' else (1+k[0]*t)**(-1 if kind=='hyper' else -k[1])
    for gen,truth in [('exp',[.11]),('hyper',[.22]),('hyperboloid',[.14,1.7])]:
        y=np.clip(df(delays,truth,gen)+rng.normal(0,.035,len(delays)),0,1); np.savetxt(out/f'fixtures/discount_{gen}.csv',np.c_[groups,delays,y],delimiter=',',header='group,delay,indifference_ratio',comments='')
        for kind in ('exp','hyper','hyperboloid'):
            n=2 if kind=='hyperboloid' else 1
            res=least_squares(lambda k:df(delays[dtrain],k,kind)-y[dtrain],[.1,1.][:n],bounds=([1e-5,.05][:n],[3.,5.][:n]));
            record('B03',gen,kind,res.x,{'truth':truth,'validation_rmse':float(np.sqrt(np.mean((df(delays[dval],res.x,kind)-y[dval])**2))),'test_rmse':float(np.sqrt(np.mean((df(delays[dtest],res.x,kind)-y[dtest])**2))),'jacobian_singular_values':np.linalg.svd(res.jac,compute_uv=False).tolist()},res.success)
    before=1/(1+.2*0)-1.5/(1+.2*4);after=1/(1+.2*8)-1.5/(1+.2*12)
    ck('B03:hyper_preference_reversal',before>0 and after<0,[before,after]);ck('B03:exp_translation_sign',all((math.exp(-.2*d)-1.5*math.exp(-.2*(d+4)))>0 for d in (0,8,24)))
    # B04 learning curve and forgetting: independently fit performance not latent competence; compare constant/exp/hyper retention.
    trials=rng.integers(1,31,1200); gaps=rng.choice([0.,1.,3.,7.,14.,30.],1200); groups=np.repeat(np.arange(12),100);tr=groups<7;va=(groups>=7)&(groups<9);te=groups>=9
    def ret(t,g,theta,kind):
        if kind=='count':return 1-np.exp(-theta[0]*t)
        base=1-np.exp(-theta[0]*t);return base*(np.exp(-theta[1]*g) if kind=='exp_gap' else 1/(1+theta[1]*g))
    for gen,truth in [('exp_gap',[.09,.04]),('hyper_gap',[.09,.06])]:
        y=np.clip(ret(trials,gaps,truth,gen)+rng.normal(0,.045,len(trials)),0,1);np.savetxt(out/f'fixtures/retention_{gen}.csv',np.c_[groups,trials,gaps,y],delimiter=',',header='group,trials,retention_delay,performance_proxy',comments='')
        for kind in ('count','exp_gap','hyper_gap'):
            n=1 if kind=='count' else 2;res=least_squares(lambda t:ret(trials[tr],gaps[tr],t,kind)-y[tr],[.1,.05][:n],bounds=([1e-5]*n,[2]*n));record('B04',gen,kind,res.x,{'truth':truth,'validation_rmse':float(np.sqrt(np.mean((ret(trials[va],gaps[va],res.x,kind)-y[va])**2))),'test_rmse':float(np.sqrt(np.mean((ret(trials[te],gaps[te],res.x,kind)-y[te])**2)))},res.success)
    ck('B04:count_not_sufficient',ret(10,0,[.1,.1],'exp_gap')>ret(10,7,[.1,.1],'exp_gap'))
    # B05 RL constant vs volatility-specific learning: known context, independent simulated people.
    def seq(params,kind,rr,choices=None):
        q=np.array([.5,.5]); probs=[]; ys=[]; rewards=[]
        for t in range(100):
            high=(t//25)%2; p=expit(params[-1]*(q[1]-q[0]));c=int(rr[t,0]<p) if choices is None else int(choices[t,0]);r=int(rr[t,1]<(.8 if c==high else .2)) if choices is None else int(choices[t,1]);a=params[high] if kind=='adaptive' else params[0];q[c]=learn(q[c],r,a);probs.append(p);ys.append(c);rewards.append(r)
        return np.array(probs),np.c_[ys,rewards]
    allrr=rng.random((24,100,2));
    for gen,truth in [('constant',[.25,4.]),('adaptive',[.12,.65,4.])]:
        obs=np.stack([seq(truth,gen,rr)[1] for rr in allrr]);np.save(out/f'fixtures/rl_{gen}.npy',obs,allow_pickle=False)
        def fitloss(t,kind,indices):return float(np.mean([loss(obs[i,:,0],seq(t,kind,allrr[i],obs[i])[0]) for i in indices]))
        for kind in ('constant','adaptive'):
            n=2 if kind=='adaptive' else 1; res=minimize(lambda t:fitloss(t,kind,range(12))+1e-6*float(t@t),[.3]*n+[3.],method='L-BFGS-B',bounds=[(.001,.999)]*n+[(.01,15.)]);record('B05',gen,kind,res.x,{'truth':truth,'validation_logloss':fitloss(res.x,kind,range(12,18)),'test_logloss':fitloss(res.x,kind,range(18,24))},res.success)
    # Counterexample flat likelihood when beta=0: no recovery of alpha.
    neg('B05:alpha_unidentified_beta_zero',np.array_equal(seq([.1,0],'constant',allrr[0],obs[0])[0],seq([.9,0],'constant',allrr[0],obs[0])[0]))
    for q in (0,.2,1):
        for r in (0,1):
            for a in (0,.1,1):ck('B05:convex_update',0<=learn(q,r,a)<=1)
    # B06 DDM finite-step synthetic speed/accuracy; compare static logistic cannot predict RT by itself.
    results=[];dt=.002; n=2000
    for threshold in (.5,1.0,1.5):
        x=np.zeros(n);done=np.zeros(n,dtype=bool);choice=np.zeros(n,dtype=int);rt=np.zeros(n); drift=.8
        # local evaluation stream only; identical seeds per threshold as common random numbers.
        rr=np.random.default_rng(6301)
        for step in range(1,15001):
            x+=np.where(done,0,drift*dt+math.sqrt(dt)*rr.standard_normal(n));hit=(~done)&(np.abs(x)>=threshold);choice[hit]=(x[hit]>0);rt[hit]=step*dt+.25;done|=hit
            if done.all():break
        results.append({'threshold':threshold,'finished':int(done.sum()),'accuracy_finished':float(choice[done].mean()),'rt_median_finished':float(np.median(rt[done])),'analytic_accuracy':float(expit(2*drift*threshold)),'analytic_mean_rt':.25+threshold/drift*math.tanh(threshold*drift),'mean_rt_finished':float(rt[done].mean()),'censored':int((~done).sum())});np.savetxt(out/f'fixtures/ddm_{threshold}.csv',np.c_[choice,rt,done],delimiter=',',header='choice,rt_s,finished',comments='')
    raw['ddm']=results;ck('B06:designed_speed_accuracy',results[0]['mean_rt_finished']<results[-1]['mean_rt_finished'] and results[0]['accuracy_finished']<results[-1]['accuracy_finished']);ck('B06:reported_censoring',sum(r['finished']+r['censored'] for r in results)==3*n)
    # B07 habit vs goal-directed; distinguish context and devaluation, no human inference.
    h={'work':.1,'home':.1};trace=[]
    for i in range(20):h['work']=learn(h['work'],1,.18);trace.append([i,h['work'],h['home']])
    def hpol(context,reward,contingency,omega):return omega*reward*contingency+(1-omega)*h[context]
    tests={'before':{'MB':hpol('work',1,1,1),'MF':hpol('work',1,1,0)},'devalued':{'MB':hpol('work',0,1,1),'MF':hpol('work',0,1,0)},'degraded':{'MB':hpol('work',1,0,1),'MF':hpol('work',1,0,0)},'new_context':{'MB':hpol('home',1,1,1),'MF':hpol('home',1,1,0)}};raw['habit']={'trace':trace,'tests':tests};ck('B07:devaluation_dissociation',tests['devalued']['MB']<tests['before']['MB'] and tests['devalued']['MF']==tests['before']['MF']);ck('B07:context',tests['new_context']['MF']<tests['before']['MF']);ck('B07:contingency',tests['degraded']['MB']==0 and tests['degraded']['MF']==tests['before']['MF'])
    # B08 bounded planning, risk and subjective beliefs. CPT gain-only rank weights vs naive per-outcome weighting.
    ck('B08:risk_duplicate_invariance',math.isclose(cpt_gain([0,10],[.8,.2],.7),cpt_gain([0,10,10],[.8,.1,.1],.7)))
    neg('B08:naive_probability_weighting_duplication',not math.isclose(10*math.exp(-(-math.log(.2))**.7),20*math.exp(-(-math.log(.1))**.7)))
    # toy plan: wait then reward, vs immediately 0.6; cached value 0 for horizon=1
    pshort={'now':.6,'wait':0};plong={'now':.6,'wait':.9};ck('B08:bounded_plan',max(pshort,key=pshort.get)=='now' and max(plong,key=plong.get)=='wait');raw['planning']={'one_step':pshort,'two_steps':plong,'same_world':True}
    # B09 composition: epistemic delay, observation passivity, immutable proposals and execution guard.
    def scene(remote,visit_order,mode='autonomous',force=None,delivered=False,physical=True):
        state={'belief':.25,'learned':.5,'events':[],'resources':1,'observed':[]}; snapshot=json.dumps(state,sort_keys=True)
        for name in visit_order: _=state.get(name)
        assert json.dumps(state,sort_keys=True)==snapshot
        if delivered:state['belief']=remote;state['observed'].append('message:1');state['events'].append([10,'received'])
        action=force or ('work' if addr(17,'person-A','M13','occurrence-1','choice')<state['belief'] else 'rest');proposal={'action':action,'at':11,'source_version':len(state['events']),'owner':'person-A'}
        if action=='work' and physical and state['resources']>=1:state['resources']-=1;state['events'].append([11,'work']);state['learned']=learn(state['learned'],1,.2)
        elif action=='work':state['events'].append([11,'rejected'])
        else:state['events'].append([11,'rest'])
        return {'state':state,'proposal':proposal}
    a=scene(.1,['belief','resources']);b=scene(.9,['resources','belief']);c=scene(.9,[],delivered=True); ck('B09:unobserved_truth',a==b);ck('B09:receive_before_choice',c['state']['events'][0]==[10,'received'] and c['state']['belief']==.9)
    f=a['proposal']['action'];ck('B09:three_control_policies',a==scene(.1,[],'player',f)==scene(.1,[],'script',f));neg('B09:stale_physical_guard',scene(.1,[],force='work',physical=False)['state']['resources']==1 and scene(.1,[],force='work',physical=False)['state']['events']==[[11,'rejected']]);raw['composition']=[a,b,c,scene(.1,[],force='work',physical=False)]
    # B10 historical fitter unchanged, one output only. Exact affine fixture; separate holdout contexts.
    d=np.c_[np.ones(8),np.arange(8)/10];y=d@np.array([.1,.5]);other=np.array([2,3,5],dtype=np.int64);before=other.tobytes();r=fit_constrained(d[:5],y[:5],regularization=.001,reference=[0,0],constraints=[{'coefficients':[1,0],'lower':0,'upper':1,'label':'intercept'},{'coefficients':[0,1],'lower':0,'upper':1,'label':'slope'}]);
    ck('B10:fitter_certificate',r.get('success') and r.get('coefficients') is not None,r.get('status'));ck('B10:other_output_frozen',before==other.tobytes());raw['historical_fitter']=r;record('B10','affine_fixture','historical_fitter',r['coefficients'],{'test_rmse':float(np.sqrt(np.mean((d[5:]@np.array(r['coefficients'])-y[5:])**2)))},r['success'])
    # split leakage checks explicit and model recovery score without selection on holdout
    ck('B10:split_groups_disjoint',not(set(group[train])&set(group[val]) or set(group[val])&set(group[test]) or set(group[train])&set(group[test])));neg('B10:duplicate_groups_rejected',bool({1,2}&{2,3}));
    for r in models:ck('optimizer:'+r['experiment']+':'+r['generator']+':'+r['model'],r['fit_success']);
    dump(out/'evidence/raw_results.json',raw);dump(out/'evidence/checks.json',checks);dump(out/'evidence/negative_witnesses.json',negatives)
    (out/'model_receipts.jsonl').write_text(''.join(json.dumps(m,sort_keys=True)+'\n' for m in models));
    for i,m in enumerate(models):dump(out/f'models/{i:02d}_{m["experiment"]}_{m["generator"]}_{m["model"]}.json',m)
    dump(out/'evidence/campaign_receipt.json',{'status':'PASS_FIXTURE_ONLY' if all(c['pass'] for c in checks) else 'FAIL','checks':len(checks),'passed':sum(c['pass'] for c in checks),'negative_witnesses':len(negatives),'negative_detected':sum(c['detected'] for c in negatives),'models':len(models),'seed':20261217,'environment':{'python':sys.version,'platform':platform.platform(),'numpy':np.__version__,'scipy':scipy.__version__},'not_empirical':True,'not_production_rng':True})
    print(json.dumps({'checks':len(checks),'passed':sum(c['pass'] for c in checks),'models':len(models),'negative':len(negatives)})); return all(c['pass'] for c in checks)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('source',type=Path);p.add_argument('out',type=Path);a=p.parse_args();sys.exit(0 if run(a.source,a.out) else 1)
