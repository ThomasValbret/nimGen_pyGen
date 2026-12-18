"""Independent scenario witnesses; conditional fixtures, not causal estimates."""
import copy,itertools,json,math,sys
from fractions import Fraction as Q
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from operators import *

def run(root,legacy,models):
    checks=[];traces=[]
    def check(group,name,observed,expected):checks.append(dict(group=group,name=name,observed=observed,expected=expected,passed=observed==expected))
    def reject(group,name,fn):
        try:fn();ok=False
        except (ValueError,TypeError,KeyError):ok=True
        check(group,name,ok,True)
    # A01: fixed externally authorized resource envelopes, not a budget-to-learning law.
    population=tuple(range(8));B_snapshot={'competence':.5,'version':7};frozen=copy.deepcopy(B_snapshot)
    cases=[('baseline',(4,4,4),(0,1),1),('extra_budget_unreserved',(4,4,4),(0,1),1),
           ('extra_physical_places_only',(8,4,4),(0,1),1),('transport_access',(4,4,4),tuple(range(6)),1),
           ('teacher_contact',(4,4,4),(0,1),3),('scholarship_when_reachable',(4,4,4),tuple(range(4)),1)]
    outcomes={}
    for name,caps,eligible,contact in cases:
        n=legacy.places(caps);enrolled=legacy.enroll(eligible,tuple(eligible),n)
        outcomes[name]=dict(enrolled=len(enrolled),contact_hours_available=len(enrolled)*contact)
        traces.append(dict(protocol='A01',case=name,authorized_budget_tokens=100,
           exact_capacity=n,eligible=list(eligible),enrolled=list(enrolled),outcome=outcomes[name],
           B_learning_write=False,B_learning_binding='OPEN; competence is supplied, not computed'))
        check('A01',name+'_exclusive',len(enrolled)==len(set(enrolled)) and len(enrolled)<=n,True)
    check('A01','same budget different access',outcomes['transport_access']['enrolled'],4)
    check('A01','budget alone changes no people',outcomes['extra_budget_unreserved'],outcomes['baseline'])
    check('A01','places without reachability ineffective',outcomes['extra_physical_places_only'],outcomes['baseline'])
    check('A01','teacher contact is not access',outcomes['teacher_contact']['enrolled'],2)
    check('A01','teacher contact channel visible',outcomes['teacher_contact']['contact_hours_available'],6)
    check('A01','no competence write',B_snapshot,frozen)
    # A02: counterexample in a declared two-observable fixture. Not a real team-size law.
    small=(.2,.8,.8);large=(.8,.8,.8)
    es,el=predict(models['team_exploration'],small),predict(models['team_exploration'],large)
    ds,dl=predict(models['team_development'],small),predict(models['team_development'],large)
    traces.append(dict(protocol='A02',small=dict(exploration=es,development=ds),large=dict(exploration=el,development=dl),unit='synthetic bounded scores'))
    check('A02','exploration order',es>el,True);check('A02','development reverse order',ds<dl,True)
    check('A02','a single common ordering fails',(es-el)*(ds-dl)<0,True)
    # A03: bottleneck and frontier affect the supplied occurrence rate; money itself is external.
    model=models['discovery_rate'];rate=lambda x:supplied_rate(model,x,[True],True)
    vals={k:rate(x) for k,x in {'baseline':(.4,.4,.8,.2),'funds_above_staff':(.9,.4,.8,.2),
      'no_staff':(.9,0,.8,.2),'mature_domain':(.4,.4,.8,.8),'no_instruments':(.9,.4,0,.2)}.items()}
    traces.append(dict(protocol='A03',rates=vals,scale='per active synthetic tick only'))
    check('A03','funding cannot bypass staff bottleneck',abs(vals['baseline']-vals['funds_above_staff'])<1e-7,True)
    check('A03','no reserved staff',vals['no_staff'],0.)
    check('A03','no reserved instruments',vals['no_instruments'],0.)
    check('A03','domain state matters',vals['mature_domain']<vals['baseline'],True)
    check('A03','hard prerequisite blocks',supplied_rate(model,(.8,.8,.8,.2),[False]),0.)
    check('A03','soft difficulty not hard prerequisite',rate((.8,.8,.8,1.))>0,True)
    # A04: publication/result/corroboration independent in the fixture evidence ledger.
    def e(i,lab,data,outcome,tick):return dict(id=i,lab=lab,dataset=data,outcome=outcome,tick=tick)
    pub=e('pub','','','publication',1);p1=e('p1','A','d1','positive',0);p2=e('p2','B','d2','positive',2)
    n1=e('n1','C','d3','negative',3);n2=e('n2','D','d4','negative',4)
    validation_cases=[('publication only',[pub],'UNRESOLVED'),('one result',[p1,pub],'CANDIDATE'),
      ('same laboratory',[p1,e('same','A','d2','positive',2)],'CANDIDATE'),
      ('same data',[p1,e('same','B','d1','positive',2)],'CANDIDATE'),
      ('independent corroboration',[p1,pub,p2],'SUPPORTED_UNDER_FIXTURE_POLICY'),
      ('contradiction',[p1,pub,p2,n1],'CONTESTED'),('negative corroboration',[p1,pub,p2,n1,n2],'REFUTED_UNDER_FIXTURE_POLICY')]
    for name,events,status in validation_cases:
        original=copy.deepcopy(events);r=validation_state(events)
        check('A04',name,r['status'],status);check('A04',name+' preserves inputs',events,original)
        traces.append(dict(protocol='A04',case=name,result=r))
    reject('A04','duplicate event id',lambda:validation_state([p1,p1]))
    reject('A04','one positive cannot be configured sufficient',lambda:validation_state([p1],1))
    check('A04','history is retained after challenge',len(validation_state([p1,pub,p2,n1])['ledger']),4)
    check('A04','input order is not authority',validation_state([p1,pub,p2]),validation_state([p2,pub,p1]))
    # A05: archive, practice and rights are distinct observations. No P05-B learning function.
    capability_cases=[('archive_only',{'m'},set(),True,True,[]),('expert_only',set(),{'m'},True,True,['m']),
      ('both',{'m'},{'m'},True,True,['m']),('lost_equipment',{'m'},{'m'},False,True,[]),
      ('rights_denied',{'m'},{'m'},True,False,[]),('rights_unknown',{'m'},{'m'},True,None,[])]
    for name,a,p,ins,permission,expected in capability_cases:
        aa,pp=set(a),set(p);v=local_capability(a,p,ins,permission)
        check('A05',name,v['executable'],expected);check('A05',name+' no skill mutation',(a,p)==(aa,pp),True)
        traces.append(dict(protocol='A05',case=name,result=v))
    # Successful practice events are supplied by B; this trace does not generate them.
    trace=[local_capability({'m'},p,True,True) for p in ({'m'},set(),set(),{'m'})]
    check('A05','archive loss/recovery contrast',[bool(s['executable']) for s in trace],[True,False,False,True])
    check('A05','archive persists while experts absent',trace[1]['codified'],['m'])
    check('A05','unknown rights do not default to true',local_capability({'m'},{'m'},True,None)['rights_binding'],'OPEN')
    # A06: conditional, externally supplied sector envelopes show that one sign is insufficient.
    sector={
      'cumulative_open':sector_exposure(True,True,True),'cumulative_closed':sector_exposure(False,True,True),
      'sponsored_open_no_staff':sector_exposure(True,True,False),'sponsored_licensed_staff':sector_exposure(True,True,True)}
    check('A06','cumulative access contrast',sector['cumulative_open']>sector['cumulative_closed'],True)
    check('A06','external funding envelope can reverse contrast',sector['sponsored_open_no_staff']<sector['sponsored_licensed_staff'],True)
    traces.append(dict(protocol='A06',case='conditional sector contrasts',values=sector,
                       qualification='resource and legal permissions supplied externally; no patent incentive or adoption law estimated'))
    rights={'source_owner':'P05-G','version':2,'permission':False};copy_rights=dict(rights)
    check('rights','read effective permission',read_permission(rights,2),False)
    check('rights','no external rights write',rights,copy_rights)
    reject('rights','stale permission version',lambda:read_permission(rights,1))
    reject('rights','false owner',lambda:read_permission(dict(rights,source_owner='P05-I'),2))
    reject('rights','string is not legal permission',lambda:read_permission(dict(rights,permission='yes'),2))
    # Exact active threshold, arbitrary subdivisions and passive observations: inherited D04.
    for rate in (Q(1,10),Q(1,3),Q(1),Q(4)):
        for th in (Q(1,10),Q(1),Q(3)):
            expected=str(th/rate) if th<=4*rate else None
            for parts in (1,2,4,8,16):
                s=dict(remaining=str(th),elapsed='0',event_time=None)
                for _ in range(parts):
                    before=dict(s);check('hazard','passive observation',frozen_snapshot(s),before)
                    s=advance_hazard(s,Q(4,parts),rate)
                check('hazard',f'{rate}:{th}:{parts}',s['event_time'],expected)
    s=dict(remaining='1',elapsed='0',event_time=None)
    s=advance_hazard(s,2,Q(1,4));s=advance_hazard(s,10,0);s=advance_hazard(s,2,Q(1,4))
    check('hazard','pause resumes stored threshold',s['event_time'],'14')
    reject('hazard','negative step',lambda:advance_hazard(dict(remaining='1',elapsed='0'),-1,1))
    reject('hazard','negative rate',lambda:advance_hazard(dict(remaining='1',elapsed='0'),1,-1))
    # Joint P04 representation witness: equal marginals cannot erase the needed residual.
    a=[(1,1),(0,0)];b=[(1,0),(0,1)]
    check('representation','same marginal counts',[sum(p[i] for p in a) for i in range(2)],[1,1])
    check('representation','joint capability differs',(legacy.cohort_success(a),legacy.cohort_success(b)),(1,0))
    # Three-way composition with frozen model, external rights and hypothesis state.
    composition=[]
    for x in itertools.product((0.,.5,1.),repeat=4):
        for hard,permission,supported in itertools.product((False,True),(False,True,None),(False,True)):
            rate=supplied_rate(model,x,[hard]);practical=local_capability({'m'},{'m'} if supported else set(),bool(x[2]),permission)
            passed=0<=rate<=1+1e-7 and (hard or rate==0) and (permission is True or not practical['executable'])
            composition.append(dict(inputs=x,hard=hard,permission=permission,supported=supported,rate=rate,executable=practical['executable'],passed=passed))
    check('composition','all conditional envelopes admissible',all(r['passed'] for r in composition),True)
    check('composition','no adoption output',not any('adoption' in k for r in composition for k in r),True)
    # Refuse extrapolation and nonfinite values instead of quietly completing an open port.
    for bad in [(-.1,.5,.5,0.),(1.1,.5,.5,0.),(float('nan'),.5,.5,0.),(True,.5,.5,0.)]:
        reject('domain',repr(bad),lambda bad=bad:predict(model,bad))
    result=dict(status='PASS_FIXTURE_ONLY' if all(c['passed'] for c in checks) else 'FAIL',passed=sum(c['passed'] for c in checks),total=len(checks),
      checks=checks,traces=traces,composition_scenarios=len(composition),
      limits=['No empirical/causal parameter identified','No P05-B learning or F/G/H/P06 authority implemented','No canonical instance/RNG/numeric profile binding','No human playtest'])
    (root/'results/contracts_raw.json').write_text(json.dumps(result,ensure_ascii=False,sort_keys=True,indent=2)+'\n')
    (root/'results/composition_raw.json').write_text(json.dumps(composition,ensure_ascii=False,sort_keys=True,indent=2)+'\n')
    assert all(c['passed'] for c in checks),[c for c in checks if not c['passed']]
    return result
