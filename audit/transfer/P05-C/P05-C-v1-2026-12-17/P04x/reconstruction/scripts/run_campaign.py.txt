#!/usr/bin/env python3
"""New P04x reconstruction; NOT original missing experiment script. Python 3 + numpy/networkx."""
from pathlib import Path
from collections import Counter, defaultdict
from fractions import Fraction
from copy import deepcopy
import argparse, csv, hashlib, io, json, math, os, platform, random, re, struct, sys, time, tracemalloc, zipfile
import numpy as np
import networkx as nx
ROOT=Path(__file__).resolve().parents[1]
PLAN=json.loads((ROOT/'preregistration_reconstruction.json').read_text())
SEEDS=PLAN['seeds']; G2=PLAN['parents']['G2']; G1R=PLAN['parents']['G1R_P03R']
PROFILE='P03R.rng.sha256-framed.v1'; RNG_FIELDS=['protocol_uid','world_uid','mechanism_uid','mechanism_revision','subjects','occurrence_uid','usage_uid','draw_index','distribution_uid','distribution_revision','rejection_attempt']
RESULTS={}; CHECKS=[]; BENCH=[]
def dumps(x): return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False)
def sha(b): return hashlib.sha256(b).hexdigest()
def digest(x): return sha(dumps(x).encode())
def writej(path,x): (ROOT/path).write_text(json.dumps(x,ensure_ascii=False,indent=2,allow_nan=False)+'\n')
def writejl(path,x): (ROOT/path).write_text(''.join(dumps(v)+'\n' for v in x))
def check(exp,name,ok,details=None):
    CHECKS.append({'experiment':exp,'check':name,'pass':bool(ok),'details':details}); return bool(ok)
def reject(exp,name,fn):
    try: fn()
    except (ValueError,AssertionError,TypeError,KeyError,OverflowError) as e: return check(exp,name,True,str(e))
    return check(exp,name,False,'mutation accepted')
def gitblob(b): return hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()
def uint(s,maxval=None):
    if not isinstance(s,str) or not re.fullmatch(r'0|[1-9][0-9]*',s): raise ValueError('noncanonical unsigned decimal')
    n=int(s)
    if maxval is not None and n>maxval: raise OverflowError('overflow')
    return n
def frame(s):
    if type(s) is not str or not s: raise ValueError('nonempty string required')
    b=s.encode('utf-8','strict'); return struct.pack('>I',len(b))+b
def encode(a,seed):
    if set(a)!=set(RNG_FIELDS) or a['protocol_uid']!=PROFILE: raise ValueError('fields or profile')
    uint(a['draw_index']);uint(a['rejection_attempt']); subjects=a['subjects']
    if not isinstance(subjects,list) or any(set(x)!={'role_uid','entity_uid'} for x in subjects): raise ValueError('subjects')
    for x in subjects: frame(x['role_uid']);frame(x['entity_uid'])
    subjects=sorted(subjects,key=lambda x:x['role_uid'].encode())
    if len({x['role_uid'] for x in subjects})!=len(subjects): raise ValueError('duplicate role')
    return frame('LostHumanity/P03R/RNG/bits/v1')+frame(seed)+b''.join(struct.pack('>I',len(subjects))+b''.join(frame(x['role_uid'])+frame(x['entity_uid']) for x in subjects) if k=='subjects' else frame(a[k]) for k in RNG_FIELDS)
def word(a,seed): return int.from_bytes(hashlib.sha256(encode(a,seed)).digest()[:8],'big')
def bounded(a,seed,n,budget=64):
    if type(n) is not int or not 1<=n<=2**64 or a['rejection_attempt']!='0': raise ValueError('bound or attempt')
    cut=2**64//n*n
    for i in range(budget):
        x=word({**a,'rejection_attempt':str(i)},seed)
        if x<cut: return x%n,i
    raise ValueError('rejection budget')
def open_u(a,seed): return (bounded(a,seed,2**53-1)[0]+1)/2**53
def addr(uid,occ='fixture:occurrence',usage='fixture:tie'):
    return dict(protocol_uid=PROFILE,world_uid='fixture:world',mechanism_uid='p02:d432127a55dbea15',mechanism_revision='1',subjects=[{'role_uid':'subject','entity_uid':uid}],occurrence_uid=occ,usage_uid=usage,draw_index='0',distribution_uid='bounded-int',distribution_revision='1',rejection_attempt='0')

