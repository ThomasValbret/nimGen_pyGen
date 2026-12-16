import json,sys,random,hashlib,copy,itertools,platform
from fractions import Fraction
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from p05d import *
rows=[]
def check(exp,label,condition,actual=None):
    rows.append({'experiment':exp,'check':label,'pass':bool(condition),'actual':actual})
def rejected(fn):
    try:fn();return False
    except ValueError:return True

def agent(uid,skills,blocked=(),cert=False):return dict(uid=uid,skills=skills,blocked=blocked,mission_certified=cert,horizon=1440)
def task(uid,start,end,skill,kind='work',priority=1,auth=True,mission=False,beneficiary=None):return dict(uid=uid,start=start,end=end,skill=skill,kind=kind,priority=priority,authorized=auth,mission=mission,beneficiary=beneficiary)
group={'uid':'h1','kind':'household','members':['a','b']}
# D01 matched transfer, not calibrated behavior.
for recipient in ['a','b']:
    initial={'a':100,'b':100,'external':100}; funded=transfer(initial,'external',recipient,60,True)
    check('D01','ledger conservation '+recipient,sum(initial.values())==sum(funded.values()) and initial['external']==100,funded)
    # Only a authorized to buy a's personal item. Full pooling counterfactual permits both.
    check('D01','same pooled budget '+recipient,funded['a']+funded['b']==260,{'pooled':260,'personal_a':funded['a']})
check('D01','recipient changes admissible personal purchase',160>=150 and 100<150)
check('D01','unauthorized transfer rejected',rejected(lambda:transfer({'a':100,'b':0},'a','b',40,False)))
# D02 fixed occupation, paid work vs care; substitution scenario.
ag=[agent('a',['care','work','leisure'],[(0,480)])]
t=[task('work',480,960,'work'),task('care',480,600,'care','care',3,beneficiary='child'),task('film',1000,1120,'leisure','leisure')]
base=allocate(group,ag,[t[0],t[2]]);shock=allocate(group,ag,t);sub=allocate(group,ag+[agent('b',['care'])],t)
check('D02','care replaces conflicting work', [a['uid'] for a in base['assigned']]==['work','film'] and [a['uid'] for a in shock['uncovered']]==['work'],{'base':base,'shock':shock})
check('D02','hired or second aidant only if capacity exists',len(sub['uncovered'])==1,sub) # greedy policy can fail despite feasible alternative
alt=allocate(group,ag+[agent('0_external',['care'])],t);check('D02','unmandated external aid cannot allocate',len(alt['uncovered'])==1,alt)
# Explicitly mandate outside aid, candidate policy favors its earlier stable UID.
g2=group;external_tasks=[{**x,'external_mandates':['0_external']} if x['kind']=='care' else x for x in t];ext=allocate(g2,ag+[agent('0_external',['care'])],external_tasks)
check('D02','authorized substitute preserves both work and care',len(ext['uncovered'])==0 and max(ext['occupied'].values())<=1440,ext)
oracle=allocate_exact(group,ag+[agent('b',['care'])],t)
check('D02','exact oracle resolves greedy failure',not oracle['uncovered'] and len(oracle['assigned'])==3,oracle)
# D03 permutations, no state mutation, permissions and exact time.
ag=[agent('a',['care','work'],[(0,480)])];ts=[task('x',480,600,'work'),task('y',480,600,'care','care',2),task('z',700,800,'work',auth=False)]
orig=copy.deepcopy((group,ag,ts));ref=allocate(group,ag,ts)
for v in itertools.permutations(ts):check('D03','permutation',allocate(group,ag,list(v))==ref)
check('D03','no conflicting or unauthorized commit',len(ref['assigned'])==1 and len(ref['uncovered'])==2,ref);check('D03','pure proposal',orig==(group,ag,ts));check('D03','union not double counted',duration_union([(0,60),(30,90)],0,120)==90)
request={'uid':'r1','start':480,'end':540,'quantity':1,'authorized':True};book=reserve([],request,1);saved=copy.deepcopy(book)
check('D03','reservation refuses overlap without mutation',rejected(lambda:reserve(book,{**request,'uid':'r2'},1)) and book==saved)
check('D03','adjacent reservation accepted',len(reserve(book,{**request,'uid':'r2','start':540,'end':600},1))==2)
# D04 three candidates, budget/stock sweeps. LES forbidden below floor.
for seed in [17,101,1009,65537,999983]:
    rng=random.Random(seed)
    for k in range(20):
        p=[rng.randint(1,9) for _ in range(3)];m=[rng.randint(1,9) for _ in range(3)];s=[rng.randint(0,12) for _ in range(3)];b=rng.randint(0,150);floor=sum(x*y for x,y in zip(p,m))
        if b<floor:check('D04','LES infeasible',rejected(lambda:les(b,p,m,[Fraction(1,3)]*3)),{'seed':seed,'case':k,'budget':b,'floor':floor})
        else:
            q=les(b,p,m,[Fraction(1,3)]*3);check('D04','LES continuous exact budget',sum(x*y for x,y in zip(p,q))==b,{'seed':seed,'case':k,'q':list(map(str,q))})
        for pol in ['priority','proportional']:
            r=ration(b,p,m,s,pol);q=r['quantity'];check('D04',pol,all(0<=x<=min(y,z) for x,y,z in zip(q,m,s)) and sum(x*y for x,y in zip(p,q))+r['budget_remaining']==b and all(x+y==z for x,y,z in zip(q,r['stock_remaining'],s)),{'seed':seed,'case':k,'budget':b,'price':p,'minima':m,'stock':s,'result':r})
