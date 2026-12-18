"""Deterministic raw witness outputs, not human or real-economy evidence."""
import json,sys
from fractions import Fraction
from dataclasses import asdict
from economy import *
rows=[]
for stock in range(10):
 for work in range(9):
  for energy in range(7):
   s={'ore':stock,'product':0,'waste':0}; q=production_limit(s,{'ore':3},5,work,energy,2,1);out,w,e=produce(s,{'ore':3},{'product':2,'waste':1},q,5,work,energy,2,1)
   rows.append([stock,work,energy,q,out['ore'],out['product'],out['waste'],w,e,sum(out.values())-stock])
b=[('b1',10),('b2',9),('b3',3)];a=[('s1',4),('s2',8),('s3',12)]; m,l=originate({},'bank','b','X',20,10,True,True); a1=accrue(l,3);m2,l2=repay(m,a1,20,0,True);d=default(l2,10,True);f=forgive(d,0,3,True)
stages=[('origin',m,l,0),('accrual',m,a1,3),('principal_repayment',m2,l2,3),('default',m2,d,3),('remission',m2,f,0)]
finance=[{'stage':name,'deposit_total':sum(cash.values()),'instrument':asdict(loan),'bank_equity_external':eq,'incremental_balance_residual':financial_balance(cash,loan,eq,True),'positions':loan.positions()} for name,cash,loan,eq in stages]
# A simulated actor's conditional choice given same initial ledger and admissibility; not a playtest.
initial={('buyer','X'):10,('seller','X'):0}; inventory={('seller','food'):2}; end,stock,events=purchase(initial,inventory,'buyer','seller','X','food',1,5,True)
q0={'cash':10,'seller_stock':2,'buyer_stock':0};q1={'cash':end['buyer','X'],'seller_stock':stock['seller','food'],'buyer_stock':stock['buyer','food']}
res={'qualification':'synthetic closed fixtures; no production profile, human or empirical validation','production_fields':['stock','work','energy','batches','ore_end','product_end','waste_end','work_end','energy_end','mass_residual'],'production_grid':rows,'markets':{'same_bids':b,'same_asks':a,'clearing':clearing(b,a),'posted_full':posted(b,a,{i:[j for j,_ in a] for i,_ in b}),'posted_limited':posted(b,a,{'b1':['s2'],'b2':[]}), 'negotiated_midpoint':negotiate(10,4,Fraction(1,2))},'finance':finance,'liquidity_contrast':[liquidity_and_networth(2,100,50,5),liquidity_and_networth(8,0,50,5)],'play_witness':{'inaction':q0,'authorized_purchase':q1,'events':events},'aggregate_counterexample':{'same_total':10,'targeted_buyer_cash':[10,0],'admissibility':[True,False],'R2_claim':'REJECT_MARGINAL_TOTAL_SUFFICIENCY'},'full_runtime':'OPEN'}
print(json.dumps(res,ensure_ascii=False,sort_keys=True,separators=(',',':')))
