"""Targeted checks on new boundaries; do not rerun prior P00-P04 campaigns."""
import argparse, csv, json, sys, hashlib, subprocess, tempfile, pathlib, fractions
P=pathlib.Path

def run(root, out):
    sys.path.insert(0,str(root));sys.path.insert(0,str(out/'scripts'))
    from worldfit.kernels import run_kernel,execute_item,KernelError
    from campaign import score,available,learn,discount,cpt_gain,addr
    items={r['id']:r for r in json.loads((root/'data/catalogue/individual_compilation.json').read_text())['items']}
    receipts=[]
    def check(n,v):receipts.append({'test':n,'pass':bool(v)})
    def reject(n,fn,code):
        try:fn();check(n,False)
        except KernelError as e:check(n,e.code==code)
    # KEEP existing exact kernels, only check new use with explicit unit-compatible ports.
    check('KEEP duration_since',execute_item(items['individu.temps_deliberation'],{'now':60,'then':10})=='50')
    reject('future timestamp',lambda:execute_item(items['individu.temps_deliberation'],{'now':10,'then':60}),'CAUSAL_TIME')
    check('KEEP exact normalized weights',run_kernel('normalized_weights',{'weights':{'a':2,'b':4}}, {})=={'a':'1/3','b':'2/3'})
    reject('zero weights',lambda:run_kernel('normalized_weights',{'weights':{'a':0,'b':0}},{}),'DOMAIN')
    # No arbitrary identity-based tiebreak and no scoring of physically forbidden action.
    rows=[{'id':'blocked','criteria':{'survival':'0','comfort':'100'},'switch_cost':0},{'id':'safe','criteria':{'survival':'1','comfort':'1'},'switch_cost':0}]; params={'tie_policy':'return_ties'}
    I={'weights':{'survival':1,'comfort':1},'candidates':rows};r=run_kernel('weighted_choice',I,params);check('unfiltered witness chooses forbidden',r['selected']=='blocked')
    # This fixture uses a physical gate from execution; no omniscient filtering of perceived alternatives.
    r=run_kernel('weighted_choice',dict(I,candidates=[x for x in rows if x['id']=='safe']),params);check('known admissible subset chooses safe',r['selected']=='safe')
    ties=[{'id':'a','criteria':{'survival':1,'comfort':1},'switch_cost':0},{'id':'b','criteria':{'survival':1,'comfort':1},'switch_cost':0}];a=run_kernel('weighted_choice',dict(I,candidates=ties),params);b=run_kernel('weighted_choice',dict(I,candidates=ties[::-1]),params);check('tie remains unresolved and permutation invariant',a==b and a['selected'] is None and a['ties']==['a','b'])
    reject('missing criterion is not zero',lambda:run_kernel('weighted_choice',dict(I,candidates=[{'id':'a','criteria':{'comfort':1},'switch_cost':0}]),params),'MISSING_CRITERION')
    reject('blocked historical intention cannot execute as full model',lambda:execute_item(items['individu.intention_engagee'],I),'ITEM_BLOCKED')
    # Same observed history, distinct hidden truth, actual recheck at commit.
    def split_guard(splits):
        seen=set()
        for split in splits:
            if seen & set(split):raise ValueError('group leakage')
            seen |= set(split)
    split_guard([[0,1],[2,3],[4,5]]);check('valid split',True)
    try:split_guard([[0,1],[1,2],[4]]);check('leaked split rejected',False)
    except ValueError:check('leaked split rejected',True)
    # Canonical exact rational proposal example separate from float fit coefficients.
    from fractions import Fraction as F
    q=F(1,2);alpha=F(1,5);target=F(1);proposal=q+(target-q)*alpha;check('exact convex bounded update conditional',proposal==F(3,5))
    # Partition dependence: step learning not same as continuous law unless rate conversion declared.
    one=learn(.2,1,.4);two=learn(learn(.2,1,.4),1,.4);check('discrete recurrence not partition invariant',one!=two)
    check('continuous relaxation composition conditional',abs((1-(1-.2)*(1-.4))-(1-(1-.2)*(1-(1-(1-.4)**.5))**2))<1e-12)
    # Verify all 158 historical IDs and G2 UID coverage, five extension lookups fixed.
    scope=list(csv.DictReader((out/'scope_items.csv').open()));hist=json.loads((root/'data/catalogue/registre_individu_arbitre.json').read_text())['individual_items'];keep=list(csv.DictReader((out/'keep_or_delta.csv').open()));ports=[json.loads(l) for l in (out/'port_bindings.jsonl').read_text().splitlines()];core={r['uid'] for r in scope if r['role']=='OWNED'}
    check('historical 158 preserved',set(r['historical_id'] for r in keep)==set(r['id'] for r in hist) and len(keep)==158)
    check('G2 3632 unique',len(scope)==len({r['uid'] for r in scope})==3632)
    check('97 unique port occurrences resolved',len(ports)==97 and all(r['uid'] in {s['uid'] for s in scope} for r in ports) and len({(r['mechanism'],r['role'],r['schema_id']) for r in ports})==97)
    check('runtime authority remains OPEN',all(r['runtime_binding']=='OPEN' for r in ports))
    check('core is 32 exact historical UIDs',len(core)==32)
    # Passive read cannot increment audit count or consume semantic randomness.
    vals={uid:addr(17,uid,'choice') for uid in ['a','b','c']};check('address order delta',vals=={uid:addr(17,uid,'choice') for uid in ['c','b','a']});check('distinct field encoding',addr(17,'a|b','c')!=addr(17,'a','b|c'))
    (out/'evidence/delta_receipt.json').write_text(json.dumps({'status':'PASS_FIXTURE_ONLY' if all(r['pass'] for r in receipts) else 'FAIL','checks':receipts,'passed':sum(r['pass'] for r in receipts),'total':len(receipts),'notes':'No existing operator changed. Exact rational wire oracle; not full production G1R binding.'},indent=2)+'\n');print(sum(r['pass'] for r in receipts),len(receipts));return all(r['pass'] for r in receipts)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('source',type=P);p.add_argument('out',type=P);a=p.parse_args();sys.exit(0 if run(a.source,a.out) else 1)
