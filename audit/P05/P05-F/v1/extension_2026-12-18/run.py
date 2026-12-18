"""Additive P05-F campaign. Stdlib only; uses the immutable earlier bank fixture.
Run without -O. CLI: python -B run.py --parent ../completion_2026-12-18 --out NEW_DIR.
All identifiers in the world fixture are labels, not G2 instance UIDs.
"""
import argparse, csv, hashlib, itertools, json, math, sys
from copy import deepcopy
from fractions import Fraction as F
from pathlib import Path

HERE=Path(__file__).resolve().parent
P=json.loads((HERE/'protocol.json').read_text())

def dump(path,obj):
    path.write_text(json.dumps(obj,sort_keys=True,indent=2,ensure_ascii=False)+'\n')

def table(path,rows):
    with path.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n'); w.writeheader(); w.writerows(rows)

def avg(a): return sum(a,F(0))/len(a)

def empirical(out):
    cols=P['empirical']['targets']; data={}
    for r in csv.DictReader((HERE/'margins.csv').open()):
        data[(r['sector'],int(r['year']))]=[F(r[k]) for k in cols]
    groups=sorted({g for g,y in data}); assert len(groups)==9 and len(data)==27
    rows=[]; crossing={}; metrics={};
    for g in groups:
        others=[h for h in groups if h!=g]
        variants={k:[] for k in P['empirical']['variants']}
        for i,k in enumerate(cols):
            prev,now,target=[data[g,y][i] for y in (2015,2019,2023)]
            drift=avg([data[h,2019][i]-data[h,2015][i] for h in others])
            preds=[avg([data[h,2019][i] for h in others]),now,now+(now-prev),now+drift,now+((now-prev)+drift)/2]
            for model,pred in zip(variants,preds):
                variants[model].append(pred)
                rows.append(dict(sector=g,target=k,model=model,observed=str(target),predicted=str(pred),error=str(pred-target)))
        for model,v in variants.items():
            crossing[model]=crossing.get(model,0)+int(not v[0]<=v[1]<=v[2])
    for model in P['empirical']['variants']:
        rr=[r for r in rows if r['model']==model]
        def measure(r):
            e=[F(x['error']) for x in r]; return {'n':len(e),'MAE_pp':round(float(avg([abs(x) for x in e])),6),'RMSE_pp':round(math.sqrt(float(avg([x*x for x in e]))),6)}
        metrics[model]={'all':measure(rr),'per_output':{k:measure([r for r in rr if r['target']==k]) for k in cols},'crossing_sectors':crossing[model],'negative_q1_missed':sum(r['target']=='q1' and F(r['observed'])<0<=F(r['predicted']) for r in rr)}
    table(out/'empirical_predictions.csv',rows)
    return {'profiles':len(data),'observed_quantiles':len(data)*3,'holdout_targets':27,'predictions':len(rows),'metrics':metrics,'source_sha256':hashlib.sha256((HERE/'margins.csv').read_bytes()).hexdigest(),'identification':'Three quantiles do not identify distribution tails, covariance or firm-level behavior. Temporal split exploratory; group-out drift uses observed baseline of target group, not cold start.'}

