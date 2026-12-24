"""P07 additive single-host experimental adapter; the pinned SocialWorld owns transitions."""
from copy import deepcopy
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
import hashlib, json, sys, time

class Refusal(ValueError):
    pass

ACTS = {'social.ask': {'target'}, 'social.childcare': {'hours'},
        'social.job_join': set(), 'move': {'destination'}, 'social.support': {'target', 'amount'}}
VISIBLE = {'social_intention': ('action',), 'social_question_sent': (),
           'social_childcare_reserved': ('hours','cost','until'),
           'social_application_rejected': ('workplace',), 'social_employment_started': ('workplace',),
           'social_departure': ('origin','hour','purpose'), 'social_arrival': ('place',),
           'social_expected_return_missing': ('hour',), 'social_care_missing': ('care_deficit_hours',)}

@dataclass(frozen=True)
class Mandate:
    holder: str
    actor: str
    verb: str
    start: int
    end: int
    target: str | None = None

class Game:
    def __init__(self, base, seed, case='ordinaire', *, world=None, mandates=()):
        base = Path(base).resolve()
        sys.path.insert(0,str(base))
        from worldfit.social_life import SocialWorld
        from worldfit.game_core import canonical_bytes
        self.cls, self.encode = SocialWorld, canonical_bytes
        self.mandates = tuple(mandates)  # supplied by fixture host, never by player command
        self.config = json.loads((base/'data/game/social_household.json').read_text())
        self.config['initial_inputs'] = []  # no scripted employment or drama
        if case == 'garde':
            for p in self.config['persons'][:2]: p['work']['end'] = 21
        if case == 'vacance':
            self.config['persons'][3]['work']['active'] = False
        self.world = SocialWorld.from_snapshot(world) if world is not None else SocialWorld(seed=seed,config=self.config)
        self.telemetry = []

    def digest(self):
        return hashlib.sha256(self.encode(self.world.snapshot())).hexdigest()

    def view(self, actor):
        if actor not in self.world.persons: raise Refusal('session inconnue')
        p = self.world.persons[actor]
        receipts = []
        for e in self.world.observer_events(actor):
            typ, f = e['type'],e['facts']
            if typ == 'social_observation' and f.get('proposition') == 'declared_schedule':
                val = f.get('value', {})
                details = {'proposition':'declared_schedule','source': f.get('source'),
                           'work_end': val.get('work_end')}
            elif typ in VISIBLE:
                details = {k:deepcopy(f[k]) for k in VISIBLE[typ] if k in f}
            else: continue
            receipts.append({'id':e['id'],'type':typ,'tick':e['tick'],'actor':e['actor'],
                             'target':e['target'],'details':details})
        return {'tick':self.world.tick,'actor':actor,'position':p['position'],
                'activity':p['activity']['current'],'balance':self.world.accounts[actor],
                'alive':p['alive'],'receipts':receipts}

    def _translate(self, principal, actor, verb, args, knowledge=()):
        w,t = self.world,self.world.tick
        if verb not in ACTS or type(args) is not dict or set(args)!=ACTS[verb]: raise Refusal('verbe ou arguments hors contrat')
        if principal not in w.persons or actor not in w.persons or not w.persons[principal]['alive'] or not w.persons[actor]['alive']: raise Refusal('acteur indisponible')
        target=args.get('target')
        if principal!=actor and not any((m.holder,m.actor,m.verb,m.target)==(principal,actor,verb,target) and m.start<=t<m.end for m in self.mandates): raise Refusal('mandat absent ou expiré')
        if principal!=actor and verb=='move': raise Refusal('déplacement non délégué dans ce profil')
        visible={e['id'] for e in self.view(principal)['receipts']} & {e['id'] for e in self.view(actor)['receipts']}
        if not isinstance(knowledge,(list,tuple)) or any(type(k) is not str for k in knowledge) or not set(knowledge)<=visible: raise Refusal('information indisponible')
        p,pr=w.persons[actor],w.profile(actor)
        if verb in ('social.ask','social.support'):
            known={pr.get('spouse'), *pr.get('children',[])}
            for e in self.view(actor)['receipts']: known.update([e['actor'],e['target']])
            if not isinstance(target,str) or target==actor or target not in known or target not in w.persons: raise Refusal('destinataire hors contexte connu')
        if verb=='move' and args['destination'] not in {p['home'],p['position'],pr['work']['place']}: raise Refusal('destination hors contexte connu')
        if verb=='social.childcare':
            hours=args['hours']
            if type(hours) is not int or hours<1 or p['age_years']<18 or not pr['children'] or hours*w.social_parameters['childcare_cost_per_hour']>w.accounts[actor]: raise Refusal('garde inadmissible')
        if verb=='social.support':
            amount=args['amount']
            if type(amount) is not int or not 0<amount<=w.accounts[actor]: raise Refusal('montant indisponible')
        # The input ID is semantic within this single-tick, single-act fixture;
        # client transport IDs never choose an ordering. Do not claim global D2.
        action={'id':f'p07-delta:{t}:{actor}:{verb}','tick':t,'actor':actor,'kind':verb,**args,
                'admission':{'principal':principal,'role':'direct' if principal==actor else 'delegated','knowledge':sorted(set(knowledge))}}
        try: return w.validate_input(action)
        except (ValueError,TypeError) as e: raise Refusal(str(e)) from e

    def batch(self, requests=()):
        """All-or-none admission. Unspecified contention is refused; no chosen winner."""
        w=self.world
        actions=[self._translate(**r) for r in requests]
        due=[a for a in w.scheduled_inputs if a['tick']==w.tick]
        actors=[a['actor'] for a in actions]
        if len(actors)!=len(set(actors)) or set(actors)&{a.get('actor') for a in due}: raise Refusal('contention de temps')
        # Conservative gate: contested same vacancy is outside the authorized fixture.
        # Include already scheduled arrivals. Do not use order or a technical ID as policy.
        jobs=Counter(w.profile(a['actor'])['work']['place'] for a in [*due,*actions] if a['kind']=='social.job_join')
        if any(n>1 and n>w.social['jobs'].get(place,{}).get('vacancies',0) for place,n in jobs.items()): raise Refusal('contention de poste sans politique ratifiée')
        trial=self.cls.from_snapshot(w.snapshot())
        try:
            trial.schedule_inputs(actions)
            trial.step()
        except (ValueError,TypeError) as e: raise Refusal(str(e)) from e
        self.world=trial
        return {'admitted':[a['id'] for a in actions],'tick':trial.tick}

    def command(self, principal, actor, verb, args, knowledge=()):
        t=self.world.tick
        try:
            out=self.batch([dict(principal=principal,actor=actor,verb=verb,args=args,knowledge=knowledge)])
        except Refusal as e:
            out={'admitted':[],'tick':t,'reason':str(e)}
        self.telemetry.append({'kind':'attempt','principal':principal,'actor':actor,'verb':verb,'tick':t,'admitted':bool(out['admitted'])})
        return out

    def advance(self, hours, actor=None, interrupt=False):
        if type(hours) is not int or not 1<=hours<=24: raise Refusal('horizon 1–24 h')
        prior={e['id'] for e in self.view(actor)['receipts']} if actor else set()
        for _ in range(hours):
            self.batch()
            if interrupt and actor and any(e['id'] not in prior and e['type'] in ('social_observation','social_care_missing','social_application_rejected') for e in self.view(actor)['receipts']): break


