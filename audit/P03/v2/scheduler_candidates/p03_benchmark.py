"""Independent P03.v2 fixture. stdlib only. All rates synthetic unless noted."""
import argparse, csv, hashlib, heapq, json, math, os, platform, random, resource, sys, time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, asdict
from pathlib import Path
from fractions import Fraction

MASK32=(1<<32)-1; MASK64=(1<<64)-1
DAY=1440; US_PER_MIN=60_000_000
def canonical(v):
    return json.dumps(v,ensure_ascii=True,sort_keys=True,separators=(",",":"),allow_nan=False).encode("ascii")
def digest(v): return hashlib.sha256(canonical(v)).hexdigest()
def philox(c,k):
    c=list(c); k=list(k)
    for _ in range(10):
        p=0xD2511F53*c[0]; q=0xCD9E8D57*c[2]
        c=[((q>>32)^c[1]^k[0])&MASK32,q&MASK32,((p>>32)^c[3]^k[1])&MASK32,p&MASK32]
        k=[(k[0]+0x9E3779B9)&MASK32,(k[1]+0xBB67AE85)&MASK32]
    return tuple(c)
def threefry(c,k):
    ks=[*k,k[0]^k[1]^0x1BD11BDAA9FC1A22]
    a=(c[0]+ks[0])&MASK64; b=(c[1]+ks[1])&MASK64
    for i in range(20):
        r=(16,42,12,31,16,32,24,21)[i%8]
        a=(a+b)&MASK64; b=(((b<<r)|(b>>(64-r)))&MASK64)^a
        if (i+1)%4==0:
            s=(i+1)//4
            a=(a+ks[s%3])&MASK64; b=(b+ks[(s+1)%3]+s)&MASK64
    return a,b

def address(seed,uid,mech,occ,purpose,index=0,dist="u64.v1",world="p03-fixture",roles=None):
    if roles is None: roles=[("subject",uid)]
    roles=sorted(roles)
    if len({r for r,u in roles})!=len(roles): raise ValueError("duplicate role")
    if type(index) is not int or index<0: raise ValueError("bad index")
    parts=["p03.address.v2",world,str(seed),mech,"fixture.v2",roles,occ,purpose,index,dist]
    if any(not isinstance(v,str) or not v for v in [world,mech,occ,purpose,dist,*[x for pair in roles for x in pair]]):raise ValueError("bad address")
    return canonical(parts)
def bits(algorithm,addr,attempt=0):
    # Rejection attempt is not a new semantic draw; no dependence on other addresses.
    data=canonical(["P03.bits.v2",addr.decode("ascii"),attempt])
    h=hashlib.sha256(data).digest()
    if algorithm=="sha256": return int.from_bytes(h[:8],"big")
    if algorithm=="blake2b": return int.from_bytes(hashlib.blake2b(data,digest_size=8).digest(),"big")
    if algorithm=="philox":
        w=[int.from_bytes(h[i:i+4],"little") for i in range(0,24,4)]
        c=philox(w[:4],w[4:]);return c[0]|c[1]<<32
    if algorithm=="threefry":
        w=[int.from_bytes(h[i:i+8],"little") for i in range(0,32,8)]
        return threefry(w[:2],w[2:])[0]
    raise ValueError(algorithm)
def bounded(alg,addr,n):
    if not 0<n<=1<<64:raise ValueError("bad bound")
    limit=(1<<64)//n*n
    for attempt in range(1000):
        x=bits(alg,addr,attempt)
        if x<limit:return x%n
    raise RuntimeError("rejection budget exceeded")
