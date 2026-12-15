"""Independent exact candidate for the historical needs recipe; not a patch to baseline."""
from fractions import Fraction as F
import copy,json,hashlib,sys
from pathlib import Path
B=('faim','soif','sommeil','social')
P={b:tuple(map(F,v)) for b,v in zip(B,[('0.080','0.80','0.30','0.95'),('0.120','1.00','0.30','0.95'),('0.030','0.25','0.25','0.95'),('0.015','0.40','0.25','0.90')])}
def state(stocks,prio):
 return dict(t=F(0),x={b:F(stocks[b]) for b in B},prio=list(prio),active=None,trace=[],received={b:F(0) for b in B},drained={b:F(0) for b in B},unmet={b:F(0) for b in B})
def advance(s,end):
 end=F(end)
 if end<s['t']:raise ValueError('backwards')
 for iteration in range(100000):
  t=s['t'];a=s['active'];x=s['x']
  if a is not None and x[a]>=P[a][3]:
   s['trace'].append([t,'end',a]);s['active']=None;continue
  if a is None:
   due=[b for b in s['prio'] if x[b]<=P[b][2]]
   if due:
    s['active']=due[0];s['trace'].append([t,'start',due[0]]);continue
  if t==end:return s
  a=s['active']
  limit=(P[a][3]-x[a])/(P[a][1]-P[a][0]) if a else min((x[b]-P[b][2])/P[b][0] for b in B)
  h=min(end-t,limit)
  if h<=0:raise RuntimeError('nonprogress')
  for b in B:
   demand=P[b][0]*h;fill=P[b][1]*h if b==a else F(0)
   used=min(x[b]+fill,demand);x[b]+=fill-used;s['received'][b]+=fill;s['drained'][b]+=used;s['unmet'][b]+=demand-used
  s['t']+=h
 raise RuntimeError('event budget exhausted')
def encode(s):
 def enc(x):
  if isinstance(x,F):return {'q':[x.numerator,x.denominator]}
  if isinstance(x,dict):return {k:enc(v) for k,v in x.items()}
  if isinstance(x,list):return [enc(v) for v in x]
  return x
 return json.dumps(enc(s),sort_keys=True,separators=(',',':'))
def decode(blob):
 def hook(x):return F(*x['q']) if set(x)=={'q'} else x
 return json.loads(blob,object_hook=hook)
def partition(s,end,dt):
 while s['t']<end:advance(s,min(end,s['t']+dt))
 return s
def campaign(historical):
 sys.path.insert(0,str(historical));import besoins,adressage
 checks=[];counts={b:0 for b in B};n=0;events=0
 for seed in range(21):
  for i in range(7):
   if seed==0:h=besoins.hab(i)
   else:
    g=adressage.enfant(seed,['test',i]);h={'stocks':{b:F(35,100)+F(60,100)*F(adressage.enfant(g,[b,'stock0']),2**32) for b in B},'prio':sorted(B,key=lambda b:adressage.enfant(g,['prio',b]))}
   init=state(h['stocks'],h['prio']);base=advance(copy.deepcopy(init),72);canonical=encode(base);n+=1;events+=len(base['trace'])
   for dt in (F(6),F(1,6),F(37,60)):
    checks.append(encode(partition(copy.deepcopy(init),F(72),dt))==canonical)
   mid=advance(copy.deepcopy(init),F(36));checks.append(encode(advance(decode(encode(mid)),72))==canonical)
   for b in B:checks.append(base['x'][b]==init['x'][b]+base['received'][b]-base['drained'][b] and base['drained'][b]+base['unmet'][b]==P[b][0]*72 and 0<=base['x'][b]<=1)
   if seed==0:
    for t,k,b in base['trace']:
     if k=='start':counts[b]+=1
 s=state({b:F(9,10) for b in B},['soif','faim','sommeil','social']);s['x']['faim']=s['x']['soif']=F(1,10);advance(s,F(1,1000000));checks.extend([s['active']=='soif',s['x']['faim']<=F(1,10)])
 try:advance(s,-1);checks.append(False)
 except ValueError:checks.append(True)
 bad=state({b:F(1,10) for b in B},[]);before=encode(bad)
 try:advance(bad,1);checks.append(False)
 except RuntimeError as e:checks.append(str(e)=='nonprogress' and encode(bad)==before)
 return dict(agents=n,events=events,checks=len(checks),passed=sum(checks),historical_7_counts=counts,scope='Exact rational analytical candidate; same law across partition sizes. Distinct from legacy naive tick.')
if __name__=='__main__':print(json.dumps(campaign(Path(sys.argv[1])),indent=2))
