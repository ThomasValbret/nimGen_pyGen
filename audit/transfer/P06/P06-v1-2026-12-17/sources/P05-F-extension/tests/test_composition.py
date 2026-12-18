import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from economy import *
from journal import *
class CompositionTests(unittest.TestCase):
    def test_journal_bank(self):
        for p in (1,5,20,100):
            for i in (0,1,7):
                j=entries('origin','bank','b','X',p,bank=True); m,l=originate({},'bank','b','X',p,10,True,True)
                if i:j+=entries('accrual','bank','b','X',0,i);l=accrue(l,i)
                # pay principal then forgive unpaid accrued interest; no hidden outside money
                j+=entries('repay','bank','b','X',p,bank=True);m,l=repay(m,l,p,0,True)
                if i:j+=entries('remission','bank','b','X',0,i);l=forgive(l,0,i,True)
                x=bank_projection(j,'bank','b','X'); self.assertEqual(x,{'principal':l.principal,'interest':l.interest,'deposit':sum(m.values()),'equity':0,'residual':0})
    def test_journal_nonbank(self):
        a=entries('origin','l','b','X',10,bank=False)+entries('repay','l','b','X',10,bank=False)
        self.assertTrue(all(v==0 for v in account_totals(a).values()))
    def test_mutated_journal(self):
        a=entries('origin','bank','b','X',10)
        with self.assertRaises(ValueError):account_totals(a[:-1])
    def test_rights_distinct(self):
        private={'use':True,'transfer':True,'collateral':True,'receive_income':True}; usufruct={'use':True,'transfer':False,'collateral':False,'receive_income':True}; common={'use':True,'receive_income':False}
        self.assertEqual([economic_admissibility(x,'use') for x in (private,usufruct,common)],[True,True,True]);self.assertEqual([economic_admissibility(x,'collateral') for x in (private,usufruct,common)],[True,False,False]);self.assertFalse(economic_admissibility({},'transfer'))
    def test_network_lag(self):
        # Two locations; no instant access to an upstream product before authorized delivery.
        s={'ore':6,'intermediate':0,'waste':0}; upstream,_,_=produce(s,{'ore':3},{'intermediate':2,'waste':1},2,2,4,2,2,1)
        q0=production_limit({'intermediate':0},{'intermediate':2},9,9,9,1,1); q1=production_limit({'intermediate':upstream['intermediate']},{'intermediate':2},9,9,9,1,1)
        self.assertEqual((q0,q1),(0,2)); self.assertEqual(sum(upstream.values()),6)
if __name__=='__main__':unittest.main()
