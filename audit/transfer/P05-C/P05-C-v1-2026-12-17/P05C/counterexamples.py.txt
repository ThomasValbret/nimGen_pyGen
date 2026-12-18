"""Deterministic analytical witnesses, not empirical observations."""
import json, pathlib
import numpy as np
out=[]
def record(name,expected,actual,passed):out.append(dict(name=name,expected=expected,actual=actual,passed=bool(passed)))
# Without labels, symmetric binary reports have P(message=1)=.5 for any reliability.
p=[.5*q+.5*(1-q) for q in [.1,.5,.9]]
record('unidentified reliability without feedback',[.5]*3,p,p==[.5]*3)
# Two identical columns cannot identify separate effects even with zero fit error.
x=np.array([[1.,1.],[2.,2.],[3.,3.]]); y=x@np.array([.5,.5]); a=x@np.array([1.,0.]); b=x@np.array([0.,1.]);
record('alias parents rank deficient',1,int(np.linalg.matrix_rank(x)),np.linalg.matrix_rank(x)==1 and np.array_equal(a,b) and np.array_equal(a,y))
# Same counts, different contextual loss; loss is an explicit synthetic cost, not trust law.
a=[1]*9+[0]; b=[1]*9+[0];loss_a=sum((1-v)*w for v,w in zip(a,[1]*10));loss_b=sum((1-v)*w for v,w in zip(b,[1]*9+[10]));
record('promise count not sufficient',[1,10],[loss_a,loss_b],sum(a)==sum(b)==9 and loss_a!=loss_b)
# Model of a pair's admissibility can differ without changing a social score.
from functions import directed_key
k=[directed_key('A','B','care'),directed_key('B','A','care'),directed_key('A','B','finance')];record('dyad and domain distinct',3,len(set(k)),len(set(k))==3)
# Explicit intervention: change appraisal while holding rate, prior, time fixed.
from functions import relax
z=[relax(.4,t,.5,1) for t in [.2,.8]];record('appraisal port has independent effect','first < .4 < second',z,z[0]<.4<z[1])
z=[relax(.4,.8,r,1) for r in [.1,1]];record('rate port has independent effect','first < second',z,z[0]<z[1])
# Counterexample to a universal scalar identification of attachment and trust: admissible Cartesian states.
pts=[(.9,.1),(.1,.9)];record('separate contract states allow opposing order','opposing ranking',pts,(pts[0][0]-pts[1][0])*(pts[0][1]-pts[1][1])<0)
# Passive reads and ledger identity carried across serialized checkpoint with pending occurrence.
s={'directed_keys':k,'pending':[{'id':'event-1','tick':'100','origin':'message-1'}]}; r=json.loads(json.dumps(s));record('checkpoint anchors and pending event preserved',3,len(r['directed_keys']),len(r['directed_keys'])==3 and r['pending']==s['pending'])
pathlib.Path(__file__).with_name('results').joinpath('counterexamples.json').write_text(json.dumps(out,indent=2)+'\n')
print(sum(x['passed'] for x in out),len(out))
assert all(x['passed'] for x in out)