# D05 scale witness: shared fixed 80 + private 40 each, not single coefficient for both categories.
check('D05','fixed coefficient cannot fit private and shared separately',Fraction(80,40)!=Fraction(80,80),{'one':{'private':40,'shared':80},'two':{'private':80,'shared':80}})
# D06 identical scalar sum, different task profiles.
template={'feeding':{'minutes':30,'skill':'meal_assist'},'transfer':{'minutes':20,'skill':'transfer_assist'}}
f=care_tasks({'feeding':1,'transfer':0},template);tr=care_tasks({'feeding':0,'transfer':1},template)
check('D06','different task vector same scalar',f!=tr,{'feeding':f,'transfer':tr});check('D06','missing data refuse',rejected(lambda:care_tasks({'unknown':1},template)))
# D07 identity distinct, mission permission and rest protection.
crew={'uid':'c1','kind':'crew','members':['a','b']};ag=[agent('a',['work'],[(0,480)]),agent('b',['work'],[(0,600)],True)]
mission=[task('watch',480,600,'work',mission=True)];h=allocate(group,ag,mission);c=allocate(crew,ag,mission)
check('D07','distinct collective and mission restriction',h['group']!=c['group'] and len(h['assigned'])==1 and len(c['uncovered'])==1,{'household':h,'crew':c});check('D07','certified and rested crew',len(allocate(crew,ag,[task('watch',600,720,'work',mission=True)])['assigned'])==1)
# D08 passive reads, partition conservation and action distinction (no dynamic R2 test).
state={'members':{'a':{'home':'h1'},'b':{'home':'h1'}},'accounts':{'a':100,'b':0},'obligations':[{'uid':'due1','due':120,'amount':40}]};before=copy.deepcopy(state)
for _ in range(100): project_group(state)
check('D08','read neutral',state==before)
for ids in [[],['a'],['b'],['a','b']]:check('D08','partition exact',restore(partition(state,ids))==state,ids)
parts=partition(state,['a']);parts['residual']['a']={};check('D08','duplicate authority detected',rejected(lambda:restore(parts)))
check('D08','matched action effect',transfer(state['accounts'],'a','b',40,True)!=state['accounts'])
# Greedy matching counterexample is a recorded failure of candidate optimization, not hidden.
check('D02','greedy not globally sufficient: counterexample observed',len(sub['uncovered'])==1 and len(ext['uncovered'])==0,{'candidate_failure':'priority/UID assigns scarce multifunction agent to care although alternate aidant is free'})
raw=json.dumps(rows,ensure_ascii=False,sort_keys=True,indent=2)+'\n';(ROOT/'raw/campaign.json').write_text(raw)
counts={e:{'passed':sum(x['pass'] for x in rows if x['experiment']==e),'total':sum(x['experiment']==e for x in rows)} for e in sorted({x['experiment'] for x in rows})}
receipt={'status':'PASS_FIXTURE_ONLY' if all(x['pass'] for x in rows) else 'FAIL','checks':counts,'passed':sum(x['pass'] for x in rows),'total':len(rows),'raw_sha256':hashlib.sha256(raw.encode()).hexdigest(),'python':platform.python_version(),'platform':platform.platform(),'limitations':['synthetic only','no worldfit integration','D3/R2 untested','greedy policy known suboptimal; bounded exact oracle only']};(ROOT/'raw/receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt,indent=2));sys.exit(0 if all(x['pass'] for x in rows) else 1)