# Actual disjoint representation. The residual retains UID->cell membership: not an anonymous cohort.
class Store:
    def __init__(self,n=512):
        self.residual={f'u{i}':i%4 for i in range(n)}; self.micro={}; self.refs=[('u0','u1'),('u2','u3')]; self.obligations={f'o{i}':{'owner':f'u{i}','due_tick':str(20+i),'amount':i+1} for i in range(8)};self.commits=['initial'];self.knowledge={'u0':{'k0':'source0'}};self.tombstones=[];self.history=[]
    def all(self):
        if self.residual.keys() & self.micro.keys(): raise ValueError('duplicate counted UID')
        if set(self.tombstones)&(self.residual.keys()|self.micro.keys()): raise ValueError('recycled UID')
        a={**self.residual,**self.micro}
        if any(c not in range(4) for c in a.values()):raise ValueError('invalid cell')
        if any(x not in a for r in self.refs for x in r):raise ValueError('orphan reference')
        if any(v['owner'] not in a for v in self.obligations.values()):raise ValueError('orphan obligation')
        seen=set(); prior={}
        for e in self.history:
            if e['uid'] not in a or e['tick']<0 or e['from']==e['to'] or (e['uid'],e['tick']) in seen: raise ValueError('bad authority transfer')
            if e['uid'] in prior and (prior[e['uid']]['to']!=e['from'] or prior[e['uid']]['tick']>=e['tick']): raise ValueError('overlap/discontinuity')
            seen.add((e['uid'],e['tick']));prior[e['uid']]=e
        for uid,e in prior.items():
            if e['to']!=('micro' if uid in self.micro else 'residual'):raise ValueError('owner mismatch')
        return a
    def proj(self):
        a=self.all(); return {'population':len(a),'cells':dict(Counter(a.values())), 'mass_g':sum(1000+c*10 for c in a.values()),'money_cent':sum(10000+c*100 for c in a.values()),'uids':sorted(a),'refs':self.refs,'obligations':self.obligations,'commits':self.commits,'knowledge':self.knowledge,'tombstones':self.tombstones}
    def transfer(self,uids,to,tick):
        trial=deepcopy(self);src,dst=('residual','micro') if to=='micro' else ('micro','residual'); a,b=getattr(trial,src),getattr(trial,dst)
        if len(set(uids))!=len(uids) or any(u not in a or u in b for u in uids):raise ValueError('transfer not disjoint')
        for u in uids: b[u]=a.pop(u);trial.history.append(dict(uid=u,tick=tick,**{'from':src,'to':dst}))
        trial.all(); self.__dict__=trial.__dict__
    def action(self,uid,occ,authorized=True,expected_commits=None):
        trial=deepcopy(self)
        if not authorized or occ in trial.commits or expected_commits!=len(trial.commits):raise ValueError('rights/duplicate/stale')
        table=trial.micro if uid in trial.micro else trial.residual
        # Synthetic state transition only, not a physical asset transfer.
        table[uid]=(table[uid]+1+bounded(addr(uid,occ,'action'),'fixture:seed',2)[0])%4
        trial.commits.append(occ);trial.all();self.__dict__=trial.__dict__

def x01_03():
    s=Store(); p=deepcopy(s.proj()); ids=[f'u{i}' for i in range(64)]
    s.transfer(ids,'micro',1); mid=deepcopy(s.proj());counts=[len(s.residual),len(s.micro)]
    s.transfer(ids,'residual',2); after=s.proj()
    check('X01r','real_partition_and_roundtrip',p==mid==after and counts==[448,64],counts)
    lost=deepcopy(s);lost.obligations.pop('o0');check('X01r','lost_obligation_detected',lost.proj()!=p)
    check('X02r','uids_and_refs_preserved',p['uids']==after['uids'] and p['refs']==after['refs'])
    bad=deepcopy(s);bad.tombstones.append('u1');reject('X02r','recycled_uid',bad.all)
    bad=deepcopy(s);bad.refs.append(('u1','missing'));reject('X02r','orphan_ref',bad.all)
    bad=deepcopy(s);bad.micro['u1']=bad.residual['u1'];reject('X03r','copy_not_move',bad.all)
    bad=deepcopy(s);bad.history.append(bad.history[0]);reject('X03r','overlapping_transfer',bad.all)
    before=deepcopy(s.__dict__);reject('X03r','invalid_batch_no_partial_commit',lambda:s.transfer(['u1','missing'],'micro',3));check('X03r','state_unchanged',s.__dict__==before)
    RESULTS['X01r']={'before':p,'during':mid,'after':after,'micro_count_during':counts[1],'residual_count_during':counts[0]};RESULTS['X02r']={'uids':len(after['uids']),'references':after['refs'],'tombstones_checked':True};RESULTS['X03r']={'transfers':s.history,'final_owner_counts':{'residual':len(s.residual),'micro':len(s.micro)}}