def hazard_wait(b,rate):
    # 53-bit midpoint uniform strictly inside (0,1), using 52 bits so midpoint representable.
    u=((b>>12)+0.5)/2**52
    target=math.ceil(-math.log1p(-u)*1_000_000)
    return max(1,(target+rate-1)//rate),target
@dataclass
class Person:
    uid:str; fatigue:int; last:int=0; rate:int=-90; active:bool=False
    switch:int=-60; gen:int=0; position:str="home"; granted:int=0; arrivals:int=0
    effects:int=0; discoveries:int=0; switches:int=0
class Model:
    def __init__(self,n,days,seed,engine="hybrid",rng="sha256",workers=1,permute=False,rename=False,extra=False,trace=False):
        self.n=n;self.days=days;self.end=days*DAY;self.seed=seed;self.engine=engine;self.rng=rng
        self.step={"fine":1,"batch15":15,"batch60":60,"hybrid":None}[engine]
        self.ids=[f"P{i:06d}" for i in range(n)]
        self.people={u:Person(u,(480+(i*37)%120)*60) for i,u in enumerate(self.ids)}
        self.names={u:("renamed-"+str(i) if rename else "Person "+str(i)) for i,u in enumerate(self.ids)}
        if permute:random.Random(818).shuffle(self.ids)
        self.extra=extra;self.pool=ThreadPoolExecutor(max_workers=workers) if workers>1 else None
        self.heap=[];self.count=Counter();self.stock=0;self.allocated=0;self.delivered=0;self.used=0;self.supplied=0
        self.trace=[] if trace else None;self.batch=[];self.hash=hashlib.sha256();self.trace_bytes=0
        self.t=0
        self.push(360,1,"work","",0);self.push(480,2,"allocate","",0);self.push(1320,1,"rest","",0)
        if self.step is None:
            for p in self.people.values(): self.root(p,0)
    def push(self,t,phase,kind,u,d):
        if t<self.t:raise AssertionError("retrograde scheduling")
        heapq.heappush(self.heap,(t,phase,kind,u,d));self.count["heap_push"]+=1
    def pop(self):
        self.count["heap_pop"]+=1;return heapq.heappop(self.heap)
    def emit(self,phase,kind,u,*data):
        self.batch.append((self.t,phase,kind,u,*data));self.count[kind]+=1
    def flush(self):
        for e in sorted(self.batch):
            b=canonical(e)+b"\n";self.hash.update(b);self.trace_bytes+=len(b)
            if self.trace is not None:self.trace.append(e)
        self.batch=[]
    def advance(self,p,t):
        assert t>=p.last
        p.fatigue=max(0,min(60_000,p.fatigue+p.rate*(t-p.last)));p.last=t
        self.count["flow_eval"]+=1
    def guard(self,p,phase):
        self.count["guard_eval"]+=1
        if self.t-p.switch>=60 and ((p.active and p.fatigue<=15_000) or (not p.active and p.fatigue>=36_000)):
            p.active=not p.active;p.switch=self.t;p.switches+=1
            self.emit(phase,"enter" if p.active else "exit",p.uid)
            return True
        return False
    def root(self,p,t):
        self.count["root_eval"]+=1;p.gen+=1
        # First eligible lattice tick at threshold, only valid until next rate/impulse change.
        if p.active:
            if p.fatigue<=15000: dt=0
            elif p.rate<0:dt=(p.fatigue-15000-p.rate-1)//(-p.rate)
            else:return
        else:
            if p.fatigue>=36000:dt=0
            elif p.rate>0:dt=(36000-p.fatigue+p.rate-1)//p.rate
            else:return
        due=max(t+dt,p.switch+60,t+1)
        # When already above threshold but moving away, eligibility may occur after leaving.
        self.push(due,0,"root",p.uid,p.gen)
    def prepare(self,u,day):
        p=self.people[u]
        tie=bits(self.rng,address(self.seed,u,"M03",f"care/day/{day}","lottery"))
        risk=bits(self.rng,address(self.seed,u,"M35",f"project/day/{day}","hazard-threshold",dist="exp-quantized.v1"))
        return (-int(p.active),-p.fatigue,tie,u,risk)
    def allocate(self,day):
        self.stock+=self.n//2;self.supplied+=self.n//2
        # Distinct immutable proposal reads; commit sequential by semantic policy.
        rows=list(self.pool.map(lambda u:self.prepare(u,day),self.ids)) if self.pool else [self.prepare(u,day) for u in self.ids]
        self.count["proposal_eval"]+=len(rows);self.count["rng_calls"]+=2*len(rows)
        if self.extra:
            for u in self.ids:bits(self.rng,address(self.seed,u,"independent",f"day/{day}","unused"))
        for _,_,_,u,risk in sorted(rows):
            p=self.people[u]; grant=self.stock>0
            if grant:
                assert p.position=="home"
                self.stock-=1;self.allocated+=1;p.granted+=1;p.position="transit"
                self.emit(2,"grant",u,day)
                self.push(self.t+73,3,"arrival",u,day)
            else:self.emit(2,"refusal",u,day)
            wait,target=hazard_wait(risk,90 if grant else 180)
            if self.t+wait<(day+1)*DAY:
                self.push(self.t+wait,5,"discovery",u,day)
        self.assert_balance()
    def assert_balance(self):
        assert self.stock>=0 and self.supplied==self.stock+self.allocated
        assert self.allocated>=self.delivered>=self.used>=0
    def run(self):
        grid=0 if self.step else self.end
        while self.t<self.end:
            t=min(grid,self.heap[0][0] if self.heap else self.end,self.end)
            self.t=t;self.count["scheduler_round"]+=1
            events=[]
            while self.heap and self.heap[0][0]==t:events.append(self.pop())
            # At every fixed grid or deadline, full population is updated. Hybrid touches only relevant subjects.
            global_due=any(e[2] in ("work","rest","allocate") for e in events)
            if self.step or global_due or t==self.end: touched=set(self.people)
            else:touched={u for _,_,k,u,d in events if k!="root" or self.people[u].gen==d}
            for u in sorted(touched):
                p=self.people[u];self.advance(p,t)
                switched=self.guard(p,0)
                if self.step is None and switched:self.root(p,t)
            for _,phase,kind,u,d in events:
                if kind=="root":
                    p=self.people[u]
                    if p.gen==d: self.root(p,t)
                    else:self.count["stale_root"]+=1
                elif kind in ("work","rest"):
                    for p in self.people.values():
                        p.rate=54 if kind=="work" else -90
                        if self.step is None:self.root(p,t)
                    self.emit(1,kind,"",d)
                    if t+DAY<self.end:self.push(t+DAY,1,kind,"",d+1)
                elif kind=="allocate":
                    self.allocate(d)
                    if t+DAY<self.end:self.push(t+DAY,2,kind,"",d+1)
                elif kind=="arrival":
                    p=self.people[u];assert p.position=="transit"
                    p.position="clinic";p.arrivals+=1;self.delivered+=1
                    self.emit(3,kind,u,d)
                    self.push(t+37,4,"effect",u,d)
                elif kind=="effect":
                    p=self.people[u];assert p.position=="clinic"
                    p.position="home";p.effects+=1;self.used+=1
                    p.fatigue=max(0,p.fatigue-7200)
                    self.emit(4,kind,u,d)
                    self.guard(p,4)
                    if self.step is None:self.root(p,t)
                elif kind=="discovery":
                    self.people[u].discoveries+=1;self.emit(5,kind,u,d)
                else:raise AssertionError(kind)
            self.assert_balance();self.flush()
            if self.step and t==grid:grid+=self.step
        if self.pool:self.pool.shutdown()
        # Pending roots are scheduler caches; committed physical state excludes cache generation and names.
        state=[{k:v for k,v in asdict(self.people[u]).items() if k not in ("gen","last")} for u in sorted(self.people)]
        pending=[e for e in sorted(self.heap) if e[2]!="root"]
        return {"trace_hash":self.hash.hexdigest(),"state_hash":digest([state,self.stock,self.supplied,self.allocated,self.delivered,self.used,pending]),
                "counts":dict(self.count),"trace_bytes":self.trace_bytes,
                "balances":{"stock":self.stock,"supplied":self.supplied,"allocated":self.allocated,"transit":self.allocated-self.delivered,"delivered":self.delivered,"in_clinic":self.delivered-self.used,"used":self.used},
                "state":state,"pending":pending,"trace":self.trace}
def run_one(args):
    cpu0=time.process_time();wall0=time.perf_counter()
    m=Model(args.n,args.days,args.seed,args.engine,args.rng,args.workers,args.permute,args.rename,args.extra,args.trace)
    r=m.run(); cpu=time.process_time()-cpu0;wall=time.perf_counter()-wall0
    r.update(cpu_s=cpu,wall_s=wall,peak_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        cpu_per_365d=cpu*365/args.days,n=args.n,days=args.days,seed=args.seed,engine=args.engine,rng=args.rng,workers=args.workers)
    print(json.dumps(r,separators=(",",":"),allow_nan=False))
if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--n",type=int,default=16);p.add_argument("--days",type=int,default=7);p.add_argument("--seed",type=int,default=17)
    p.add_argument("--engine",choices=["fine","batch15","batch60","hybrid"],default="hybrid");p.add_argument("--rng",choices=["sha256","blake2b","philox","threefry"],default="sha256")
    p.add_argument("--workers",type=int,default=1)
    for k in ["permute","rename","extra","trace"]:p.add_argument("--"+k,action="store_true")
    run_one(p.parse_args())
