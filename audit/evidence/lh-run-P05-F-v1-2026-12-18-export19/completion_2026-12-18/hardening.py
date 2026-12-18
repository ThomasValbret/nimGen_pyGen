"""Additive hardening of the local fixtures, never a production G1R binding."""
import hashlib,json
from copy import deepcopy
import market_fixture as market
import campaign as bank


def require(ok,message):
    if not ok: raise ValueError(message)


def intent(orders,priority):
    return hashlib.sha256(market.encode({'orders':sorted(orders,key=lambda o:o['id']),'priority':priority})).hexdigest()


def propose(s,orders,priority,valid_until):
    market.nat(valid_until); require(valid_until>=s['tick'],'expired horizon')
    return {'proposal':market.propose(s,orders,priority),'intent_hash':intent(orders,priority),
            'created_tick':s['tick'],'valid_until':valid_until}


def commit(s,event,tick,orders,proposal,priority):
    market.nat(tick)
    require(proposal['created_tick']<=tick<=proposal['valid_until'],'expired proposal')
    require(proposal==propose(s,orders,priority,proposal['valid_until']),'changed snapshot, terms or priority')
    return market.commit_batch(s,event,tick,orders,proposal['proposal'],priority)


def guarded_bank(s,event,version,tick,action,authorized,**p):
    if action=='accrue':
        l=s['loans'][p['instrument']]
        require(l['principal']+l['interest']>0,'closed instrument: no new accrual in this fixture')
    result=bank.transition(s,event,version,tick,action,authorized,**p)
    for l in result['loans'].values(): bank.amount(l['principal']+l['interest'])
    return result


def run():
    checks=[]; counterexamples={}
    def reject(s,f,label):
        before=market.encode(s)
        try: f()
        except (ValueError,KeyError): pass
        else: raise AssertionError(label)
        assert market.encode(s)==before; checks.append(label)
    s=market.open_book(4,1)
    o=dict(id='a',buyer='b',seller='s',currency='X',good='food',qty=1,price=1,authorized=True)
    changed=o|{'price':2}
    raw=market.propose(s,[o]); assert raw==market.propose(s,[changed])
    # The former fixture accepts a changed price; retain this witness, not a retroactive PASS.
    old=market.commit_batch(s,'changed',0,[changed],raw)
    assert old['orders']['a']['price']==2
    counterexamples['unbound_price']={'original_price':1,'committed_price':2,'same_legacy_proposal':True}
    p=propose(s,[o],None,3)
    reject(s,lambda:commit(s,'changed',0,[changed],p,None),'changed_price')
    reject(s,lambda:commit(s,'late',4,[o],p,None),'expired_horizon')
    reject(s,lambda:commit(s,'changed_right',0,[o|{'authorized':False}],p,None),'changed_permission')
    n=commit(s,'valid',3,[o],p,None); assert n['orders']['a']['price']==1; checks.append('valid_bound_order')
    reject(n,lambda:commit(n,'again',3,[o],p,None),'stale_snapshot')
    # Cross-check equivalent order permutations under the same explicit policy.
    s2=market.open_book(8,3); oo=[o,o|{'id':'b','buyer':'c'}]; pr=['a','b']
    pp=propose(s2,oo,pr,1)
    assert pp==propose(s2,oo[::-1],pr,1); checks.append('permutation_invariant')
    reject(s2,lambda:commit(s2,'priority',0,oo,pp,pr[::-1]),'changed_priority')
    # Closed debt cannot accrue in the narrower fixture, absent a new instrument.
    q=bank.opening(); q=bank.transition(q,'loan',q['version'],0,'originate',True,instrument='i',account='buyer|A|X',principal=2,due=2)
    q=bank.transition(q,'repay',q['version'],1,'repay',True,instrument='i',account='buyer|A|X',principal=2,interest=0)
    old=bank.transition(q,'post_close',q['version'],2,'accrue',True,instrument='i',interest=1)
    assert old['loans']['i']['interest']==1
    counterexamples['post_closure_accrual']={'before':0,'after':1,'qualification':'old fixture admits externally authorized accrual; narrower closed-instrument policy rejects'}
    reject(q,lambda:guarded_bank(q,'post_close',q['version'],2,'accrue',True,instrument='i',interest=1),'closed_instrument')
    # Confirm the guarded path does not reject normal accrual on live debt.
    r=guarded_bank(q,'new_loan',q['version'],2,'originate',True,instrument='j',account='buyer|A|X',principal=4,due=4)
    r=guarded_bank(r,'interest',r['version'],3,'accrue',True,instrument='j',interest=1)
    assert r['loans']['j']['interest']==1; checks.append('live_instrument')
    return {'qualification':'SYNTHETIC_CONDITIONAL_ONLY','checks':checks,'passed':len(checks),'counterexamples':counterexamples,'limits':['not a runtime G1R adapter','whole-book snapshot and synthetic labels','validity horizon and closed-instrument policy supplied by fixture, not law','no transport minimum duration inferred']}

if __name__=='__main__': print(json.dumps(run(),sort_keys=True,indent=2))
