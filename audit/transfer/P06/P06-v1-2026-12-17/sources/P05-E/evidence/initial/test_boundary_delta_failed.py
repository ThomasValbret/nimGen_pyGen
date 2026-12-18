"""Targeted correction only; preserve initial synthetic models and evidence."""
import pathlib,sys,json,hashlib,copy
D=pathlib.Path(__file__).resolve().parents[1];sys.path[:0]=[str(D/'src'),str(D/'inputs')]
from reference import *
from kernels_reference import run_kernel
from fractions import Fraction
checks=[]; trace=[]; negative=[]
def check(name,v): checks.append({'id':name,'passed':bool(v)})
def reject(name,fn,s=None):
    before=deepcopy(s)
    try: fn()
    except (ValueError,TypeError) as e: check(name,True);negative.append({'id':name,'message':str(e)})
    else:check(name,False)
    if s is not None:check(name+'.rollback',s==before)
def ev(eid,kind,uid,day,**kwargs): return dict(id=eid,kind=kind,uid=uid,tick=day*DAY_US,**kwargs)
s=init_state()
def commit(e):
    global s
    old=deepcopy(s); s=transition(s,e); check(e['id']+'.atomic_prefix',s['events'][:-1]==old['events']);
    check(e['id']+'.balance',all(resident_ledger(s,r,c)['residual']==0 for r in ['A','B'] for c in [None,'C0','C1']))
    places={'A','B'}|{p['location'] for p in s['people'].values() if p['location'] and str(p['location']).startswith('TRANSIT:')}
    check(e['id']+'.physical_partition',sum(count_physical(s,r) for r in places)==count_world(s));check(e['id']+'.residential_partition',sum(count_residents(s,r) for r in ['A','B'])==count_world(s))
    trace.append({'event':s['events'][-1],'world':count_world(s),'residents':{r:resident_ledger(s,r) for r in ['A','B']},'cohort_ledgers':{r:{c:resident_ledger(s,r,c) for c in ['C0','C1']} for r in ['A','B']},'physical':{r:count_physical(s,r) for r in sorted(places)}})
for e in [ev('e1','entry','a',0,residence='A',cohort='C0'),ev('e2','entry','b',0,residence='A',cohort='C0'),ev('e3','entry','c',0,residence='A',cohort='C0'),ev('e4','conception','a',1,other_parent='b',due=5*DAY_US,consent=True,eligible=True),ev('e5','depart','a',2,destination='B',arrival=6*DAY_US,authorized=True),ev('e6','depart','c',2,destination='B',arrival=6*DAY_US,authorized=True)]:commit(e)
reject('second_conception',lambda:transition(s,ev('bad','conception','a',2,other_parent='b',due=8*DAY_US,consent=True,eligible=True)),s)
commit(ev('e7','birth','d',5,parent='a',other_parent='b',gestation_id='e4',cohort='C1'));commit(ev('e8','death','c',5))
reject('incomplete_arrival',lambda:transition(s,ev('bad','arrive','a',6,journey_id='e5')),s)
reject('duplicate_passenger',lambda:transition(s,ev('bad','arrive','a',6,journey_id='e5',passengers=['a','d','d'])),s)
commit(ev('e9','arrive','a',6,journey_id='e5',passengers=['a','d']));check('baby_arrives',s['people']['d']['location']=='B' and s['people']['d']['journey'] is None);check('arrival_not_residency',s['people']['d']['residence']=='A')
commit(ev('e10','settle','a',6,destination='B',authorized=True));commit(ev('e11','settle','d',6,destination='B',authorized=True))
commit(ev('e12','exit','b',7));check('exit_not_death',s['people']['b']['alive'] and not s['people']['b']['in_world']);check('death_view',event_count(s,'death')==1)
reject('new_entry_reuses_uid',lambda:transition(s,ev('bad','entry','b',7,residence='B')),s)
commit(ev('e13','reentry','b',8,residence='B'));check('reentry_keeps_uid',s['people']['b']['cohort']=='C0')
reject('reentry_dead',lambda:transition(s,ev('bad','reentry','c',8,residence='A')),s)
check('filiation_unchanged',s['filiation']=={'d':['a','b']});check('world_population_3',count_world(s)==3)
check('birth_window_half_open',event_count(s,'birth',lo=5*DAY_US,hi=6*DAY_US,cohort='C1')==1 and event_count(s,'birth',hi=5*DAY_US)==0)
# terminal tick valid with explicit unbounded view
s2=transition(init_state(),dict(id='max',kind='entry',uid='z',tick=2**63-1,residence='A'))
check('terminal_tick',event_count(s2,'entry')==1 and event_count(s2,'entry',hi=2**63-1)==0)
# Historical kernel invoked unchanged on exact committed transfers, abstract unit only.
def tr(id,q,u='fixture_unit'): return dict(id=id,signed_amount=q,unit=u)
def stock(prev,transfers):return run_kernel('stock_balance',{'previous':prev,'transfers':transfers},{'unit':'fixture_unit'})
check('historical_stock_balance',stock('5',[tr('p','3/2'),tr('c','-1/2')])==Fraction(6))
# Historical kernel raises custom exception derived from ValueError? capture only its explicit error type.
for name,transfers in [('duplicate',[tr('p','1'),tr('p','2')]),('unit',[tr('p','1','wrong')]),('overdraw',[tr('c','-6')])]:
 try:stock('5',transfers)
 except Exception as e:check('kernel_reject_'+name,True);negative.append({'id':'kernel_reject_'+name,'type':type(e).__name__,'message':str(e)})
 else:check('kernel_reject_'+name,False)
# Exact projection through pre-existing count_selected only on authoritative explicit events.
records=[dict(id=e['id'],kind=e['kind']) for e in s['events']];check('count_selected_births',run_kernel('count_selected',{'records':records},{'id_field':'id','where':{'kind':'birth'}})==1)
receipt={'status':'PASS_FIXTURE_ONLY' if all(c['passed'] for c in checks) else 'FAIL','passed':sum(c['passed'] for c in checks),'total':len(checks),'negative':negative,'checks':checks,'trace':trace,'limitations':['passenger and birth registration conventions are fixture only; production group authority/open rules not settled','external departure handoff of gestation deliberately rejected; no outside-world evolution','fixed birth cohort not dynamic age groups','stock kernel exact given committed signed transfers only; conversion of exposure to established burden and variant accounting remain OPEN']}
(D/'evidence/boundary_delta_receipt.json').write_text(json.dumps(receipt,indent=2,ensure_ascii=False)+'\n');print({k:receipt[k] for k in ['status','passed','total']});sys.exit(0 if receipt['status']=='PASS_FIXTURE_ONLY' else 1)