def composition(out,parent):
    # Pin imported code; refuse changed source rather than silently using a later fixture.
    script=parent/'campaign.py'; assert hashlib.sha256(script.read_bytes()).hexdigest()=='8f00442486687f46ca8fc7fa6a19faf8634093fbbc072b9f0ec3599290afeccc'
    sys.path.insert(0,str(parent)); import campaign as bank
    c=P['composition']; names=list(c['factor_grid']); traces=[]; rows=[]
    def fingerprint(s): return bank.digest(s)
    def verify(s):
        bank.validate(s['bank']); vals=[s[k] for k in ('source','input','finished','buyer_goods','consumed')]+[q for due,q in s['transit']]
        assert all(type(x) is int and x>=0 for x in vals) and sum(vals)==c['stock_initial']
        assert all(due>s['tick'] for due,q in s['transit'])
    def purchase(s,q,allowed):
        before=fingerprint(s); assert type(q) is int
        if not allowed or q<=0 or q>s['finished']: return None
        try:
            proposed=bank.transition(s['bank'],f"sale-{s['tick']}",s['bank']['version'],s['tick'],'pay',True,source='buyer|A|X',target='seller|B|X',quantity=q*c['unit_price'])
        except ValueError:
            assert fingerprint(s)==before; return None
        n=deepcopy(s); n['bank']=proposed; n['finished']-=q; n['buyer_goods']+=q; verify(n)
        assert fingerprint(s)==before; return n
    def scenario(args,observe):
        delay,cash,reserve,loan,transport,buyer=args
        s=dict(tick=0,source=c['stock_initial'],input=0,finished=0,buyer_goods=0,consumed=0,transit=[],bank=bank.opening(reserve,cash))
        if loan: s['bank']=bank.transition(s['bank'],'loan',0,0,'originate',True,account='buyer|A|X',instrument='loan',principal=loan,due=c['loan_due'])
        verify(s); log=[]
        for t in range(c['horizon_ticks']):
            s['tick']=t; arrived=sum(q for due,q in s['transit'] if due==t); s['transit']=[(due,q) for due,q in s['transit'] if due>t]; s['input']+=arrived
            dispatched=min(s['source'],c['dispatch_cap']) if transport else 0; s['source']-=dispatched
            if dispatched:s['transit'].append((t+delay,dispatched))
            produced=min(s['input'],c['workshop_cap']); s['input']-=produced;s['finished']+=produced; verify(s)
            before=fingerprint(s); demand=c['demand_per_tick']; planned=min(demand,s['finished']); rejected=False; sold=0
            # Test refusal of the whole tentative order before smaller explicit offers.
            if planned and purchase(s,planned,buyer) is None: rejected=True; assert fingerprint(s)==before
            for q in range(planned,0,-1):
                n=purchase(s,q,buyer)
                if n is not None:s=n;sold=q;break
            used=s['buyer_goods'];s['consumed']+=used;s['buyer_goods']=0; verify(s)
            before=fingerprint(s); arrears=bank.observe(s['bank'],t).get('loan',{}).get('arrears',0)
            if observe:
                for _ in range(7): assert bank.observe(s['bank'],t).get('loan',{}).get('arrears',0)==arrears;verify(s)
            assert fingerprint(s)==before
            if not buyer:assert sold==0
            if not transport:assert arrived==produced==sold==0
            assert s['bank']['deposits']['buyer|A|Y']==9
            log.append(dict(tick=t,arrived=arrived,dispatched=dispatched,produced=produced,sold=sold,unmet=demand-sold,refused_full_offer=int(rejected),source=s['source'],input=s['input'],finished=s['finished'],in_transit=sum(q for due,q in s['transit']),consumed=s['consumed'],buyer_deposit=s['bank']['deposits']['buyer|A|X'],seller_deposit=s['bank']['deposits']['seller|B|X'],reserves_A=s['bank']['reserves']['A|X'],reserves_B=s['bank']['reserves']['B|X'],arrears=arrears))
        return log,fingerprint(s)
    for args in itertools.product(*(c['factor_grid'][k] for k in names)):
        log,state=scenario(args,False); assert (log,state)==scenario(args,True)
        ident=len(rows); base=dict(zip(names,args))
        traces.extend([dict(case=ident,**r) for r in log]); rows.append(dict(case=ident,**base,produced=sum(r['produced'] for r in log),sold=sum(r['sold'] for r in log),unmet=sum(r['unmet'] for r in log),refused_full_offers=sum(r['refused_full_offer'] for r in log),arrears=log[-1]['arrears'],state_sha256=state))
    table(out/'composition_cases.csv',rows);table(out/'composition_ticks.csv',traces)
    idx={tuple(r[k] for k in names):r for r in rows}; pairs=[]
    for i,k in enumerate(names):
        lo,hi=c['factor_grid'][k]; p=[]
        for a,r in idx.items():
            if a[i]!=lo:continue
            b=list(a);b[i]=hi;p.append(idx[tuple(b)]['sold']-r['sold'])
        pairs.append(dict(factor=k,low=lo,high=hi,pairs=len(p),sold_increase=sum(x>0 for x in p),sold_decrease=sum(x<0 for x in p),unchanged=sum(x==0 for x in p),min_delta=min(p),max_delta=max(p)))
    return dict(cases=len(rows),ticks=len(traces),observations_neutral=len(rows),refused_full_offers=sum(r['refused_full_offers'] for r in rows),paired_interventions=pairs,qualification='synthetic only; delayed material, bank payment single authority, consumption sink; not G1R binding; no legal or human validation')

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--parent',type=Path,required=True);ap.add_argument('--out',type=Path,required=True);a=ap.parse_args();a.out.mkdir(parents=True,exist_ok=False)
    dump(a.out/'summary.json',dict(empirical=empirical(a.out),composition=composition(a.out,a.parent.resolve())))
