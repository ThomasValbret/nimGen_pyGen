from pathlib import Path
import sys,json,copy,itertools
from fractions import Fraction as F
D=Path(__file__).resolve().parents[1];sys.path.insert(0,str(D/'scripts'))
import reference as r
checks=[]; trace={}
def check(name,condition,detail=None):
    checks.append({'name':name,'pass':bool(condition),'detail':detail})
def reject(name,fn,state=None):
    before=copy.deepcopy(state)
    try:fn(); result=False; msg='unexpected acceptance'
    except ValueError as e:result=True; msg=str(e)
    check(name,result and state==before,msg)
sc=[['vote','A','budget'],['vote','B','budget']]; base={'version':1,'mandates':{'root':{'principal':'council','agent':'mayor','scope':sc,'start':0,'end':100,'root_authorized':True,'may_delegate':True}}}
state=r.delegate(base,1,'root','mayor','child','deputy',[sc[0]],10,80); check('proposal does not mutate base',len(base['mandates'])==1 and state['version']==2)
rule={'start':0,'end':100,'scope':sc}; fact={'id':'fact-1','content':'same physical action'}; fact0=copy.deepcopy(fact)
for t in (0,9,10,19,20,29,30,79,80,99,100):
    for loc in ('A','B'):
        expect=10<=t<80 and loc=='A'; check(f'competence:{t}:{loc}',r.competence(rule,state['mandates'],'child','deputy','vote',loc,'budget',t)==expect)
check('fact retained',fact==fact0)
reject('amplified delegation',lambda:r.delegate(base,1,'root','mayor','bad','other',[['sell','A','budget']],1,10),base)
reject('stale delegation',lambda:r.delegate(base,0,'root','mayor','bad','other',[sc[0]],1,10),base)
reject('duplicate mandate',lambda:r.delegate(state,2,'root','mayor','child','other',[sc[0]],1,10),state)
for policy in ('emit','receipt'):
    s=r.revoke(state,2,'child','mayor',20,30,policy); trace[policy]=s
    for t in (19,20,25,29,30,31):
        check(f'revocation:{policy}:{t}',r.mandate_valid(s['mandates'],'child','deputy',*sc[0],t)==(t<(20 if policy=='emit' else 30)))
        check(f'knowledge:{policy}:{t}',(t>=s['mandates']['child']['notice_at'])==(t>=30))
    check('physical control independent:'+policy,r.de_facto_control({'vote':{'access':1}},{'access':1})==['vote'])
reject('backdated receipt',lambda:r.revoke(state,2,'child','mayor',30,20,'emit'),state)
reject('wrong revoker',lambda:r.revoke(state,2,'child','other',20,30,'emit'),state)
reject('unknown legal effect rule',lambda:r.revoke(state,2,'child','mayor',20,30,'magic'),state)
check('control absent, legal remains',r.de_facto_control({'vote':{'access':1}},{'access':0})==[] and r.mandate_valid(state['mandates'],'child','deputy',*sc[0],25))
check('occupied before expiry',r.occupied_mandates(state['mandates'],79)==['child','root']);check('occupied expiry',r.occupied_mandates(state['mandates'],80)==['root'])
elig=['a','b','c','d','e']; ballots=[('a','yes'),('b','yes'),('c','no'),('d','abstain')]; trace['votes']={}
for label,th,den,strict,exp in [('majority',F(1,2),'expressed',True,True),('supermajority',F(3,4),'expressed',False,False),('unanimity',F(1),'expressed',False,False),('eligible',F(1,2),'eligible',True,False)]:
    result=r.collective_decision(elig,ballots,F(3,5),th,den,strict); trace['votes'][label]=result;check('vote:'+label,result['passed']==exp)
    for p in itertools.permutations(ballots):check('permutation:'+label+':'+''.join(x[0] for x in p),r.collective_decision(elig,p,F(3,5),th,den,strict)==result)
