"""P05-F supplemental bounded fixtures, not a G1R runtime binding.
Python integer quanta; explicit issuer/currency, one bullet due date per loan.
All names are fixture labels; no new G2 schema UID, port or economic coefficient.
"""
from copy import deepcopy
from itertools import product
import hashlib
import json
from pathlib import Path

MAX = 2**63 - 1


def require(ok, why):
    if not ok:
        raise ValueError(why)


def amount(x, nonzero=False):
    require(type(x) is int and int(nonzero) <= x <= MAX, 'invalid quantum')
    return x


def digest(x):
    return hashlib.sha256(json.dumps(x, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def key(*parts):
    require(all(type(x) is str and x and '|' not in x for x in parts), 'invalid fixture label')
    return '|'.join(parts)


def validate(s):
    amount(s['version']); amount(s['tick'])
    require(len(s['events']) == len(set(s['events'])) == s['version'], 'duplicate event/version')
    for a, v in s['deposits'].items():
        actor, bank, cur = a.split('|'); amount(v)
        require(key(bank, cur) in s['reserves'], 'unknown issuer/currency')
    for instrument, l in s['loans'].items():
        require(l['lender'] in s['reserves'], 'unknown lender')
        amount(l['principal']); amount(l['interest']); amount(l['due'])
        require(type(l['defaulted']) is bool, 'invalid default status')
        require(key(l['borrower'], *l['lender'].split('|')) not in (), 'fixture labels')
    require(set(s['equity']) == set(s['reserves']), 'bank balance keys')
    for b, r in s['reserves'].items():
        amount(r)
        d = sum(v for a, v in s['deposits'].items() if a.split('|', 1)[1] == b)
        l = sum(x['principal'] + x['interest'] for x in s['loans'].values() if x['lender'] == b)
        e = s['equity'][b]
        require(type(e) is int and -MAX <= e <= MAX, 'equity overflow')
        require(r + l - d - e == 0, 'bank balance residual')
    for cur, total in s['reserve_totals'].items():
        require(sum(v for b, v in s['reserves'].items() if b.split('|')[1] == cur) == total, 'reserve creation')
    require(set(s['reserve_totals']) == {b.split('|')[1] for b in s['reserves']}, 'reserve coverage')


def opening(reserve=20, cash=10):
    amount(reserve); amount(cash)
    s = {'version': 0, 'tick': 0, 'events': [], 'loans': {},
         'reserves': {'A|X': reserve, 'B|X': reserve, 'A|Y': 30},
         'deposits': {'buyer|A|X': cash, 'seller|B|X': 0, 'buyer|A|Y': 9},
         'equity': {'A|X': reserve-cash, 'B|X': reserve, 'A|Y': 21},
         'reserve_totals': {'X': 2*reserve, 'Y': 30}}
    validate(s); return s


def transition(s, event, expected_version, tick, action, authorized, **p):
    """Single whole-book proposal, checked then returned; no mutation on refusal."""
    validate(s); amount(expected_version); amount(tick)
    require(authorized is True, 'external authorization required')
    require(expected_version == s['version'] and tick >= s['tick'], 'stale version/time')
    require(type(event) is str and event and event not in s['events'], 'duplicate event')
    n = deepcopy(s)
    def debit(a, q):
        require(a in n['deposits'] and n['deposits'][a] >= q, 'deposit shortfall')
        n['deposits'][a] -= q
    def credit(a, q):
        require(a in n['deposits'], 'unknown account'); n['deposits'][a] += q
    def reserves(a, b, q):
        require(a.split('|')[1] == b.split('|')[1], 'currency mismatch')
        if a != b:
            require(n['reserves'][a] >= q, 'reserve shortfall')
            n['reserves'][a] -= q; n['reserves'][b] += q
    if action == 'pay':
        a, b, q = p['source'], p['target'], amount(p['quantity'], True)
        require(a != b and a.split('|')[-1] == b.split('|')[-1], 'self or currency mismatch')
        debit(a, q); credit(b, q); reserves(a.split('|', 1)[1], b.split('|', 1)[1], q)
    elif action == 'originate':
        i, a, q, due = p['instrument'], p['account'], amount(p['principal'], True), amount(p['due'])
        require(i not in n['loans'] and due > tick, 'instrument/due conflict')
        actor, bank, cur = a.split('|'); credit(a, q)
        n['loans'][i] = {'borrower': actor, 'lender': key(bank, cur), 'principal': q,
                         'interest': 0, 'due': due, 'defaulted': False}
    else:
        l = n['loans'][p['instrument']]; bank = l['lender']
        if action == 'accrue':
            q = amount(p['interest'], True); l['interest'] += q; n['equity'][bank] += q
        elif action in ('repay', 'remission'):
            a, b = amount(p['principal']), amount(p['interest']); q = amount(a+b, True)
            require(a <= l['principal'] and b <= l['interest'], 'overpayment/remission')
            if action == 'repay':
                account = p['account']; actor, issuer, cur = account.split('|')
                require(actor == l['borrower'] and cur == bank.split('|')[1], 'wrong obligor/currency')
                debit(account, q); reserves(key(issuer, cur), bank, q)
            else:
                n['equity'][bank] -= q
            l['principal'] -= a; l['interest'] -= b
        elif action == 'default':
            require(tick >= l['due'] and l['principal']+l['interest'] > 0 and not l['defaulted'], 'default inadmissible')
            l['defaulted'] = True
        elif action == 'assign':
            buyer, q = p['new_lender'], amount(p['price'])
            require(buyer in n['reserves'] and buyer != bank, 'invalid assignee')
            face = l['principal'] + l['interest']; require(face > 0, 'closed instrument')
            reserves(buyer, bank, q)
            n['equity'][bank] += q-face; n['equity'][buyer] += face-q
            l['lender'] = buyer
        else:
            raise ValueError('unknown action')
    n['tick'] = tick; n['version'] += 1; n['events'].append(event); validate(n)
    return n


def observe(s, tick):
    """Arrears is a derived view of unpaid bullet maturity, not an extra debt."""
    amount(tick); require(tick >= s['tick'], 'historical read needs snapshot')
    validate(s)
    return {i: {'creditor': l['lender'], 'debtor': l['borrower'],
                'nominal': l['principal']+l['interest'],
                'arrears': l['principal']+l['interest'] if tick >= l['due'] else 0,
                'defaulted': l['defaulted']} for i, l in sorted(s['loans'].items())}


def run():
    counts = {}; witnesses = {}
    def record(name): counts[name] = counts.get(name, 0) + 1
    def commit(s, event, action, tick=0, **p):
        before = digest(s); n = transition(s,event,s['version'],tick,action,True,**p)
        assert digest(s) == before; validate(n); return n
    def refuse(s, event, action, tick=0, version=None, auth=True, **p):
        before = digest(s)
        try: transition(s,event,s['version'] if version is None else version,tick,action,auth,**p)
        except (ValueError, KeyError): pass
        else: raise AssertionError('expected rejection: '+event)
        assert digest(s) == before
    for reserve, cash, q in product((0,1,5,20),(0,1,5,20),(1,3,7,21)):
        s=opening(reserve,cash); args={'source':'buyer|A|X','target':'seller|B|X','quantity':q}
        if q <= min(reserve,cash):
            n=commit(s,'p','pay',**args)
            assert n['reserves']['A|X']==reserve-q and n['reserves']['B|X']==reserve+q
            assert sum(n['deposits'].values())==sum(s['deposits'].values())
            assert n['deposits']['buyer|A|Y']==9 and n['reserves']['A|Y']==30
            record('settlement_accepted')
        else: refuse(s,'p','pay',**args); record('settlement_refused')
    s=opening(); s=commit(s,'l1','originate',instrument='loan1',account='buyer|A|X',principal=12,due=5)
    s=commit(s,'l2','originate',instrument='loan2',account='seller|B|X',principal=7,due=9)
    s=commit(s,'i','accrue',1,instrument='loan1',interest=3)
    before=digest(s); assert observe(s,4)['loan1']['arrears']==0 and observe(s,5)['loan1']['arrears']==15
    assert observe(s,5)['loan1']['defaulted'] is False and digest(s)==before
    witnesses['before_assignment']=observe(s,5)
    s=commit(s,'a','assign',2,instrument='loan1',new_lender='B|X',price=11)
    assert observe(s,5)['loan1']['creditor']=='B|X' and observe(s,5)['loan1']['nominal']==15
    assert s['equity']['A|X']==9 and s['equity']['B|X']==24
    witnesses['after_assignment']={'loans':observe(s,5),'reserves':s['reserves'],'equity':s['equity']}
    s=commit(s,'r','repay',5,instrument='loan1',account='buyer|A|X',principal=4,interest=3)
    assert observe(s,5)['loan1']['arrears']==8 and s['loans']['loan2']['principal']==7
    refuse(s,'early','default',5,instrument='loan2'); record('early_default_rejected')
    s=commit(s,'d','default',5,instrument='loan1'); assert observe(s,5)['loan1']['nominal']==8
    s=commit(s,'f','remission',6,instrument='loan1',principal=8,interest=0)
    assert observe(s,6)['loan1']['nominal']==0 and observe(s,6)['loan1']['defaulted'] is True
    witnesses['after_remission']={'loans':observe(s,6),'reserves':s['reserves'],'equity':s['equity'],'deposits':s['deposits']}
    record('two_instrument_lifecycle')
    q=opening(); args={'source':'buyer|A|X','target':'seller|B|X','quantity':6}
    n=commit(q,'once','pay',**args)
    refuse(n,'twice','pay',version=0,**args); record('stale_refused')
    refuse(n,'once','pay',**args); record('duplicate_refused')
    refuse(q,'truthy','pay',auth=1,**args); record('truthy_authorization_refused')
    refuse(q,'fx','pay',source='buyer|A|Y',target='seller|B|X',quantity=1); record('implicit_fx_refused')
    refuse(q,'overflow','originate',instrument='overflow',account='buyer|A|X',principal=MAX,due=5); record('overflow_refused')
    # Two explicitly declared recipes, same substance and waste accounting, fixture-only.
    # Recipe R: 2 ore + 1 labor + 1 energy -> 2 product.
    # Recipe S: 3 scrap + 2 labor + 1 energy -> 2 product + 1 waste.
    # Compare fixed R, fixed S, and exhaustive allocation with common budgets.
    for ore,scrap,work,energy in product(range(7),range(7),range(5),range(4)):
        feasible=[(r,t) for r in range(4) for t in range(4) if 2*r<=ore and 3*t<=scrap and r+2*t<=work and r+t<=energy]
        best=max(2*(r+t) for r,t in feasible); winners=[(r,t) for r,t in feasible if 2*(r+t)==best]
        fixed_r=2*min(ore//2,work,energy); fixed_s=2*min(scrap//3,work//2,energy)
        assert best>=max(fixed_r,fixed_s)
        for r,t in winners:
            assert ore-2*r+scrap-3*t+2*(r+t)+t==ore+scrap
        record('recipe_profiles')
        if best>max(fixed_r,fixed_s): record('mixed_strictly_better')
        if len(winners)>1: record('multiple_maximizers_no_implicit_tie_break')
        if (ore,scrap,work,energy)==(2,3,3,2): witnesses['mixed_recipe']={'budgets':[ore,scrap,work,energy],'fixed':[fixed_r,fixed_s],'max_output':best,'winners':winners}
    return {'qualification':'SYNTHETIC_CONDITIONAL_ONLY','counts':counts,'witnesses':witnesses,
            'limitations':['no real economic coefficients','one bullet maturity; no civil calendar or interest law','closed reserves per currency; no central bank operations, FX, reserve requirements, fees or clearing policy','assignment at nominal carrying amount and explicit price, no valuation law','whole-book version witness, not G1R scheduler or instance authority','two recipes in a bounded integer fixture; no real material/energy coefficients or capacity calibration']}


if __name__ == '__main__':
    result=run(); print(json.dumps(result,ensure_ascii=False,indent=2,sort_keys=True))