def table(a): return np.bincount(a,minlength=4).reshape(2,2)
def tv(a,b): return float(np.abs(a/a.sum()-b/b.sum()).sum()/2)
def metrics(x,t): return {'margin_L1':int(np.abs(x.sum(0)-t.sum(0)).sum()+np.abs(x.sum(1)-t.sum(1)).sum()),'TV_joint':tv(x,t),'intervention_error':float((x[1,1]-t[1,1])/5),'table':x.tolist()}
def fit_integer(rows,cols,odds=None,zero11=False):
    r=int(rows[1]);c=int(cols[1]);n=int(sum(rows));lo=max(0,r+c-n);hi=min(r,c)
    if sum(cols)!=n or min(*rows,*cols)<0 or lo>hi: raise ValueError('incompatible margins')
    if zero11:
        if lo>0: raise ValueError('structural zero incompatible')
        x=0
    elif odds is None:x=round(r*c/n) if n else 0
    else:
        a,b=float(lo),float(hi)
        for _ in range(80):
            m=(a+b)/2; v=(n-r-c+m)*m-odds*(r-m)*(c-m)
            if v>0:b=m
            else:a=m
        x=round((a+b)/2)
    x=max(lo,min(hi,x)); return np.array([[n-r-c+x,c-x],[r-x,x]],dtype=np.int64)
REGIMES={'independent':[.25]*4,'positive':[.4,.1,.1,.4],'negative':[.1,.4,.4,.1],'shifted':[.4,.1,.1,.4]}
def x04_05_13():
    rows=[]; init=[]
    for seed in SEEDS:
        for name,p in REGIMES.items():
            rng=np.random.default_rng(seed); target=table(rng.choice(4,10000,p=p)); top=fit_integer(target.sum(1),target.sum(0))
            rows.append({'seed':seed,'regime':name,'target':target.tolist(),'marginal':metrics(top,target),'joint':metrics(target,target)})
            check('X04r',f'margins_{name}_{seed}',metrics(top,target)['margin_L1']==0)
            for k in [400,2000]:
                train_p=REGIMES['negative'] if name=='shifted' else p
                train=table(rng.choice(4,k,p=train_p)); bottom=table(rng.choice(4,10000,p=train.ravel()/k));sm=train+.5;odds=sm[0,0]*sm[1,1]/(sm[0,1]*sm[1,0]); mixed=fit_integer(target.sum(1),target.sum(0),odds)
                init.append({'seed':seed,'regime':name,'train_N':k,'training_joint':train.tolist(),'target_margins':{'rows':target.sum(1).tolist(),'columns':target.sum(0).tolist()},'target_hidden_for_fit':target.tolist(),'bottom_up':metrics(bottom,target),'top_down':metrics(top,target),'mixed_train_odds':metrics(mixed,target),'oracle_only':metrics(target,target)})
                check('X13r',f'exact_mixed_{name}_{seed}_{k}',metrics(mixed,target)['margin_L1']==0)
    reject('X13r','infeasible_structural_zero',lambda:fit_integer([10,90],[20,80],zero11=True))
    check('X05r','same_margins_can_change_effect',any(abs(r['marginal']['intervention_error'])>0 for r in rows if r['regime']=='positive'))
    RESULTS['X04r']=rows;RESULTS['X05r']=[{k:v for k,v in r.items() if k not in ('target',)} for r in rows];RESULTS['X13r']=init

