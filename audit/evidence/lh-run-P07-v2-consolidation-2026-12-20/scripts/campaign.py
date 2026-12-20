"""Scoped additional tests. Existing P07 campaigns are retained by reference, not repeated."""
from pathlib import Path
import argparse, json, hashlib, platform, sys
from fractions import Fraction
from p07_delta import Game,Refusal,Mandate

def dump(p,obj): p.write_text(json.dumps(obj,ensure_ascii=False,indent=2,sort_keys=True)+'\n')
def run(base,out):
    prereg=json.loads((out/'evidence/preregistration.json').read_text());checks=[];runs=[];pairs=[]
    def check(name,condition,detail=None): checks.append({'name':name,'ok':bool(condition),'detail':detail})
    actor,recipient='person-0001','person-0000'
    for case in prereg['cases']:
        for seed in prereg['seeds']:
            arms={}
            for arm in prereg['arms']:
                g=Game(base,seed,case);initial=g.digest();snapshots={};events=[];support=None
                for hour in range(48):
                    if arm=='support_extra_views':
                        g.view(actor);g.view(recipient);g.view(actor)
                    if hour==8 and arm!='idle':
                        support=g.command(actor,actor,'social.support',{'target':recipient,'amount':20});check('support_admitted',support['admitted'],[case,seed,arm]);
                    else: g.batch()
                    if g.world.tick in [12,24,48]:
                        w=g.world; snapshots[str(w.tick)]={'actor_account':w.accounts[actor],'recipient_account':w.accounts[recipient],'care_deficit':dict(w.social['care_deficit']),'attendance':dict(w.social['attendance_hours']),'pending_transfers':sum(1 for e in w.pending if e['kind']=='transfer'),'digest':g.digest(),'residuals':{k:v['residual'] for k,v in w.conservation_report().items() if isinstance(v,dict)}}
                        check('exact_accounting',all(v==0 for v in snapshots[str(w.tick)]['residuals'].values()),[case,seed,arm,w.tick])
                arms[arm]={'case':case,'seed':seed,'arm':arm,'initial':initial,'support':support,'horizons':snapshots,'telemetry':g.telemetry,'book':g.world.book,'events':g.world.events}
                runs.append(arms[arm])
            check('same_initial',len({a['initial'] for a in arms.values()})==1,[case,seed]);check('passivity',arms['support']['horizons']==arms['support_extra_views']['horizons'],[case,seed]);check('trace_replay',arms['support']['events']==arms['support_extra_views']['events'] and arms['support']['book']==arms['support_extra_views']['book'],[case,seed]);
            for h in ['12','24','48']:
                a,b=arms['support']['horizons'][h],arms['idle']['horizons'][h];pairs.append({'case':case,'seed':seed,'hour':int(h),'actor_account_delta':a['actor_account']-b['actor_account'],'recipient_account_delta':a['recipient_account']-b['recipient_account'],'care_deficit_delta':sum(a['care_deficit'].values())-sum(b['care_deficit'].values()),'attendance_delta':sum(a['attendance'].values())-sum(b['attendance'].values())})
    g=Game(base,'pending-delta');g.advance(8);g.command(actor,actor,'social.support',{'target':recipient,'amount':20});s=g.world.snapshot();check('support_pending',any(e['kind']=='transfer' for e in g.world.pending));r=Game(base,'pending-delta',world=s);check('snapshot_exact',g.digest()==r.digest());g.advance(3);r.advance(3);check('pending_replay',g.digest()==r.digest());
    g=Game(base,'refusal-delta');before=g.digest();x=g.command(actor,recipient,'social.support',{'target':actor,'amount':20});check('no_fabricated_mandate',not x['admitted'] and g.digest()==before);x=g.command(actor,actor,'social.support',{'target':recipient,'amount':10**8});check('overspend_refused',not x['admitted'] and g.digest()==before);x=g.command(actor,actor,'social.ask',{'target':recipient},['author-only']);check('knowledge_refusal',not x['admitted'] and g.digest()==before);
    g=Game(base,'mandate-delta',mandates=[Mandate(recipient,actor,'social.support',0,1,recipient)]);x=g.command(recipient,actor,'social.support',{'target':recipient,'amount':20});check('fixture_mandate_valid',bool(x['admitted']));before=g.digest();x=g.command(recipient,actor,'social.support',{'target':recipient,'amount':20});check('fixture_mandate_expires',not x['admitted'] and g.digest()==before);
    c1,c2='person-0002','person-0003';req=[dict(principal=x,actor=x,verb='social.job_join',args={}) for x in (c1,c2)]
    vacancy=[]
    for order in (req,req[::-1]):
        g=Game(base,'vacancy-delta','vacance');before=g.digest();reason=None
        try:g.batch(order)
        except Refusal as e:reason=str(e)
        vacancy.append({'actors':[r['actor'] for r in order],'before':before,'after':g.digest(),'reason':reason,'tick':g.world.tick});check('contested_vacancy_refused',reason is not None and g.digest()==before and g.world.tick==0,vacancy[-1])
    check('permutation_same_refusal',vacancy[0]['reason']==vacancy[1]['reason'] and vacancy[0]['after']==vacancy[1]['after'])
    g=Game(base,'vacancy-delta','vacance');x=g.command(c1,c1,'social.job_join',{});check('single_candidate_admissible',bool(x['admitted']))
    out.joinpath('results').mkdir(exist_ok=True)
    dump(out/'results/checks.json',checks);dump(out/'results/paired_effects.json',pairs);dump(out/'results/contention.json',vacancy)
    # Full causal traces are large but recoverable from the evidence package.
    dump(out/'results/trajectories.json',runs)
    instrument={'I1':{'status':'PASS_SCOPED' if all(c['ok'] for c in checks if c['name'] in ('passivity','trace_replay','snapshot_exact','pending_replay')) else 'FAIL'},'I2':{'status':'PASS_SCOPED' if all(c['ok'] for c in checks if c['name']=='exact_accounting') else 'FAIL'},'I3':{'status':'TECHNICAL_PARTIAL','decision_per_simulated_step':str(Fraction(1,48)),'scope':'one admitted support command in treatment over 48 hourly ticks; other autonomy not counted as player choice','actual_human_seconds':None},'I4':{'status':'OPEN','human_threshold':None},'I5':{'status':'OPEN_HUMAN','engagement':None},'I6':{'status':'PAIRED_OBSERVABLES_ONLY','pairs':len(pairs),'KL':None,'reason':'not a declared distribution/support protocol; no universal utility or reversibility budget'},'I7':{'status':'PAIRED_IDLE_CONTRAST','pairs':len(pairs)},'I8':{'status':'KEEP_PARENT_COMPARATORS','human_superiority_not_required':True},'I9':{'status':'KEEP_OPEN','reason':'not a new institutional counterexample campaign'},'I10':{'status':'SAME_PROFILE_ONLY','R2':None}}
    dump(out/'results/instruments.json',instrument)
    summary={'status':'PARTIAL','checks_passed':sum(c['ok'] for c in checks),'checks_total':len(checks),'new_trajectories':len(runs),'matched_pairs_at_horizons':len(pairs),'cases':prereg['cases'],'seeds':prereg['seeds'],'human_sessions':0,'scientific_validation':'NOT_EXECUTED','D2':'OPEN; conservative refusal fixture only','R2':'OPEN','D3':'OPEN','environment':{'python':sys.version,'platform':platform.platform()},'prereg_sha256':hashlib.sha256((out/'evidence/preregistration.json').read_bytes()).hexdigest()}
    dump(out/'results/summary.json',summary);print(json.dumps(summary,ensure_ascii=False));return 0 if all(c['ok'] for c in checks) else 1
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--base',required=True);p.add_argument('--out',required=True,type=Path);a=p.parse_args();raise SystemExit(run(a.base,a.out))
