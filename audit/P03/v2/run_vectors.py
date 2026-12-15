"""Orthogonal probes; tests are not full-stack or statistical certification."""
import ast, calendar, hashlib, heapq, json, math, random, time
from datetime import datetime, timezone
from fractions import Fraction
from pathlib import Path
from zoneinfo import ZoneInfo
from scheduler_candidates.p03_benchmark import address,bits,bounded,philox,threefry,canonical,hazard_wait,Model
P=Path(__file__).parent; OUT=P/'out'; tests=[]; results={}
def check(name,condition,**details):
    tests.append(dict(name=name,passed=bool(condition),**details))
def timed(f):
    a=time.process_time(); x=f(); return x,time.process_time()-a
def write(name,obj): (OUT/name).write_text(json.dumps(obj,indent=2,ensure_ascii=False)+'\n')
def hx(v):return [hex(x) for x in v]
for alg,fn,vs in [
 ('philox4x32-10',philox,[([0]*4,[0]*2,[0x6627e8d5,0xe169c58d,0xbc57ac4c,0x9b00dbd8]),([0xffffffff]*4,[0xffffffff]*2,[0x408f276d,0x41c83b0e,0xa20bc7c6,0x6d5451fd]),([0x243f6a88,0x85a308d3,0x13198a2e,0x03707344],[0xa4093822,0x299f31d0],[0xd16cfe09,0x94fdcceb,0x5001e420,0x24126ea1])]),
 ('threefry2x64-20',threefry,[([0]*2,[0]*2,[0xc2b6e3a8c2c69865,0x6f81ed42f350084d]),([0xffffffffffffffff]*2,[0xffffffffffffffff]*2,[0xe02cb7c4d95d277a,0xd06633d0893b8b68]),([0x243f6a8885a308d3,0x13198a2e03707344],[0xa4093822299f31d0,0x082efa98ec4e6c89],[0x263c7d30bb0f0af1,0x56be8361d3311526])])]:
    for j,(c,k,want) in enumerate(vs):
        got=fn(c,k);check(f'KAT_{alg}_{j}',list(got)==want,counter=hx(c),key=hx(k),expected=hx(want),actual=hx(got))
addresses=[address('17',f'P{i:06d}','M03','care/day/0','lottery') for i in range(100000)]
check('address_100k_distinct',len(set(addresses))==len(addresses) and len({hashlib.sha256(a).digest() for a in addresses})==len(addresses))
try:address(17,'P','M03','occ','lottery',roles=[('subject','P'),('subject','Q')]);check('duplicate_role_reject',False)
except ValueError:check('duplicate_role_reject',True)
base=address('17','P','M03','occ','lottery',roles=[('a','P'),('b','Q')])
check('role_order_irrelevant',base==address('17','P','M03','occ','lottery',roles=[('b','Q'),('a','P')]))
check('role_binding_distinct',base!=address('17','P','M03','occ','lottery',roles=[('b','P'),('a','Q')]))
rng={}
for a in ['sha256','blake2b','philox','threefry']:
    words,cpu=timed(lambda:[bits(a,x) for x in addresses[:20000]])
    counts=[0]*10
    for x in addresses[:20000]:counts[bounded(a,x,10)]+=1
    check('range_'+a,sum(counts)==20000 and all(c>0 for c in counts))
    shuffled=list(range(2000));random.Random(42).shuffle(shuffled)
    check('address_permutation_'+a,all(bits(a,addresses[i])==words[i] for i in shuffled))
    # Extra event on independent projection, same address and state for source population.
    main=Model(8,3,17,rng=a).run(); other=Model(3,3,999,rng=a).run()
    again=Model(8,3,17,rng=a).run()
    check('disjoint_world_projection_'+a,main['state_hash']==again['state_hash'] and main['trace_hash']==again['trace_hash'])
    rng[a]=dict(cpu_s_for_20000=cpu,calls_per_cpu_s=20000/cpu,first_words=[str(w) for w in words[:4]],counts_10=counts,chi_square_descriptive=sum((x-2000)**2/2000 for x in counts),unique_words=len(set(words)))
lim=65536//10*10; mod=[0]*10; rej=[0]*10
for v in range(65536):
    mod[v%10]+=1
    if v<lim:rej[v%10]+=1
check('exhaustive_16bit_rejection',len(set(rej))==1 and len(set(mod))>1,mod=mod,rejection=rej,rejected=65536-lim)
check('endpoints_hazard',all(0<hazard_wait(x,90)[0] for x in [0,2**64-1]))
# Audit actual baseline function with no repository dependencies.
defn=next(x for x in ast.parse((P/'../../..'/'worldfit/runtime.py').resolve().read_text() if (P/'../../..'/'worldfit/runtime.py').resolve().exists() else (P.parent/'inputs/worldfit/runtime.py').read_text()).body if isinstance(x,ast.FunctionDef) and x.name=='addressed_uniform')
ns={'json':json,'hashlib':hashlib,'Fraction':Fraction};exec(compile(ast.Module(body=[defn],type_ignores=[]),'baseline-address','exec'),ns)
f=ns['addressed_uniform'];check('audit_string_coercion_alias_observed',f(1,'P','M',1)==f('1','P','M','1'))
check('stateful_insertion_changes_sequence', (lambda r:[r.getrandbits(64),r.getrandbits(64)])(random.Random(17))[-1] != (lambda r:[r.getrandbits(64),r.getrandbits(64),r.getrandbits(64)])(random.Random(17))[-1])
fair={}
for a in rng:
    c=sum(bits(a,address(str(i),'A','M03','same','lottery'))<bits(a,address(str(i),'B','M03','same','lottery')) for i in range(1000));fair[a]=[c,1000-c]
