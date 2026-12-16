"""Targeted differential check: reuse historical exact kernels rather than refit."""
import sys,json,hashlib,importlib.util
from pathlib import Path
O=Path(__file__).resolve().parents[1];r=Path(sys.argv[1]);sys.path.insert(0,str(O/'src'))
from p05d import duration_union,transfer,ration
p=r/'data/catalogue/kernels_reference.py';spec=importlib.util.spec_from_file_location('legacy',p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
rows=[]
def check(id,ok,value):rows.append({'id':id,'pass':bool(ok),'actual':str(value)})
for intervals in [[],[(0,60),(30,90)],[(0,60),(60,90)],[(-20,10),(100,150)],[(20,20),(90,110)]]:
 a=m.available_duration({'records':[{'id':str(i),'start':s,'end':e} for i,(s,e) in enumerate(intervals)],'window_start':0,'window_end':120},{'where':{},'id_field':'id','start_field':'start','end_field':'end'})
 b=120-duration_union(intervals,0,120);check('available_duration',a==b,{'intervals':intervals,'old':str(a),'fixture':b})
posts=[{'id':'p1','transaction':'t1','currency':'fixture','account':'a','amount':-60,'time':1},{'id':'p2','transaction':'t1','currency':'fixture','account':'b','amount':60,'time':1}]
a=transfer({'a':100,'b':100},'a','b',60,True)
for uid in ('a','b'):
 v=m.ledger_balance({'opening_balance':100,'postings':posts},{'currency':'fixture','account':uid});check('ledger_balance',v==a[uid],{'account':uid,'legacy':str(v),'fixture':a[uid]})
check('ledger_flow',m.ledger_flow({'context':{'accounts':['b'],'currency':'fixture','window_start':0,'window_end':10},'postings':posts},{'direction':'inflow'})==6,'60/10 = 6 fixture minor units/minute')
for pol in ('priority','proportional'):
 x=ration(30,[2,3],[8,6],[9,9],pol)
 for i,q in enumerate(x['quantity']):
  y=m.stock_balance({'previous':9,'transfers':[{'id':'consumption','unit':'fixture-unit','signed_amount':-q}]},{'unit':'fixture-unit'});check('stock_balance',y==x['stock_remaining'][i],{'policy':pol,'legacy':str(y),'fixture':x['stock_remaining'][i]})
try:m.stock_balance({'previous':1,'transfers':[{'id':'bad','unit':'fixture-unit','signed_amount':-2}]},{'unit':'fixture-unit'});check('overdraw',False,'accepted')
except m.KernelError as e:check('overdraw',True,str(e))
try:m.ledger_balance({'opening_balance':100,'postings':posts[:1]},{'currency':'fixture','account':'a'});check('unbalanced',False,'accepted')
except m.KernelError as e:check('unbalanced',True,str(e))
protected=r/'audit/P02/protected_individual_baseline.jsonl';n=sum(1 for x in protected.open() if x.strip());check('protected_baseline',n==158,n)
receipt={'status':'PASS_FIXTURE_ONLY' if all(x['pass'] for x in rows) else 'FAIL','kernel_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'checks':rows,'passed':sum(x['pass'] for x in rows),'total':len(rows)};(O/'raw/historical_crosscheck.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt,indent=2));sys.exit(0 if all(x['pass'] for x in rows) else 1)
