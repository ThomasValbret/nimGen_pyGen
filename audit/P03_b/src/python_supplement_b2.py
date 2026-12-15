"""P03-b supplemental replay. Python standard library + NumPy for Philox only.
Usage: python -B audit/P03_b/src/python_supplement_b2.py --root .
"""
import argparse, ast, copy, hashlib, heapq, hmac, json, math, os, platform, resource, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from decimal import Decimal, localcontext
from fractions import Fraction
from pathlib import Path
from statistics import median
from types import SimpleNamespace
from typing import Any
from zoneinfo import ZoneInfo
HERE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(HERE/'historical'))
import adressage as legacy
import besoins

def blob(path):
    b=path.read_bytes();return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()

def functions(root):
    paths=[root/'worldfit/runtime.py',root/'worldfit/game_core.py']
    ns={'json':json,'hashlib':hashlib,'Fraction':Fraction,'Any':Any}
    for path,names in zip(paths,[{'addressed_uniform'},{'canonical_bytes','_hash_int'}]):
        a=ast.parse(path.read_text());nodes=[x for x in ast.walk(a) if isinstance(x,ast.FunctionDef) and x.name in names]
        exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),ns)
    return ns, {p.name:blob(p) for p in paths}

def digest(data):return hashlib.sha256(data).digest()
def encode(i,domain='audit'):return json.dumps(['p03b-v1',domain,'actor',str(i),'phenomenon','draw',0],ensure_ascii=False,separators=(',',':')).encode('utf-8')
SEED=1379;MASK=0xffffffff

def threefry(c,k):
    ks=[k[0],k[1],0x1bd11bda^k[0]^k[1]];x=(c[0]+ks[0])&MASK;y=(c[1]+ks[1])&MASK
    for r in range(20):
        x=(x+y)&MASK;n=(13,15,26,6,17,29,16,24)[r%8];y=(((y<<n)|(y>>(32-n)))&MASK)^x
        if (r+1)%4==0:
            j=(r+1)//4;x=(x+ks[j%3])&MASK;y=(y+ks[(j+1)%3]+j)&MASK
    return x,y

def rng_profile(profile,ns):
    key=digest(str(SEED).encode())
    if profile=='fnv32':return lambda i,d='audit':legacy.enfant(SEED,[d,i])
    if profile=='sha256_legacy':return lambda i,d='audit':int(ns['addressed_uniform'](SEED,str(i),d,0)*2**256)
    if profile=='hmac256':return lambda i,d='audit':int.from_bytes(hmac.digest(key,encode(i,d),'sha256'),'big')
    if profile=='philox4x64':
        import numpy as np
        return lambda i,d='audit':int(np.random.Philox(key=int.from_bytes(key[:16],'big'),counter=int.from_bytes(digest(encode(i,d)),'big')).random_raw())
    if profile=='threefry2x32':
        def f(i,d='audit'):
            h=digest(encode(i,d));v=threefry((int.from_bytes(h[:4],'big'),int.from_bytes(h[4:8],'big')),(int.from_bytes(key[:4],'big'),int.from_bytes(key[4:8],'big')));return (v[0]<<32)|v[1]
        return f
    raise ValueError(profile)

def rss():return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss

def timed(fn):
    cs=[];ws=[];result=None
    for _ in range(3):
        c=time.process_time_ns();w=time.perf_counter_ns();result=fn();cs.append((time.process_time_ns()-c)/1e6);ws.append((time.perf_counter_ns()-w)/1e6)
    return result,{'cpu_ms':cs,'wall_ms':ws,'cpu_median_ms':median(cs),'wall_median_ms':median(ws)}

def run_rng(profile,ns):
    f=rng_profile(profile,ns);ids=list(range(5000));base=rss();a,t=timed(lambda:[f(i) for i in ids]);p={}
    for workers in (1,2,4):
        with ThreadPoolExecutor(max_workers=workers) as pool:b=list(pool.map(f,reversed(ids)))
        p[str(workers)]=sum(x!=y for x,y in zip(a,reversed(b)))
    for i in ids[:100]:f(i,'independent')
    return dict(profile=profile,n=len(a),unique=len(set(a)),first_words=[hex(x) for x in a[:5]],digest=hashlib.sha256(json.dumps(a,separators=(',',':')).encode()).hexdigest(),thread_mismatches=p,extension_mismatches=sum(x!=f(i) for i,x in enumerate(a)),rss_baseline_kib=base,rss_peak_kib=rss(),**t)

def run_scheduler(method,n,do_kernel):
    horizon=73048;events=[((i*7919)%horizon,i) for i in range(n)]
    def go():
        count=total=0;trace=hashlib.sha256();updates=0
        def apply(t,i):
            nonlocal count,total
            count+=1
            if do_kernel:total+=((i*31+t)%97)
            trace.update(f'{t}:{i};'.encode())
        if method=='heap':
            q=list(events);heapq.heapify(q)
            while q:
                t,i=heapq.heappop(q);updates+=1;apply(t,i)
        else:
            by={}
            for t,i in events:by.setdefault(t,[]).append(i)
            for t in range(horizon):
                updates+=1
                for i in sorted(by.get(t,[])):apply(t,i)
        return {'events':count,'evaluations':updates,'total':total,'trace':trace.hexdigest()}
    base=rss();r,t=timed(go);return dict(method=method,n=n,kernel=do_kernel,horizon_years=200,rss_baseline_kib=base,rss_peak_kib=rss(),cpu_ms_per_year=t['cpu_median_ms']/200,**r,**t)