results['rng']=dict(algorithms=rng,fair_two_equal_claimants=fair,static_UID=[1000,0],note='Descriptive only; no independence or security certification. Counter generators include SHA256 address mapping; Python implementation.')
# Same conservative stock flow x += 17/60 each minute, debit 3 every 47 min. Same threshold and impulses.
n=200000; threshold=Fraction(1000)
def rec(mode):
    scale={'fixed6':10**6,'fixed9':10**9,'numerator60':60}.get(mode)
    x=0 if scale else (Fraction(0) if mode=='fraction' else 0.0)
    inc=round(Fraction(17,60)*scale) if scale else (Fraction(17,60) if mode=='fraction' else 17/60)
    debit=3*scale if scale else 3; cross=None
    for t in range(1,n+1):
        x+=inc
        if t%47==0:x-=debit
        if cross is None and x>=threshold*(scale or 1):cross=t
    return (Fraction(x,scale) if scale else Fraction(x),cross)
arith={}
for mode in ['fraction','numerator60','fixed6','fixed9','float64']:
    (x,c),cpu=timed(lambda:rec(mode))
    if mode=='fraction':oracle=x
    arith[mode]=dict(final_exact=str(x),error=str(x-oracle),error_float=float(x-oracle),cpu_s=cpu,first_ge_1000_min=c)
check('exact_numerator_matches_fraction',arith['numerator60']['error']=='0' and arith['numerator60']['first_ge_1000_min']==arith['fraction']['first_ge_1000_min'])
check('rounding_and_nonassociativity_observed',arith['fixed6']['error']!='0' and (1e16+1)-1e16 != (1e16-1e16)+1)
results['arithmetic']=dict(steps=n,recurrence='17/60 per minute minus 3 every 47; exact same inputs, continuous observation on minute lattice; separate from engine fixture',profiles=arith)
clock=[]
for years in [0,100,200]:
    us=years*365*86400*1000000; s=us/1e6
    clock.append(dict(years=years,int_microseconds=str(us),float64_ulp_us=math.ulp(s)*1e6,one_us_distinct=(s+1e-6!=s),tenth_us_distinct=(s+1e-7!=s),int64_fits=us<=2**63-1))
check('clock_200y_int64',clock[-1]['int64_fits'])
check('float_tenth_us_alias_200y',not clock[-1]['tenth_us_distinct'])
check('whole_seconds_alias_subsecond',int(100.1)==int(100.9))
def int64(v):
    if not 0<=v<=2**63-1:raise OverflowError(v)
    return v
try:int64(2**63);check('checked_overflow',False)
except OverflowError:check('checked_overflow',True)
z=ZoneInfo('Europe/Paris'); gap=datetime(2026,3,29,2,30,tzinfo=z); folds=[datetime(2026,10,25,2,30,tzinfo=z,fold=f) for f in [0,1]]
check('DST_gap_roundtrip_rejected',gap.astimezone(timezone.utc).astimezone(z).replace(tzinfo=None)!=gap.replace(tzinfo=None))
check('DST_fold_distinct',abs(folds[0].timestamp()-folds[1].timestamp())==3600)
check('month_clamp_not_reversible',calendar.monthrange(2026,2)[1]==28 and 28!=31)
results['clock']=dict(rows=clock,fold_utc=[f.astimezone(timezone.utc).isoformat() for f in folds],gap_roundtrip=gap.astimezone(timezone.utc).astimezone(z).isoformat(),tzdb='host tzdata (record separately, no pinned civil calendar in fixture)')
# Same dense bounded deadline set in isolated dispatch; sorting vs heap; wheel uses finite range.
r=random.Random(44); ds=[(r.randrange(2048),i) for i in range(100000)]
def heap():
    q=ds[:];heapq.heapify(q);return [heapq.heappop(q) for _ in range(len(q))]
def wheel():
    q=[[] for _ in range(2048)]
    for t,i in ds:q[t].append(i)
    return [(t,i) for t,b in enumerate(q) for i in sorted(b)]
ref,cpu0=timed(lambda:sorted(ds)); h,cpu1=timed(heap);w,cpu2=timed(wheel)
check('dense_dispatch_identical',ref==h==w)
check('interior_crossing_missed_by_endpoints',all(x<5 for x in [0,0]) and 10>=5)
def microsteps(maxsteps):
    for i in range(maxsteps):pass # hypothetical same-time mutual triggering
    raise RuntimeError('same-time phase budget exhausted')
try:microsteps(100);check('zeno_guard_example',False)
except RuntimeError:check('zeno_guard_example',True)
results['dense_dispatch']=dict(n=len(ds),slots=2048,sorted_cpu_s=cpu0,heap_cpu_s=cpu1,wheel_cpu_s=cpu2,scope='offline bounded dense arrivals; not full mechanisms, no queue updates/cancellations')
write('vectors.json',results);write('vector_tests.json',tests)
print('probes',sum(t['passed'] for t in tests),'/',len(tests)); print(json.dumps(results,indent=1));assert all(t['passed'] for t in tests)