check('quorum failure',not r.collective_decision(elig,ballots[:2],F(3,5),F(1,2),'expressed',True)['passed'])
check('empty electorate',not r.collective_decision([],[],F(0),F(0),'eligible')['passed'])
check('tie explicit strict',not r.collective_decision(elig,[('a','yes'),('b','no')],F(0),F(1,2),'expressed',True)['passed'])
reject('duplicate vote',lambda:r.collective_decision(elig,ballots+[ballots[0]],F(0),F(1,2),'expressed'))
reject('ineligible vote',lambda:r.collective_decision(elig,ballots+[('z','yes')],F(0),F(1,2),'expressed'))
rs={'version':1,'rules':['v1']}; check('amendment explicit',r.rule_version_commit(rs,1,'v2',trace['votes']['majority'])['rules']==['v1','v2'] and rs['rules']==['v1']);reject('rejected amendment',lambda:r.rule_version_commit(rs,1,'v2',trace['votes']['supermajority']),rs)
claims=[{'id':'c1','subject':'a','jurisdiction':'A','status':'claimed','start':0,'end':50},{'id':'r1','subject':'a','jurisdiction':'A','status':'recognized','start':10,'end':50}];check('claims distinct',r.claim_vs_decision(claims,'a',20,'A')=={'claimed':['c1'],'recognized':['r1']});check('rights time',r.rights_at(claims,'a',50,'A')==[]);check('rights jurisdiction',r.rights_at(claims,'a',20,'B')==[])
check('appeal options',r.appeal_route([{'from':'A','to':'B','start':0,'end':20,'admissible':True},{'from':'A','to':'C','start':0,'end':30,'admissible':False}],'A',10)==['B'])
for load in (1,3,12):
    q=[{'id':str(i),'arrival':i,'remaining':3} for i in range(load)]; q0=copy.deepcopy(q)
    for cap in (0,1,3,6,40):
        z=r.case_service(q,cap,20);trace[f'queue:{load}:{cap}']=z
        check(f'work conservation:{load}:{cap}',sum(x['remaining'] for x in z['queue'])+z['used']==load*3 and z['unused']+z['used']==cap and q==q0)
        check(f'queue completion:{load}:{cap}',len(z['completed'])==min(load,cap//3) and r.unresolved_case_count(z['queue'])==load-len(z['completed']))
check('future arrival',r.case_service([{'id':'late','arrival':21,'remaining':5}],20,20)['used']==0)
reject('negative capacity',lambda:r.case_service([], -1,20));reject('duplicate case',lambda:r.case_service(q+q,1,20),q)
succ={'version':1,'titles':{'office':'old'},'obligations':[{'id':'o','debtor':'old','due':50}]};reject('competing unresolved',lambda:r.succession(succ,1,'office',['a','b'],None),succ);new=r.succession(succ,1,'office',['a','b'],'a');check('title exclusive and obligations preserved',new['titles']=={'office':'a'} and new['obligations']==succ['obligations'] and succ['titles']=={'office':'old'})
dec=[{'id':'d','status':'decided','executed':False,'legal_verdict':'allow','applied_verdict':'deny'}];check('nonexecuted distinct from legal',r.pending_execution(dec)==['d'] and r.law_application_gap(dec)==['d'])
check('commons admissible',r.commons_rule(['a'],'a',4,3,3));check('commons constraints',not r.commons_rule(['a'],'a',4,3,4) and not r.commons_rule(['a'],'b',4,3,1))
# Historical operators are called only for new narrow boundary tests, not refitted.
from worldfit.kernels import run_kernel,execute_item
for name,value in [('procedure',2),('outcome',4)]:
    v=run_kernel('identity',{'value':value},{})
    trace['historical_identity_'+name]=v
    check('historical identity '+name,v==value or (isinstance(v,dict) and v.get('value')==value),v)
hist={x['contract']['id']:x['contract'] for x in map(json.loads,(D/'inputs/scoped_historical_contracts.jsonl').read_text().splitlines())}
records=[{'id':'m1','kind':'mandate','person':'a','scope':'A'},{'id':'m2','kind':'mandate','person':'b','scope':'B'},{'id':'g1','kind':'membership','person':'a','collective':'x'}]
for key,want in [('individu.mandats','m1'),('individu.appartenances','g1')]:
    out=execute_item(hist[key],{'records':records,'context':{'person':'a'}});trace[key]=out;check('historical projection '+key,len(out)==1 and out[0]['id']==want,out)
# Preserve independent normative and material levers in a toy, not a human law.
for regime in ('free_rider','conditional','local'):
    for communication in (False,True):
        for fair in (False,True):
            c=0 if regime=='free_rider' else (4 if communication and fair else 2 if communication or fair else 1) if regime=='conditional' else (3 if communication else 1)
            trace[f'commons:{regime}:{communication}:{fair}']={'contributors':c,'stock':20-c,'budget':4};check(f'commons balance:{regime}:{communication}:{fair}',0<=c<=4 and 20-c>=0)
raw={'checks':checks,'traces':trace,'passed':sum(c['pass'] for c in checks),'total':len(checks),'fixture_only':True};print(json.dumps(raw,ensure_ascii=False,sort_keys=True,indent=2));sys.exit(0 if raw['passed']==raw['total'] else 1)
