"""P05-F conditional reference fixtures. No worldfit authority or implicit law.
All amounts/quantities integer in declared fixture quanta; explicit currency and
single conserved substance per recipe; no stochastic or implicit time effects.
"""
from dataclasses import dataclass, replace
from fractions import Fraction

def nat(x):
    if type(x) is not int or x < 0: raise ValueError('nonnegative integer required')
    return x

def positive(x):
    if nat(x)==0: raise ValueError('positive amount required')
    return x

def signed(x):
    if type(x) is not int: raise ValueError('integer quantum required')
    return x

def production_limit(stocks, recipe, capacity, work, energy, work_per, energy_per):
    """Fixed recipe feasible batches, not a general production function."""
    if not recipe: raise ValueError('empty recipe')
    return min(nat(capacity), nat(work)//positive(work_per), nat(energy)//positive(energy_per),
               *(nat(stocks.get(k,0))//positive(v) for k,v in recipe.items()))

def produce(stocks, inputs, outputs, batches, capacity, work, energy, work_per, energy_per):
    """Immutable proposal for a single conserved substance; outputs include waste."""
    for v in outputs.values(): nat(v)
    if sum(inputs.values()) != sum(outputs.values()): raise ValueError('unbalanced recipe')
    if nat(batches)>production_limit(stocks,inputs,capacity,work,energy,work_per,energy_per):
        raise ValueError('infeasible batch')
    out=dict(stocks)
    for k,v in inputs.items(): out[k]=out.get(k,0)-v*batches
    for k,v in outputs.items(): out[k]=out.get(k,0)+v*batches
    return out, work-work_per*batches, energy-energy_per*batches

def value_added(output, intermediate):
    return signed(output)-nat(intermediate)

def settlement(balances, buyer, seller, currency, amount):
    """Cash/deposit payment in same issuer and currency; interbank settlement open."""
    a,b=(buyer,currency),(seller,currency)
    if buyer==seller or nat(balances.get(a,0))<positive(amount): raise ValueError('invalid payment')
    result=dict(balances); result[a]-=amount; result[b]=nat(result.get(b,0))+amount
    return result

def purchase(balances, stock, buyer, seller, currency, good, qty, price, allowed):
    """Immediate local delivery fixture. Payment and delivery separately traceable, atomic.
    Caller supplies external admissibility; no right adjudication in F."""
    if not allowed or buyer==seller: raise ValueError('not authorized')
    a,b=(seller,good),(buyer,good)
    if nat(stock.get(a,0))<positive(qty): raise ValueError('shortage')
    money=settlement(balances,buyer,seller,currency,qty*positive(price))
    inventory=dict(stock); inventory[a]-=qty; inventory[b]=nat(inventory.get(b,0))+qty
    return money, inventory, (('payment',qty*price,currency),('delivery',qty,good))

def clearing(bids, asks):
    """One-unit orders; uniform marginal midpoint rounded down; explicit fixture priority.
    No order considered more than once. IDs stand for fixture labels, not G2 UIDs."""
    if len({i for i,p in bids+asks})!=len(bids+asks): raise ValueError('duplicate order')
    b=sorted(((i,positive(p)) for i,p in bids),key=lambda x:(-x[1],x[0]))
    a=sorted(((i,positive(p)) for i,p in asks),key=lambda x:(x[1],x[0]))
    pairs=[(x,y) for x,y in zip(b,a) if x[1]>=y[1]]
    if not pairs:return []
    price=(pairs[-1][0][1]+pairs[-1][1][1])//2
    return [(x[0],y[0],price) for x,y in pairs]

def posted(bids, asks, visibility):
    """Explicit posted prices; visibility is an exogenous authorized observation set.
    Fixture priority sorted by bid label, not a universal priority rule."""
    if len({i for i,p in bids+asks})!=len(bids+asks): raise ValueError('duplicate order')
    available={i:positive(p) for i,p in asks}; result=[]
    for buyer,bid in sorted(bids):
        feasible=[(p,i) for i,p in available.items() if i in visibility.get(buyer,()) and p<=positive(bid)]
        if feasible:
            p,i=min(feasible); result.append((buyer,i,p)); del available[i]
    return result

def negotiate(bid, ask, share):
    if not isinstance(share,Fraction) or not 0<=share<=1: raise ValueError('share')
    if positive(bid)<positive(ask):return None
    return ask+int(share*(bid-ask))

@dataclass(frozen=True)
class Loan:
    lender:str; borrower:str; currency:str; principal:int; interest:int; due:int
    defaulted:bool=False; bank:bool=False
    def __post_init__(self):
        if self.lender==self.borrower: raise ValueError('self loan')
        nat(self.principal); nat(self.interest); nat(self.due)
        if type(self.bank) is not bool: raise ValueError('bank regime')
    def positions(self):
        return self.principal+self.interest, -(self.principal+self.interest)

def originate(deposits,lender,borrower,currency,principal,due,bank,approved):
    if not approved:raise ValueError('unapproved')
    loan=Loan(lender,borrower,currency,positive(principal),0,nat(due),bank=bank)
    if bank:
        out=dict(deposits); key=(borrower,currency); out[key]=nat(out.get(key,0))+principal
    else: out=settlement(deposits,lender,borrower,currency,principal)
    return out,loan

def accrue(loan,interest):
    return replace(loan,interest=loan.interest+nat(interest))

def repay(deposits,loan,principal,interest,bank):
    if bank is not loan.bank: raise ValueError('regime mismatch')
    p,i=nat(principal),nat(interest); positive(p+i)
    if p>loan.principal or i>loan.interest:raise ValueError('overpayment')
    if bank:
        out=dict(deposits); k=(loan.borrower,loan.currency)
        if nat(out.get(k,0))<p+i:raise ValueError('insufficient funds')
        out[k]-=p+i # interest increases bank equity; deposit liability decreases
    else:out=settlement(deposits,loan.borrower,loan.lender,loan.currency,p+i)
    return out,replace(loan,principal=loan.principal-p,interest=loan.interest-i)

def default(loan,tick,authorized):
    if not authorized or nat(tick)<loan.due or loan.principal+loan.interest==0:raise ValueError('not defaultable')
    return replace(loan,defaulted=True)

def forgive(loan,p,i,authorized):
    if not authorized or nat(p)>loan.principal or nat(i)>loan.interest:raise ValueError('not authorized')
    return replace(loan,principal=loan.principal-p,interest=loan.interest-i)

def financial_balance(deposits,loan,bank_equity,bank):
    """Incremental closed fixture: bank loan assets - deposits - equity; or cash total.
    The deposit map contains only liabilities of the one fixture bank if bank=True."""
    if bank is not loan.bank: raise ValueError('regime mismatch')
    if bank:return loan.principal+loan.interest-sum(deposits.values())-signed(bank_equity)
    return sum(deposits.values())

def liquidity_and_networth(cash,other_assets,liabilities,due_now):
    return nat(cash)>=nat(due_now), nat(cash)+nat(other_assets)-nat(liabilities)