def historical(ns):
    out={}
    for label,dt,mode in [('fine',1/6,'frontieres'),('coarse',6,'frontieres'),('event',6,'evenement'),('event_fine',1/6,'evenement'),('event_72h',72,'evenement')]:
        (h,n),t=timed(lambda:besoins.simulation(dt,72,mode));out[label]={'ticks':n,'counts':[sum(x['compteur'][k] for x in h) for k in besoins.BESOINS],'depletions':sum(e[1].startswith('épuisement') for x in h for e in x['log']),**t}
    h=besoins.hab(0);h['stocks']={x:.9 for x in besoins.BESOINS};h['stocks'].update(faim=.1,soif=.1);h['prio']=['soif','faim','sommeil','social'];a=copy.deepcopy(h);b=copy.deepcopy(h);besoins.pas_de_temps(a,1e-6,0);besoins.pas_evenementiel(b,1e-6,0)
    seen={};collisions=[];n=0
    for i in range(500):
        for j in range(400):
            v=legacy.enfant(SEED,['audit',i,j])
            if v in seen:
                n+=1
                if len(collisions)<3:collisions.append([seen[v],[i,j],v])
            else:seen[v]=[i,j]
    return {'needs':out,'tie':{'fixed':a['action'],'event':b['action'],'fixed_faim':a['stocks']['faim'],'event_faim':b['stocks']['faim']},'legacy_collisions':n,'unique':len(seen),'examples':collisions,'fnv_vectors':[legacy.enfant(SEED,['audit',i]) for i in range(20)],'fnv_type_alias':legacy.enfant(SEED,[1])==legacy.enfant(SEED,['1']),'sha_type_alias':ns['addressed_uniform'](SEED,'a','p',1)==ns['addressed_uniform'](SEED,'a','p','1'),'game_type_distinct':ns['_hash_int'](SimpleNamespace(seed=SEED),1)!=ns['_hash_int'](SimpleNamespace(seed=SEED),'1')}

def numeric(ns):
    n=100000
    def loop(z,x):
        for _ in range(n):z+=x
        return z
    out={}
    with localcontext() as ctx:
        ctx.prec=34
        for label,z,x in [('float',0.,.1),('fixed_tenths',0,1),('rational',Fraction(0),Fraction(1,10)),('decimal',Decimal(0),Decimal('0.1'))]:
            r,t=timed(lambda:loop(z,x));out[label]={'sum':str(r/10 if label=='fixed_tenths' else r),**t}
    def int64(x):
        if not -(2**63)<=x<2**63:raise OverflowError('int64')
        return x
    try:int64(2**63);overflow=False
    except OverflowError:overflow=True
    try:ns['canonical_bytes']({'x':.1});float_rejected=False
    except TypeError:float_rejected=True
    z=ZoneInfo('Europe/Paris');a=datetime(2026,10,25,2,30,tzinfo=z,fold=0);b=a.replace(fold=1);c=datetime(2026,3,29,2,30,tzinfo=z)
    return {'arithmetic':out,'checked_overflow':overflow,'legacy_serialization_rejects_float':float_rejected,'fold_separation_seconds':b.timestamp()-a.timestamp(),'gap_roundtrip_changes_wall':c.astimezone(timezone.utc).astimezone(z).replace(tzinfo=None)!=c.replace(tzinfo=None),'threefry_zero':[hex(x) for x in threefry((0,0),(0,0))],'threefry_known_answer':threefry((0,0),(0,0))==(0x6b200159,0x99ba4efe)}

def main():
    p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--child',nargs='*');a=p.parse_args();ns,hashes=functions(a.root)
    if a.child:
        k,*v=a.child;r=run_rng(v[0],ns) if k=='rng' else run_scheduler(v[0],int(v[1]),v[2]=='1');print(json.dumps(r));return
    def child(*args):return json.loads(subprocess.check_output([sys.executable,'-B',__file__,'--root',str(a.root),'--child',*map(str,args)]))
    r={'environment':{'python':sys.version,'platform':platform.platform(),'cpus':os.cpu_count(),'rss_unit':'KiB on Linux','timings':'three repeats; per-profile subprocess; high water includes imports'},'source_blobs':{**hashes,'adressage.py':blob(HERE/'historical/adressage.py'),'besoins.py':blob(HERE/'historical/besoins.py')},'historical':historical(ns),'numeric':numeric(ns),'rng':[child('rng',p) for p in ['fnv32','sha256_legacy','hmac256','philox4x64','threefry2x32']],'scheduler':[child('sched',m,n,k) for n in (100,1000,10000) for k in (0,1) for m in ('heap','scan')]}
    r['scheduler_trace_equal']=all((x['trace'],x['total'],x['events'])==(y['trace'],y['total'],y['events']) for x,y in zip(r['scheduler'][::2],r['scheduler'][1::2]));print(json.dumps(r,indent=2))
if __name__=='__main__':main()
