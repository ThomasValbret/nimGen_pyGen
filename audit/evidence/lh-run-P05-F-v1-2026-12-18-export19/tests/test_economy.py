import sys,unittest,copy
from fractions import Fraction
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from economy import *
class Tests(unittest.TestCase):
    def test_production_grid(self):
        for stock in range(10):
            for work in range(9):
                for energy in range(7):
                    s={'ore':stock,'product':0,'waste':0}; old=dict(s)
                    q=production_limit(s,{'ore':3},5,work,energy,2,1)
                    new,w,e=produce(s,{'ore':3},{'product':2,'waste':1},q,5,work,energy,2,1)
                    self.assertEqual(sum(new.values()),stock); self.assertEqual(s,old)
                    self.assertEqual((new['product'],new['waste']),(2*q,q));self.assertGreaterEqual(w,0);self.assertGreaterEqual(e,0)
                    with self.assertRaises(ValueError):produce(s,{'ore':3},{'product':2,'waste':1},q+1,5,work,energy,2,1)
    def test_unbalanced_recipe(self):
        with self.assertRaises(ValueError):produce({'ore':12},{'ore':3},{'product':2},1,5,9,9,2,1)
    def test_payment_delivery(self):
        for q in range(1,5):
            for price in range(1,5):
                m={('buyer','X'):30,('seller','X'):0};s={('seller','food'):4}; old=(dict(m),dict(s))
                out,inv,events=purchase(m,s,'buyer','seller','X','food',q,price,True)
                self.assertEqual(sum(out.values()),sum(m.values()));self.assertEqual(sum(inv.values()),sum(s.values()))
                self.assertEqual((m,s),old); self.assertEqual(events[0],('payment',q*price,'X'))
                self.assertEqual(events[1],('delivery',q,'food'))
    def test_reject_atomic(self):
        m={('b','X'):5,('s','X'):0};s={('s','food'):2};old=(dict(m),dict(s))
        for q,p,allowed in [(1,6,True),(3,1,True),(1,1,False)]:
            with self.assertRaises(ValueError):purchase(m,s,'b','s','X','food',q,p,allowed)
            self.assertEqual((m,s),old)
    def test_market_discrimination(self):
        b=[('b1',10),('b2',9),('b3',3)];a=[('s1',4),('s2',8),('s3',12)]
        clear=clearing(b,a); full=posted(b,a,{i:[j for j,_ in a] for i,_ in b}); limited=posted(b,a,{'b1':['s2'],'b2':[]})
        self.assertEqual(clear,clearing(b[::-1],a[::-1]));self.assertEqual(len(clear),2)
        self.assertNotEqual(clear,full); self.assertEqual(len(limited),1)
        self.assertEqual(negotiate(10,4,Fraction(1,2)),7);self.assertIsNone(negotiate(3,4,Fraction(1,2)))
    def test_bank_lifecycle(self):
        for principal in range(1,51):
            m,loan=originate({},'bank','b','X',principal,10,True,True)
            self.assertEqual(financial_balance(m,loan,0,True),0);self.assertEqual(sum(loan.positions()),0)
            old=loan;loan=accrue(loan,3);self.assertEqual(financial_balance(m,loan,3,True),0)
            m,loan=repay(m,loan,principal,0,True);self.assertEqual(financial_balance(m,loan,3,True),0)
            with self.assertRaises(ValueError):repay(m,loan,0,3,True)
            with self.assertRaises(ValueError):default(loan,9,True)
            d=default(loan,10,True); self.assertEqual(d.positions(),loan.positions());self.assertTrue(d.defaulted)
            f=forgive(d,0,3,True); self.assertEqual(financial_balance(m,f,0,True),0);self.assertEqual(old.principal,principal)
    def test_nonbank(self):
        m={('l','X'):100,('b','X'):10};new,loan=originate(m,'l','b','X',60,10,False,True)
        self.assertEqual(sum(new.values()),110);self.assertEqual(new[('l','X')],40)
        after,loan=repay(new,loan,60,0,False);self.assertEqual(after,m);self.assertEqual(loan.positions(),(0,0))
    def test_liquidity_not_networth(self):
        self.assertEqual(liquidity_and_networth(2,100,50,5),(False,52))
        self.assertEqual(liquidity_and_networth(8,0,50,5),(True,-42))
    def test_observation_neutrality(self):
        m,loan=originate({},'bank','b','X',20,10,True,True); before=(dict(m),loan)
        for _ in range(100):loan.positions();financial_balance(m,loan,0,True)
        self.assertEqual((m,loan),before)
        self.assertEqual(repay(m,loan,10,0,True),repay(*before,10,0,True))
    def test_aggregate_counterexample(self):
        # Same total assets, money, goods; targeted buyer differs; do not promote R2.
        s={('s','food'):1}; a={('b','X'):10,('other','X'):0}; b={('b','X'):0,('other','X'):10}
        self.assertEqual(sum(a.values()),sum(b.values()));purchase(a,s,'b','s','X','food',1,5,True)
        with self.assertRaises(ValueError):purchase(b,s,'b','s','X','food',1,5,True)
    def test_regime_immutable(self):
        m,loan=originate({},'bank','b','X',20,10,True,True)
        with self.assertRaises(ValueError):repay(m,loan,10,0,False)
    def test_va(self):self.assertEqual(value_added(20,25),-5)
    def test_currency_isolation(self):
        with self.assertRaises(ValueError):settlement({('b','Y'):100},'b','s','X',1)
    def test_duplicate_order(self):
        with self.assertRaises(ValueError):clearing([('x',2)],[('x',1)])
    def test_permission_and_identity(self):
        with self.assertRaises(ValueError):originate({},'bank','b','X',10,10,True,False)
        with self.assertRaises(ValueError):Loan('b','b','X',10,0,1)
if __name__=='__main__':unittest.main()
