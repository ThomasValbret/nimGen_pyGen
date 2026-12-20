"""P05-J D reference composition, separately labelled planning fixture (not SocialWorld)."""
from copy import deepcopy
from pathlib import Path
import sys, json
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'evidence/upstream'))
import p05j_d as d

PROPOSALS={
 'bar':{'participants':['adult_a','friend_b'],'start':18,'end':20,'resource':'bar','cost':6},
 'film':{'participants':['adult_a','adult_c','child'],'start':18,'end':20,'resource':'screen','cost':0},
 'jeu':{'participants':['adult_a','friend_b','adult_c'],'start':18,'end':20,'resource':'table','cost':0},
 'appel':{'participants':['adult_a','friend_b'],'start':20,'end':21,'resource':'channel','cost':0},
 'couple':{'participants':['adult_a','adult_c'],'start':20,'end':21,'resource':'room','cost':0},
 'garde':{'participants':['adult_c','child'],'start':18,'end':20,'resource':'room','cost':0},
 'service':{'participants':['adult_a'],'start':18,'end':20,'resource':'clinic','cost':0},
 'repos':{'participants':['adult_a'],'start':21,'end':24,'resource':'room','cost':0}}

class Agenda:
    def __init__(self,late=False):
        self.state={'members':{u:{'kind':'child' if u=='child' else 'adult'} for u in ['adult_a','adult_c','friend_b','child']},'accounts':{'adult_a':50,'adult_c':50,'venue':0},'obligations':[], 'reservations':{}}
        self.capacity={'bar':2,'screen':3,'table':3,'channel':2,'room':2,'clinic':1}
        if late:self.state['reservations']['person:adult_a']=[{'uid':'shift','start':17,'end':21,'quantity':1,'authorized':True}]

    def propose(self, name, accepted, *, authorized=True):
        # Inputs are host-declared scenario/consent, not inferred minds.
        if name not in PROPOSALS:return {'status':'REFUSED','reason':'unknown activity'}
        p=PROPOSALS[name]; participants=p['participants']
        if not authorized or set(accepted)!=set(participants):return {'status':'REFUSED','reason':'authorization or participant acceptance absent'}
        trial=deepcopy(self.state); res=trial['reservations']; uid=name+':'+str(len(trial['obligations']))
        def reserve(key,cap,n):
            res[key]=d.reserve(res.get(key,[]),{'uid':uid+':'+key,'start':p['start'],'end':p['end'],'quantity':n,'authorized':True},cap)
        try:
            for actor in participants:reserve('person:'+actor,1,1)
            reserve('resource:'+p['resource'],self.capacity[p['resource']],len(participants))
            if p['cost']:trial['accounts']=d.transfer(trial['accounts'],'adult_a','venue',p['cost'],True)
        except ValueError as e:return {'status':'REFUSED','reason':str(e)}
        trial['obligations'].append({'uid':uid,'name':name,**p});self.state=trial
        return {'status':'RESERVED_REFERENCE_ONLY','uid':uid,'no_social_effect_claim':True}

    def view(self):return deepcopy(self.state)


def campaign(out):
    p=Path(out); checks=[];rows=[]
    def check(n,v):checks.append({'check':n,'ok':bool(v)})
    for name in PROPOSALS:
        a=Agenda();before=a.view();accepted=PROPOSALS[name]['participants'];bad=a.propose(name,accepted[:-1]);check(name+'_refusal_atomic',bad['status']=='REFUSED' and a.view()==before)
        bad=a.propose(name,accepted,authorized=False);check(name+'_rights_atomic',bad['status']=='REFUSED' and a.view()==before)
        good=a.propose(name,accepted);check(name+'_reserved',good['status']=='RESERVED_REFERENCE_ONLY');check(name+'_money_conserved',sum(a.state['accounts'].values())==sum(before['accounts'].values()));rows.append({'case':name,'decision':good,'before':before,'after':a.view()})
    a=Agenda(late=True);before=a.view();r=a.propose('film',PROPOSALS['film']['participants']);check('late_shift_blocks_film',r['status']=='REFUSED' and a.view()==before)
    a=Agenda();a.propose('jeu',PROPOSALS['jeu']['participants']);before=a.view();r=a.propose('bar',PROPOSALS['bar']['participants']);check('same_people_no_double_time',r['status']=='REFUSED' and a.view()==before)
    a=Agenda();a.capacity['screen']=2;before=a.view();r=a.propose('film',PROPOSALS['film']['participants']);check('capacity_no_double_booking',r['status']=='REFUSED' and a.view()==before)
    a=Agenda();a.state['accounts']['adult_a']=0;before=a.view();r=a.propose('bar',PROPOSALS['bar']['participants']);check('no_money_no_bar_atomic',r['status']=='REFUSED' and a.view()==before)
    a=Agenda();a.propose('film',PROPOSALS['film']['participants']);s={k:a.state[k] for k in ('members','accounts','obligations')};parts=d.partition(s,['adult_a','child']);check('typed_partition_exact',d.restore(parts)==s)
    # Medical shift / childcare are agenda commitments, not medical effect or legal authority.
    a=Agenda();a.propose('garde',PROPOSALS['garde']['participants']);before=a.view();r=a.propose('film',PROPOSALS['film']['participants']);check('care_competes_with_leisure',r['status']=='REFUSED' and a.view()==before)
    result={'status':'PARTIAL_REFERENCE_ONLY','checks':checks,'passed':sum(c['ok'] for c in checks),'total':len(checks),'scenarios':rows,'limits':['Only schedules, resources and toy costs; no effect on trust, fatigue, skill, relationships, health or human experience.','No SocialWorld integration or production binding. Host-declared acceptance is not generated consent.']}
    p.write_text(json.dumps(result,ensure_ascii=False,indent=2,sort_keys=True)+'\n');print(result['passed'],result['total']);return 0 if all(c['ok'] for c in checks) else 1

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--campaign',type=Path);p.add_argument('--late',action='store_true');args=p.parse_args()
    if args.campaign:raise SystemExit(campaign(args.campaign))
    a=Agenda(args.late)
    print('Banc agenda P05-J distinct : réservez des créneaux, pas de conséquence sociale simulée.')
    for name,prop in PROPOSALS.items():print(name,prop)
    while True:
        try: command=input('activité / voir / quitter > ').strip()
        except EOFError:break
        if command=='quitter':break
        if command=='voir':print(json.dumps(a.view(),ensure_ascii=False));continue
        if command not in PROPOSALS:print('Activité inconnue');continue
        answer=input('Accords de tous les participants fournis par la fixture ? oui/non > ').strip()
        print(a.propose(command,PROPOSALS[command]['participants'] if answer=='oui' else []))