def main():
    import argparse
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--base',required=True);p.add_argument('--seed',default='p07-ordinary');p.add_argument('--case',choices=['ordinaire','garde','vacance'],default='ordinaire');p.add_argument('--actor',choices=['person-0000','person-0001','person-0002','person-0003'],default='person-0001')
    p.add_argument('--human-log',type=Path,help='Optional pseudonymous telemetry; use only with consent');a=p.parse_args()
    g=Game(a.base,a.seed,a.case);uid=a.actor;active_ns=0;log=[];layer='individu'
    print('Lost Humanity — P07, banc historique SocialWorld. Aucun drame imposé. Les autres activités ne sont pas encore raccordées.')
    print('voir | pourquoi | question | garde | soutien | travail | rentrer | candidater | attendre N | interrompre N | couche | quitter')
    print('couche alterne les vues de la même personne (aucun nouveau mandat). Le temps simulé n’avance pas pendant une lecture.')
    while True:
        v=g.view(uid);print(f"h{v['tick']} • {layer} • {v['position']} • {v['activity']} • compte {v['balance']}")
        before=time.monotonic_ns()
        try: line=input('> ').strip()
        except EOFError: break
        elapsed=time.monotonic_ns()-before
        if a.human_log: active_ns+=elapsed
        if line=='quitter': break
        old=g.world.tick; prior_ids={x['id'] for x in v['receipts']}; outcome='view'
        pr=g.world.profile(uid);sp=pr.get('spouse')
        acts={'question':('social.ask',{'target':sp}),'garde':('social.childcare',{'hours':4}),'soutien':('social.support',{'target':sp,'amount':20}),'travail':('move',{'destination':pr['work']['place']}),'rentrer':('move',{'destination':g.world.persons[uid]['home']}),'candidater':('social.job_join',{})}
        if line=='couche': layer='foyer' if layer=='individu' else 'individu';outcome='view_switch'
        elif line in ('voir','pourquoi'):
            print(json.dumps(v,ensure_ascii=False,indent=2));outcome='explain' if line=='pourquoi' else 'view'
        elif line in acts:
            verb,args=acts[line];result=g.command(uid,uid,verb,args);print(result);outcome='admitted' if result['admitted'] else 'refused'
        elif line.startswith(('attendre ','interrompre ')):
            try: g.advance(int(line.split()[1]),uid,line.startswith('interrompre'));outcome='advance'
            except (ValueError,IndexError) as e: print('Horizon ou admission invalide');outcome='invalid'
        else: print('Commande indisponible');outcome='invalid'
        receipts=[x for x in g.view(uid)['receipts'] if x['id'] not in prior_ids]
        if receipts: print(json.dumps(receipts,ensure_ascii=False))
        if a.human_log: log.append({'layer':layer,'kind':outcome,'elapsed_ns':elapsed,'tick_before':old,'tick_after':g.world.tick,'new_receipt_count':len(receipts)})
    if a.human_log:
        # Prompt-to-input includes thinking and unattended time. Explicitly label proxy.
        with a.human_log.open('x') as f: json.dump({'consent_required':True,'active_proxy_ns':active_ns,'limitations':'prompt-to-input; excludes rendering, includes possible unattended intervals','rows':log},f,ensure_ascii=False,indent=2)

if __name__=='__main__': main()
