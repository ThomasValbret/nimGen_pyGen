"""M16 bounded delayed market fixture, not canonical G2 bindings.
One issuer per currency. Full-order fills, reservation then dispatch then settlement/delivery.
Priorities, admissibility and transport events are external inputs, not economic laws.
"""
from copy import deepcopy
from itertools import product, combinations
import hashlib, json

MAX = 2**63 - 1

def need(ok, msg):
    if not ok: raise ValueError(msg)

def nat(x, positive=False):
    need(type(x) is int and int(positive) <= x <= MAX, 'bad quantum')
    return x

def encode(s):
    return json.dumps(s, sort_keys=True, separators=(',', ':')).encode()

def open_book(cash=8, stock=3):
    s={'version':0,'tick':0,'money':{'b|X':cash,'c|X':cash,'s|X':0,'b|Y':9},
       'stock':{'s|food':stock,'b|food':0,'c|food':0,'s|tool':1},
       'orders':{},'seen':[],'money_total':{'X':2*cash,'Y':9},'goods_total':{'food':stock,'tool':1}}
    verify(s); return s

def obligations(s):
    cash={k:0 for k in s['money']}; stock={k:0 for k in s['stock']}
    for o in s['orders'].values():
        if o['state'] in ('reserved','transit'): cash[o['buyer']+'|'+o['currency']]+=o['qty']*o['price']
        if o['state']=='reserved': stock[o['seller']+'|'+o['good']]+=o['qty']
    return cash, stock

def verify(s):
    nat(s['version']); nat(s['tick']); need(len(set(s['seen']))==len(s['seen'])==s['version'],'event version')
    for v in list(s['money'].values())+list(s['stock'].values()): nat(v)
    for o in s['orders'].values():
        nat(o['qty'],True); nat(o['price'],True); nat(o['qty']*o['price'],True)
        need(o['buyer']!=o['seller'] and o['state'] in ('reserved','transit','delivered','cancelled'),'order state')
        need(o['buyer']+'|'+o['currency'] in s['money'] and o['seller']+'|'+o['currency'] in s['money'],'accounts')
        need(o['buyer']+'|'+o['good'] in s['stock'] and o['seller']+'|'+o['good'] in s['stock'],'locations')
    cash,stock=obligations(s)
    need(all(cash[k]<=v for k,v in s['money'].items()) and all(stock[k]<=v for k,v in s['stock'].items()),'overbook')
    for cur,total in s['money_total'].items(): need(sum(v for k,v in s['money'].items() if k.split('|')[1]==cur)==total,'money residual')
    for g,total in s['goods_total'].items():
        q=sum(v for k,v in s['stock'].items() if k.split('|')[1]==g)
        q+=sum(o['qty'] for o in s['orders'].values() if o['good']==g and o['state']=='transit')
        need(q==total,'goods residual')

def validate_order(s,o):
    need(set(o)=={'id','buyer','seller','currency','good','qty','price','authorized'},'order fields')
    need(o['authorized'] is True and o['id'] not in s['orders'] and o['buyer']!=o['seller'],'authorization or identity')
    nat(o['qty'],True); nat(o['price'],True); nat(o['qty']*o['price'],True)
    need(o['buyer']+'|'+o['currency'] in s['money'] and o['seller']+'|'+o['currency'] in s['money'],'unknown account')
    need(o['buyer']+'|'+o['good'] in s['stock'] and o['seller']+'|'+o['good'] in s['stock'],'unknown location')

def feasible(s,orders):
    cash,stock=obligations(s)
    for o in orders:
        cash[o['buyer']+'|'+o['currency']]+=o['qty']*o['price']; stock[o['seller']+'|'+o['good']]+=o['qty']
    return all(cash[k]<=v for k,v in s['money'].items()) and all(stock[k]<=v for k,v in s['stock'].items())

def propose(s,orders,priority=None):
    """Exhaustive bounded oracle, not a production optimizer. Explicit objective: maximize filled units of one good."""
    verify(s); need(len(orders)<=12,'oracle budget')
    need(len({o['id'] for o in orders})==len(orders),'duplicate orders')
    need(len({o['good'] for o in orders})<=1,'incompatible quantity units')
    for o in orders: validate_order(s,o)
    candidates=[c for r in range(len(orders)+1) for c in combinations(orders,r) if feasible(s,c)]
    best=max(sum(o['qty'] for o in c) for c in candidates)
    winners=sorted(tuple(sorted(o['id'] for o in c)) for c in candidates if sum(o['qty'] for o in c)==best)
    if priority is not None:
        need(len(priority)==len(orders) and set(priority)=={o['id'] for o in orders},'priority must cover batch exactly')
        selected=max(winners,key=lambda w:tuple(i in w for i in priority))
    elif len(winners)==1: selected=winners[0]
    else: selected=None
    return {'version':s['version'],'snapshot':hashlib.sha256(encode(s)).hexdigest(),'max_units':best,
            'winners':winners,'selected':selected,'status':'nonunique' if selected is None else 'proposed'}