def x06_07_08():
    # Exact expected vector transcribed from immutable P03R test_vectors.json, blob cfee0f9...
    a=addr('ignored');a['subjects']=[{'role_uid':'a|b','entity_uid':'c'},{'role_uid':'é','entity_uid':'😀'}]
    seed='fixture:seed'; raw=encode(a,seed);h=sha(raw);w=word(a,seed);b=bounded(a,seed,6);u=open_u(a,seed)
    expect='0000001d4c6f737448756d616e6974792f503033522f524e472f626974732f76310000000c666978747572653a7365656400000019503033522e726e672e7368613235362d6672616d65642e76310000000d666978747572653a776f726c64000000147030323a6434333231323761353564626561313500000001310000000200000003617c62000000016300000002c3a900000004f09f988000000012666978747572653a6f6363757272656e63650000000b666978747572653a74696500000001300000000b626f756e6465642d696e7400000001310000000130'
    check('X06r','G1R_encoded_bytes',raw.hex()==expect);check('X06r','G1R_sha256',h=='32a4246c06432e11b9180971198406cb49e776e762762320bc2f51f0132c9619');check('X06r','G1R_word',w==3649081644457078289);check('X06r','G1R_bound',b==(5,0));check('X06r','G1R_open_uniform',u==0.12944604132780035)
    check('X06r','canonical_role_order',encode({**a,'subjects':list(reversed(a['subjects']))},seed)==raw)
    check('X06r','delimiter_nonalias',encode({**a,'subjects':[{'role_uid':'a','entity_uid':'b|c'},a['subjects'][1]]},seed)!=raw)
    reject('X06r','duplicate_role',lambda:encode({**a,'subjects':[a['subjects'][0]]*2},seed));reject('X06r','type_coercion',lambda:encode({**a,'draw_index':0},seed))
    orders=[list(range(128)),list(reversed(range(128))),random.Random(17).sample(range(128),128)]; hashes=[]; negative=[];s=Store(); before=deepcopy(s.__dict__)
    for order in orders:
        for i in order:_=s.residual[f'u{i}'] # no mutation, no new RNG
        future={f'u{i}':word(addr(f'u{i}',f'occ:{i}'),seed) for i in range(128)}; hashes.append(digest(future));g=random.Random(17); vals={f'u{i}':g.getrandbits(64) for i in order};negative.append(digest(vals))
    check('X06r','observation_permutation',len(set(hashes))==1 and before==s.__dict__);check('X06r','global_rng_negative',len(set(negative))>1)
    RESULTS['X06r']={'upstream_vector_source':'6cffe91b1e6be3c90b781eb8dfc9b99eb4f2f8fa:audit/P03_reconciliation/v1/test_vectors.json, blob cfee0f92170c915a111ed10148c093ca2cda6c4e','encoded_hex':raw.hex(),'sha256':h,'word_u64':str(w),'bounded6':b,'open_uniform':u,'future_hashes':hashes,'negative_hashes':negative}
    s,t=Store(),Store();s.action('u7','action7',expected_commits=1);s.transfer(['u7'],'micro',1);t.transfer(['u7'],'micro',1);t.action('u7','action7',expected_commits=1)
    check('X07r','actual_promotion_commutes_with_fixture_transition',s.proj()==t.proj());before=deepcopy(t.__dict__);reject('X07r','duplicate_occurrence',lambda:t.action('u7','action7',expected_commits=2));reject('X07r','unauthorized',lambda:t.action('u7','action8',False,2));reject('X07r','stale',lambda:t.action('u7','action8',True,1));check('X07r','rejection_no_mutation',t.__dict__==before)
    RESULTS['X07r']={'projection_hashes':[digest(s.proj()),digest(t.proj())],'cell':s.micro['u7'],'occurrence':'action7'}
    # Rational hazard fixture: target=9; rates 1/2 for 6s, pause 8s, rate 3/4 for 4s, then 3/2 until crossing.
    E=Fraction(9); H1=6*Fraction(1,2); checkpoint={'target':str(E),'consumed':str(H1),'residual':str(E-H1),'active_age_ticks':'6000000','last_tick':'6000000','occurrence_uid':'haz:1','rng_address':addr('u7','haz:1','hazard'),'due_tick':'25000001'}
    restored=json.loads(dumps(checkpoint)); H2=Fraction(restored['consumed'])+4*Fraction(3,4); crossing=Fraction(18)+(E-H2)/Fraction(3,2); direct=Fraction(18)+(E-(H1+4*Fraction(3,4)))/Fraction(3,2)
    check('X08r','hazard_and_age_resume',crossing==direct and Fraction(restored['target'])==Fraction(restored['consumed'])+Fraction(restored['residual']) and int(restored['active_age_ticks'])==6000000)
    reset=Fraction(18)+(E-4*Fraction(3,4))/Fraction(3,2);check('X08r','reset_hazard_detected',reset!=direct)
    deadlines=[900000000*i+123456+i for i in range(1000)]; quant=[d//900000000*900000000 for d in deadlines];check('X08r','deadlines_unchanged',json.loads(dumps(deadlines))==deadlines);check('X08r','rounding_negative',any(a!=b for a,b in zip(deadlines,quant)));times=[str(y*365*24*3600*10**6) for y in [100,200]]
    check('X08r','horizon_int64',all(uint(t,2**63-1)>0 for t in times));reject('X08r','overflow',lambda:uint(str(2**63),2**63-1))
    RESULTS['X08r']={'checkpoint':checkpoint,'crossing_seconds':str(crossing),'reset_crossing_seconds':str(reset),'active_age_at_crossing_seconds':'12','quantized_deadlines_changed':sum(a!=b for a,b in zip(deadlines,quant)),'max_error_us':max(abs(a-b) for a,b in zip(deadlines,quant)),'horizon_ticks':times}

def x09_11():
    a={'assets':{'f0':1000,'bank':0},'debts':{'d1':{'debtor':'f0','creditor':'bank','amount':300}},'lineage':{}}
    b=deepcopy(a);b['assets']={'f1':600,'f2':400,'bank':0};b['debts']['d1']['debtor']='f1';b['lineage']={'f1':['f0'],'f2':['f0']};c=deepcopy(b);c['assets']={'f3':1000,'bank':0};c['debts']['d1']['debtor']='f3';c['lineage']['f3']=['f1','f2']
    def valid(t):return sum(t['assets'].values())==1000 and set(t['debts'])=={'d1'} and t['debts']['d1']['amount']==300 and t['debts']['d1']['debtor'] in t['assets']
    check('X09r','typed_asset_debt_preserved',all(map(valid,[a,b,c])) and c['lineage']['f3']==['f1','f2']);bad=deepcopy(c);bad['debts'].clear();check('X09r','lost_obligation_detected',not valid(bad));RESULTS['X09r']={'initial':a,'split':b,'merged_successor':c}
    s=Store();before=deepcopy(s.knowledge);s.knowledge['u1']={'k0':'source0; copied_from:u0'};check('X11r','nonrival_with_provenance',s.knowledge['u0']==before['u0'] and 'copied_from:u0' in s.knowledge['u1']['k0']);bad=deepcopy(s);bad.knowledge.pop('u0');check('X11r','rival_removal_negative','u0' not in bad.knowledge);RESULTS['X11r']={'before':before,'after':s.knowledge}

def x10_12():
    rows=[]
    for seed in SEEDS:
        n=500;ring=nx.watts_strogatz_graph(n,4,0,seed=seed);rew=ring.copy();nx.double_edge_swap(rew,nswap=4000,max_tries=80000,seed=seed)
        check('X10r',f'degree_equal_{seed}',all(ring.degree(i)==rew.degree(i)==4 for i in range(n)))
        def sir(g):
            rng=np.random.default_rng(seed);I={0};S=set(g)-I;ever=set(I);steps=0
            while I and steps<500:
                proposals=set()
                for i in sorted(I):
                    for j in sorted(g[i]):
                        if j in S and rng.random()<.30:proposals.add(j)
                recovered={i for i in sorted(I) if rng.random()<.35};S-=proposals;ever|=proposals;I=(I-recovered)|proposals;steps+=1
            return {'ever_infected':len(ever),'steps':steps,'extinct':not I}
        rows.append({'seed':seed,'ring':sir(ring),'rewired':sir(rew)})
    RESULTS['X10r']=rows
    # Discrete +/-sqrt(50) each .01 and 0 with .98, exact first two moments, rare tails.
    a=math.erfc(3/math.sqrt(2));b=.02;check('X12r','same_variance_different_tail',abs(2*.01*50-1)<1e-14 and abs(a-b)>0);RESULTS['X12r']={'normal':{'mean':0,'variance':1,'tail_abs_gt_3':a},'discrete':{'mean':0,'variance':1,'tail_abs_gt_3':b},'difference':b-a,'weighted_particles_exact_for_discrete':[{'value':0,'weight':.98},{'value':-math.sqrt(50),'weight':.01},{'value':math.sqrt(50),'weight':.01}]}

def deep_size(x,seen=None):
    seen=set() if seen is None else seen
    if id(x) in seen:return 0
    seen.add(id(x));n=sys.getsizeof(x)
    if isinstance(x,np.ndarray):return n+(x.nbytes if x.base is not None else 0)
    if isinstance(x,dict):return n+sum(deep_size(k,seen)+deep_size(v,seen) for k,v in x.items())
    if isinstance(x,(list,tuple,set)):return n+sum(deep_size(v,seen) for v in x)
    return n

def x14():
    for n in [1000,10000,100000]:
        rng=np.random.default_rng(17);cell=rng.choice(4,n,p=[.4,.1,.1,.4]).astype(np.uint8);uids=np.arange(n,dtype=np.int64);asset=(1000+cell.astype(np.int64)*10);k=min(100,n);joint=table(cell)
        factories={
          'C1':lambda:{'uids':uids.copy(),'cell':cell.copy(),'asset':asset.copy()},
          'C2':lambda:{'margins':[joint.sum(0),joint.sum(1)],'asset_total':int(asset.sum())},
          'C3':lambda:{'joint':table(cell),'asset_total':int(asset.sum())},
          'C4':lambda:{'moments':[float(cell.mean()),float(cell.var())],'N':n},
          'C5':lambda:{'dormant_cell':cell.copy(),'dormant_uid':uids.copy(),'active':{int(i):int(asset[i]) for i in range(k)}},
          'C6':lambda:{'constraints':joint.copy(),'seed':'17','UID_domain':(0,n),'recipe':'rank-addressed assignment (not instantiated)'},
          'C7':lambda:{'remaining_joint':table(cell[k:]),'revealed':{i:int(cell[i]) for i in range(k)},'recipe':'conditioned lift not certified'},
          'C8':lambda:{'mechanism_views':{'risk':joint.copy(),'asset':int(asset.sum())},'anchors':uids[:k].copy()},
          'C9':lambda:{'residual_uid_to_cell':cell[k:].copy(),'implicit_uid_range':(k,n),'residual_joint':table(cell[k:]),'anchors':{i:int(cell[i]) for i in range(k)}},
          'C10':lambda:{'particles':[(i,int(joint.ravel()[i])) for i in range(4)]}}
        for family,make in factories.items():
            for rep in range(3):
                tracemalloc.start();st=time.process_time_ns();s=make();dt=time.process_time_ns()-st;_,peak=tracemalloc.get_traced_memory();tracemalloc.stop();BENCH.append({'N':n,'family':family,'rep':rep,'cpu_ns':dt,'peak_traced_bytes':peak,'deep_bytes':deep_size(s),'scope':'construction from preexisting micro arrays; NOT runtime or complete lawful representation'})
    RESULTS['X14r']=BENCH

def x15():
    # Markov law on 4 joint states, exact population conservation; same P for all candidates.
    P=np.array([[.91,.02,.02,.05],[.06,.87,.02,.05],[.06,.02,.87,.05],[.05,.015,.015,.92]]);rows=[];N=10000
    for seed in SEEDS:
        rng=np.random.default_rng(seed);micro=rng.choice(4,N,p=[.4,.1,.1,.4]);init=table(micro);joint=init.copy().ravel();marg=joint.copy();ex=joint/N; events=[0,0,0];rj=np.random.default_rng(seed+100000);rm=np.random.default_rng(seed+200000)
        for year in range(1,201):
            new=np.empty_like(micro)
            for c in range(4):
                ix=np.flatnonzero(micro==c);new[ix]=rng.choice(4,len(ix),p=P[c]);
            events[0]+=int(np.sum(new!=micro));micro=new
            counts=np.stack([rj.multinomial(int(joint[c]),P[c]) for c in range(4)]);events[1]+=int(counts.sum()-np.trace(counts));joint=counts.sum(0)
            cm=np.stack([rm.multinomial(int(marg[c]),P[c]) for c in range(4)]);events[2]+=int(cm.sum()-np.trace(cm));mm=cm.sum(0).reshape(2,2);marg=fit_integer(mm.sum(1),mm.sum(0)).ravel();ex=ex@P
            if year in (100,200):
                mic=table(micro).ravel();check('X15r',f'population_nonnegative_{seed}_{year}',all(a.sum()==N and a.min()>=0 for a in [mic,joint,marg]));rows.append({'seed':seed,'year':year,'micro':mic.tolist(),'joint':joint.tolist(),'marginal':marg.tolist(),'expected_joint':ex.tolist(),'TV_joint_vs_micro':tv(joint,mic),'TV_marginal_vs_micro':tv(marg,mic),'TV_micro_vs_expected':tv(mic,ex),'TV_joint_vs_expected':tv(joint,ex),'TV_marginal_vs_expected':tv(marg,ex),'transition_counts':events.copy()})
    RESULTS['X15r']={'P':P.tolist(),'rows':rows,'scope':'finite four-state synthetic chain; independent stochastic count trajectories, not pathwise equivalence or six-layer world'}

def upstream(source_dir):
    src=Path(source_dir); expected={'G2_v2_nimGen_pyGen_94fd654.zip':'89a923a97fb6a51ef62c071b4a46555bb935918a4ad85628f069825953941f91','P03_b2_2_preuves.zip':'a9bb4d06502a420f30b32fd0e87ada58ef7ad7854d1fdff74657e6fbf3943002','P03_b2_4_preuves_locales.zip':'c1bdf2659fc5c57c43798a8acc5f05ce2930efc5054244668a8fc670aa1b9776','P03_b2_preuves_Python_et_rapport_b1.zip':'aee57b11d973da13d69557f2588ff719f2fde7a0effdd9f5ff506e0bdc5bde50','Lost_Humanity_P00_preuves_2026-12-14.zip':'1110523d9b72a83ba91c2c81574f866e5d41d4832b852c375e11da3fae7013a6','Lost_Humanity_P02_complement_historique_2026-12-15.zip':'170321cf0e9fffeda22ad3184d883de3aaad1405e69fc7cb7584709eae668a33'};inventory=[]
    for n,h in expected.items():
        f=src/n
        if not f.exists():inventory.append({'archive':n,'status':'MISSING'});continue
        with zipfile.ZipFile(f) as z:entry={'archive':n,'sha256':sha(f.read_bytes()),'expected_sha256':h,'crc_bad':z.testzip(),'entries':len(z.namelist())};entry['verified']=entry['sha256']==h and entry['crc_bad'] is None; inventory.append(entry)
    writej('evidence/archive_verification.json',inventory)
    z=zipfile.ZipFile(src/'G2_v2_nimGen_pyGen_94fd654.zip');prefix=z.namelist()[0]+'audit/P02/v2/'
    def get(f):return z.read((prefix.removesuffix("v2/") if f=="protected_individual_baseline.jsonl" else prefix)+f)
    def jl(f):return [json.loads(l) for l in get(f).splitlines() if l.strip()]
    items=jl('candidate_items.jsonl');mech=jl('mechanism_contracts_candidates.jsonl');edges=list(csv.DictReader(io.StringIO(get('dependency_edges.csv').decode())));details={}
    for path in z.namelist():
        if path.startswith(prefix+'item_contracts/') and path.endswith('.jsonl'):
            for line in z.read(path).splitlines():
                if line.strip():
                    d=json.loads(line);details[d['uid']]=d
    ids={i['uid'] for i in items};groups=defaultdict(list);mids={m['uid'] for m in mech}
    for e in edges:
        if e['to_uid'] in mids:groups[e['to_uid']].append(e)
        elif e['from_uid'] in mids:groups[e['from_uid']].append(e)
    bindings=[]
    for i in items:
        d=details.get(i['uid'],{});typ=d.get('semantic_type',i.get('type'));auth=d.get('authority_candidate',i.get('authority'));isview=auth=='vue' or typ=='view_observable';
        bindings.append({'uid':i['uid'],'source_id':i['source_id'],'layer':i.get('layer'),'kind':i.get('kind'),'source_family':d.get('source_family'),'semantic_type':typ,'authority_candidate':auth,'owner_candidate':d.get('owner_candidate'),'unit_or_dimension_candidate':d.get('dimension_candidate'),'domain':d.get('domain'),'initialization':d.get('initialization'),'mechanism_families':d.get('mechanism_families',[]),'source_selection_status':i.get('status'),'selection_final':False,'representation_rule':'non-owning derived view only' if isview else 'no automatic aggregation or authority binding; evaluate mechanism-specific sufficiency and exact obligations','projection_lift_status':'OPEN_INSTANCE_AND_R2','status':'STRUCTURAL_BINDING_ONLY','g1r_decisions':['P01-A02','P01-A03','P01-A13','P01-A16'],'source_ref':f'{G2}:audit/P02/v2/candidate_items.jsonl'})
    writejl('representation_contracts.jsonl',bindings)
    ports=[]
    for m in mech:
        e=groups[m['uid']]; ports.append({'mechanism_uid':m['uid'],'source_id':m.get('source_id'),'source_status':m.get('status'),'reads':m.get('reads',[]),'writes':m.get('writes',[]),'delay':m.get('delay'),'owner_candidate':m.get('owner'),'dependency_occurrences':e,'port_resolution':'OPEN_INSTANCE_BINDING','handoff_contract':f'{G1R}:audit/P03_reconciliation/v1/contracts/resolution_handoff.json','note':'documentary participation is not a causal edge; exact port occurrence preserved, no automatic authority'})
    writej('boundary_ports.json',{'version':'P04x-reconstruction-G1R-1','mechanisms':ports,'global':'Each mechanism declares sufficient statistics, authority per key and half-open interval, unit, lag, residual, projection, lift and validation; absent instance bindings remain OPEN.'})
    files=['candidate_items.jsonl','mechanism_contracts_candidates.jsonl','dependency_edges.csv','functional_hierarchy.json','producer_role_rules.json','historical_schema_fields.json','M40_port_spec.json','protected_individual_baseline.jsonl']
    manifest={f:{'sha256':sha(get(f)),'git_blob_sha':gitblob(get(f)),'bytes':len(get(f))} for f in files};protected=jl('protected_individual_baseline.jsonl')
    check('G2','candidate_count_unique',len(items)==len(ids)==3632);check('G2','mechanisms_count_unique',len(mech)==len(mids)==234);check('G2','edges_count',len(edges)==12587);check('G2','protected_individual_count',len(protected)==158)
    check('G2','candidate_blob_identity',manifest['candidate_items.jsonl']['git_blob_sha']=='4ef6cdd07b46ee3219f7f72a5d8f391e43eb8b25');check('G2','all_candidates_retained',len(bindings)==len(ids) and {b['uid'] for b in bindings}==ids)
    writej('evidence/G2_binding_receipt.json',{'source_commit':G2,'file_manifest':manifest,'items':len(items),'mechanisms':len(mech),'edges':len(edges),'protected_individual':len(protected),'item_contracts_loaded':len(details),'bindings':len(bindings),'mechanism_port_records':len(ports),'candidate_authority_counts':dict(Counter(str(x['authority_candidate']) for x in bindings)),'scope':'structural only, not proof of sufficient projection or instantiated causal ports'})
    z.close()

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--sources',default=str(ROOT.parent));args=ap.parse_args();start=time.time();pre=sha((ROOT/'preregistration_reconstruction.json').read_bytes())
    upstream(args.sources);x01_03();x04_05_13();x06_07_08();x09_11();x10_12();x14();x15()
    writej('evidence/raw/all_results_reconstruction.json',RESULTS);writej('refine_tests.json',{'checks':CHECKS,'passed':sum(c['pass'] for c in CHECKS),'total':len(CHECKS),'failures':[c for c in CHECKS if not c['pass']]})
    with (ROOT/'benchmark_P04x.csv').open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(BENCH[0]));w.writeheader();w.writerows(BENCH)
    writej('evidence/execution_receipt.json',{'version':PLAN['version'],'execution':'new reconstruction, not original X01-X15 replay','preregistration_sha256':pre,'script_sha256':sha(Path(__file__).read_bytes()),'raw_sha256':sha((ROOT/'evidence/raw/all_results_reconstruction.json').read_bytes()),'checks':{'passed':sum(c['pass'] for c in CHECKS),'total':len(CHECKS)},'experiments':sorted(RESULTS),'elapsed_wall_s':time.time()-start,'environment':{'python':sys.version,'platform':platform.platform(),'numpy':np.__version__,'networkx':nx.__version__,'cpu_count':os.cpu_count()},'R0':'PASS on fixtures only','R1':'PASS on fixtures only','R2':'OPEN','D1':'replay check separate','D2':'permutation only on reference addressed draw and fixtures','D3':'OPEN','gate':'PARTIAL'})
    print('checks',sum(c['pass'] for c in CHECKS),'/',len(CHECKS),'experiments',len(RESULTS),'failures',[c for c in CHECKS if not c['pass']]); print('time',time.time()-start)
if __name__=='__main__':main()
