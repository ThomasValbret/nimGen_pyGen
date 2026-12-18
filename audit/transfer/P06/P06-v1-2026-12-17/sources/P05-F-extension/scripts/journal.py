"""Independent double-entry witness for closed single-issuer instrument fixtures.
Journal is an evidence projection, not a second authoritative stock.
No legal adjudication, interbank reserve settlement, insolvency or FX model.
"""
from economy import nat, positive, Loan
from collections import defaultdict

def entries(stage, lender, borrower, currency, principal, interest=0, bank=True):
    p,i=nat(principal),nat(interest); positive(p+i); out=[]
    if lender==borrower:raise ValueError('self contract')
    def post(actor,debit,credit,q):
        if q:out.extend([(actor,currency,debit,q),(actor,currency,credit,-q)])
    cash='deposit_asset' if bank else 'cash_asset'
    if stage=='origin':
        if i:raise ValueError('origin principal only')
        post(lender,'loan_receivable','deposit_liability' if bank else 'cash_asset',p)
        post(borrower,cash,'loan_payable',p)
    elif stage=='accrual':
        if p:raise ValueError('accrual interest only')
        post(lender,'interest_receivable','interest_income',i);post(borrower,'interest_expense','interest_payable',i)
    elif stage=='repay':
        for q,a,b in [(p,'loan_receivable','loan_payable'),(i,'interest_receivable','interest_payable')]:
            post(lender,'deposit_liability' if bank else 'cash_asset',a,q);post(borrower,b,cash,q)
    elif stage=='remission':
        for q,a,b in [(p,'loan_receivable','loan_payable'),(i,'interest_receivable','interest_payable')]:
            post(lender,'loss_expense',a,q);post(borrower,b,'remission_income',q)
    else:raise ValueError('unknown journal event')
    return out

def account_totals(entries):
    a=defaultdict(int);balance=defaultdict(int)
    for actor,cur,acct,amount in entries:
        a[(actor,cur,acct)]+=amount;balance[(actor,cur)]+=amount
    if any(balance.values()):raise ValueError('unbalanced actor/currency journal')
    return dict(a)

def bank_projection(journal,lender,borrower,currency):
    a=account_totals(journal);get=lambda actor,acct:a.get((actor,currency,acct),0)
    L=get(lender,'loan_receivable'); I=get(lender,'interest_receivable'); D=-get(lender,'deposit_liability')
    assert get(borrower,'loan_payable')==-L and get(borrower,'interest_payable')==-I
    assert get(borrower,'deposit_asset')==D
    equity=-get(lender,'interest_income')-get(lender,'loss_expense')
    return {'principal':L,'interest':I,'deposit':D,'equity':equity,'residual':L+I-D-equity}

def economic_admissibility(permissions,action):
    """Consume only externally adjudicated rights (G); missing right fails closed."""
    if action not in ('use','transfer','collateral','receive_income'):raise ValueError('unknown economic action')
    return permissions.get(action) is True