def commit_batch(s,event,tick,orders,proposal,priority=None):
    expected=propose(s,orders,priority)
    need(proposal==expected and proposal['status']=='proposed','stale or unresolved proposal')
    n=deepcopy(s)
    for o in orders:
        if o['id'] in proposal['selected']:
            n['orders'][o['id']]={k:v for k,v in o.items() if k!='authorized'}|{'state':'reserved'}
    return seal(s,n,event,tick)

def seal(s,n,event,tick):
    nat(tick); need(tick>=s['tick'] and type(event) is str and event and event not in s['seen'],'event/time')
    n['tick']=tick; n['version']+=1; n['seen'].append(event); verify(n); return n

def step(s,event,expected_version,tick,order,action,authorized):
    verify(s); nat(expected_version); need(expected_version==s['version'] and authorized is True,'stale/unauthorized')
    n=deepcopy(s); o=n['orders'][order]; a=o['seller']+'|'+o['good']; b=o['buyer']+'|'+o['good']; q=o['qty']
    if action=='dispatch':
        need(o['state']=='reserved','dispatch state'); n['stock'][a]-=q; o['state']='transit'
    elif action=='deliver':
        need(o['state']=='transit','delivery state'); n['stock'][b]+=q
        x=o['buyer']+'|'+o['currency']; y=o['seller']+'|'+o['currency']; p=q*o['price']; n['money'][x]-=p; n['money'][y]+=p; o['state']='delivered'
    elif action=='cancel':
        need(o['state']=='reserved','cancel state'); o['state']='cancelled'
    elif action=='return_after_failure':
        need(o['state']=='transit','return state'); n['stock'][a]+=q; o['state']='cancelled'
    else: raise ValueError('unknown action')
    return seal(s,n,event,tick)

def run():
    counts={k:0 for k in ('profiles','unique_optimum','nonunique_refused','explicit_priority','replay_order_invariant','completed_lifecycles','returned_lifecycles','negative_checks')}
    witness={}
    def order(i,b,q,p): return dict(id=i,buyer=b,seller='s',currency='X',good='food',qty=q,price=p,authorized=True)
    def reject(s,f):
        before=encode(s)
        try: f()
        except (ValueError,KeyError): pass
        else: raise AssertionError('expected rejection')
        assert before==encode(s); counts['negative_checks']+=1
    for cash,stock,p,q in product(range(7),range(5),range(1,4),range(1,4)):
        s=open_book(cash,stock); oo=[order('a','b',q,p),order('b','b',1,p),order('c','c',1,p)]
        before=encode(s); r=propose(s,oo); assert r==propose(s,list(reversed(oo))); assert encode(s)==before
        counts['profiles']+=1; counts['replay_order_invariant']+=1
        if r['status']=='nonunique':
            reject(s,lambda:commit_batch(s,'bad',0,oo,r)); counts['nonunique_refused']+=1
        else: counts['unique_optimum']+=1
        priority=['c','a','b']; r=propose(s,oo,priority); n=commit_batch(s,'reserve',0,oo,r,priority); verify(n); counts['explicit_priority']+=1
        assert sum(o['qty'] for o in n['orders'].values())==r['max_units']
        for k in sorted(n['orders']):
            n=step(n,'dispatch-'+k,n['version'],1,k,'dispatch',True)
        returned=deepcopy(n)
        for k in sorted(n['orders']):
            n=step(n,'deliver-'+k,n['version'],2,k,'deliver',True)
            returned=step(returned,'return-'+k,returned['version'],2,k,'return_after_failure',True)
        verify(n); verify(returned); assert returned['money']==s['money'] and returned['stock']==s['stock']
        counts['completed_lifecycles']+=1; counts['returned_lifecycles']+=1
    s=open_book(4,1); oo=[order('a','b',1,4),order('b','c',1,4)]; r=propose(s,oo)
    witness['same_price_shortage']={'max_units':r['max_units'],'winners':r['winners'],'price':4,'status':r['status']}
    p=['a','b']; r=propose(s,oo,p); n=commit_batch(s,'r',0,oo,r,p)
    reject(n,lambda:commit_batch(n,'stale',0,oo,r,p)); reject(n,lambda:step(n,'bad',n['version'],0,'a','deliver',True)); reject(n,lambda:step(n,'bad',n['version'],0,'a','dispatch',1))
    cancel=step(n,'cancel',n['version'],0,'a','cancel',True); assert cancel['money']==s['money'] and cancel['stock']==s['stock']
    t=step(n,'dispatch',n['version'],1,'a','dispatch',True); reject(t,lambda:step(t,'bad',t['version'],1,'a','cancel',True))
    final=step(t,'deliver',t['version'],2,'a','deliver',True); reject(final,lambda:step(final,'deliver',final['version'],2,'a','deliver',True))
    witness['delayed_payment']={'reserved_money':n['money'],'in_transit_stock':t['stock'],'settled_money':final['money'],'settled_stock':final['stock']}
    return {'qualification':'SYNTHETIC_CONDITIONAL_ONLY','counts':counts,'witnesses':witness,
            'limits':['one good per batch, full orders, small exhaustive oracle','explicit external priority or no commitment','one issuer per currency; no fees or credit funding','delivery/return externally authorized, no endogenous transport','global snapshot/version witness only; no G1R instance integration','not empirical and not a human playtest']}

if __name__=='__main__': print(json.dumps(run(),sort_keys=True,indent=2))
