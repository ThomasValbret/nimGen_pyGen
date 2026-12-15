function runAlgorithms(){
const rows=[],checks=[],raw={};
const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);const check=(id,pass,detail)=>checks.push({id,pass:!!pass,detail});
function measure(id,candidate,fn){let ts=[],r;for(let i=0;i<3;i++){let t=Date.now();r=fn();ts.push(Date.now()-t)}rows.push({id,candidate,wall_ms_samples:ts,wall_ms_median:[...ts].sort((a,b)=>a-b)[1],evaluations:r.evaluations??null,events:r.event_count??null});return r}
const mask=(1n<<64n)-1n;function mix64(x){x=(x+0x9e3779b97f4a7c15n)&mask;x=((x^(x>>30n))*0xbf58476d1ce4e5b9n)&mask;x=((x^(x>>27n))*0x94d049bb133111ebn)&mask;return x^(x>>31n)}
function uniform(domain,trial,role,index){if(domain<0||domain>255||trial<0||trial>=2**20||role<0||role>255||index<0||index>=2**28)throw Error("test address bounds");let x=(BigInt(domain)<<56n)|(BigInt(trial)<<36n)|(BigInt(role)<<28n)|BigInt(index);let v=Number(mix64(x^1379n)>>11n);return v===0?1/2**53:v/2**53}
const mean=a=>a.reduce((s,x)=>s+x,0)/a.length;
// A01, identical coupled ODE, sample x and y hourly
const analytic=t=>[5/(5-.05)*(Math.exp(-.05*t)-Math.exp(-5*t)),Math.exp(-.05*t)];
const reference=Array.from({length:49},(_,t)=>analytic(t));
function ode(mode,h){let x=0,y=1,samples=[[x,y]],evaluations=0;if(mode==="equilibrium"){samples=reference.map(r=>[r[1],r[1]]);evaluations=49}
else{let n=Math.round(1/h);for(let hour=1;hour<=48;hour++){for(let j=0;j<n;j++){if(mode==="euler"){let dx=5*(y-x),dy=-.05*y;x+=h*dx;y+=h*dy;evaluations+=2}else{x=y+(x-y)*Math.exp(-5*h);y*=Math.exp(-.05*h);evaluations+=2}}samples.push([x,y])}}let xe=samples.map((r,i)=>Math.abs(r[0]-reference[i][0])),ye=samples.map((r,i)=>Math.abs(r[1]-reference[i][1]));return {evaluations,samples,max_x_error:Math.max(...xe),max_y_error:Math.max(...ye),rmse_x:Math.sqrt(mean(xe.map(e=>e*e))),initial_error:xe[0]}}
raw.A01={reference,candidates:[["euler",.01],["euler",.05],["euler",.25],["multirate",.25],["multirate",1],["equilibrium",1]].map(([m,h])=>({mode:m,step:h,...measure("A01",m+"_"+h,()=>ode(m,h))}))};
check("A01_euler_convergence",raw.A01.candidates[0].max_x_error<raw.A01.candidates[2].max_x_error,"same ODE and sample grid");check("A01_equilibrium_initial",raw.A01.candidates[5].initial_error===1,"equilibrium misses transient by construction");
// A02 immigration-death CTMC. Distribution is analytically Poisson.
const mu=4*(1-Math.exp(-4)),poisson=[];poisson[0]=Math.exp(-mu);for(let k=1;k<40;k++)poisson[k]=poisson[k-1]*mu/k;
function ssa(mode,dt,domain){let hist=Array(40).fill(0),evaluations=0,event_count=0;let ns=5000,neg=0,sum=0,sq=0;for(let i=0;i<ns;i++){let n=0,t=0,k=0;let draws=[0,0,0,0];const u=r=>uniform(domain,i,r,draws[r]++);const exp=r=>-Math.log(u(r));
if(mode==="direct"){while(t<8){let rate=2+.5*n;let wait=exp(0)/rate;evaluations++;if(t+wait>8)break;t+=wait;if(u(1)*rate<2)n++;else n--;event_count++;}}
else if(mode==="next"){let hb=exp(0),hd=exp(1);while(t<8){let a=2,b=.5*n;let tb=hb/a,td=b?hd/b:Infinity,wait=Math.min(tb,td);evaluations+=2;if(t+wait>8)break;t+=wait;hb=Math.max(0,hb-a*wait);hd=Math.max(0,hd-b*wait);if(tb<=td){n++;hb=exp(0)}else{n--;hd=exp(1)}event_count++}}
else{let steps=Math.round(8/dt);for(let j=0;j<steps;j++){let births=0,p=1,L=Math.exp(-2*dt);do{p*=u(0);births++}while(p>L);births--;let deaths=0,prob=1-Math.exp(-.5*dt);for(let z=0;z<n;z++)if(u(1)<prob)deaths++;n+=births-deaths;evaluations++;event_count+=births+deaths}}
if(n<0)neg++;if(n>=hist.length)throw Error("tail");hist[n]++;sum+=n;sq+=n*n}
return {n:ns,evaluations,event_count,negative:neg,mean:sum/ns,variance:sq/ns-(sum/ns)**2,histogram:hist,tv:.5*(hist.reduce((s,c,k)=>s+Math.abs(c/ns-poisson[k]),0)+Math.max(0,1-poisson.reduce((a,b)=>a+b,0)))}}
raw.A02={theoretical_mean:mu,theoretical_variance:mu,poisson,candidates:[["direct",0,10],["next",0,11],["tau",1,12],["tau",.25,13],["tau",.125,14]].map(([m,dt,d])=>({mode:m,dt,...measure("A02",m+"_"+dt,()=>ssa(m,dt,d))}))};
check("A02_nonnegative",raw.A02.candidates.every(x=>x.negative===0),"5000 paths per profile"); // distribution comparison is descriptive, not a threshold PASS.
// A03, same exponential hazard thresholds, calendar active age pause.
function ageToCalendar(a){return a<=3?a:a+5}
function semi(mode){let times=[],evaluations=0,resetChanges=0,checkpointMismatch=0,pausedEvents=0;for(let i=0;i<2000;i++){let E=-Math.log(uniform(30,i,0,0)),active=10*Math.sqrt(E),exact=ageToCalendar(active),t;if(mode==="analytic"){t=exact;evaluations++}else if(mode==="tick"){let age=0,H=0;while(H<E){age+=.25;H=(age/10)**2;evaluations++}t=ageToCalendar(age)}else{if(active>3){let cp=JSON.parse(JSON.stringify({occurrence:i,age:3,H:.09,E,residual:E-.09,paused:true}));let target=10*Math.sqrt(cp.E);t=ageToCalendar(target);if(t!==exact)checkpointMismatch++;let reset=8+10*Math.sqrt(cp.residual);if(reset!==t)resetChanges++}else t=exact;evaluations++}if(t>3&&t<8)pausedEvents++;times.push(t)}return {evaluations,event_count:times.length,times,mean:mean(times),checkpointMismatch,resetChanges,pausedEvents}}
let s0=measure("A03","analytic",()=>semi("analytic")),s1=measure("A03","tick_0.25",()=>semi("tick")),s2=measure("A03","resume",()=>semi("resume"));
raw.A03={reference:s0,tick:s1,resume:s2,max_delay:Math.max(...s1.times.map((t,i)=>t-s0.times[i])),max_abs_delay:Math.max(...s1.times.map((t,i)=>Math.abs(t-s0.times[i])))};
check("A03_checkpoint",eq(s0.times,s2.times)&&s2.checkpointMismatch===0,"serialized hazard and active age");check("A03_pause",s0.pausedEvents===0&&s1.pausedEvents===0&&s2.pausedEvents===0,"no crossing while inactive");check("A03_reset_negative",s2.resetChanges>0,"resetting active age changes the same occurrence");
// A04 exact, dynamically generated events with per-lot identity. Same event semantics across schedulers.
function compareEvent(a,b){return a.t-b.t||a.phase-b.phase||(a.id<b.id?-1:a.id>b.id?1:0)}
function createInitial(reverse=false,duplicate=false){let pending=[{id:"outage",t:10,phase:0,kind:"outage",parent:null},{id:"repair",t:14,phase:0,kind:"repair",parent:"outage"}];let lots=Array.from({length:20},(_,i)=>({id:i,status:"warehouse",qty:5}));for(let i=0;i<20;i++)pending.push({id:"d:"+i,t:2*i,phase:1,kind:"dispatch",lot:i,parent:null});if(duplicate)pending.push({id:"dup:0",t:5,phase:2,kind:"arrival",lot:0,parent:"d:0"});if(reverse)pending.reverse();return {state:{lots,routeOpen:true,treasury:1000,provider:0},journal:[],refusals:[],pending,cursor:0}}
function simulate(method,opt={},cp=null,stop=72){let z=cp?JSON.parse(JSON.stringify(cp)):createInitial(opt.reverse,opt.duplicate),q=z.pending;let evaluated=0,seen=new Set(z.journal.map(x=>x.id));const S=z.state;function push(e){if(method!=="heap"){q.push(e);return}q.push(e);let i=q.length-1;while(i>0){let p=(i-1)>>1;if(compareEvent(q[p],q[i])<=0)break;[q[p],q[i]]=[q[i],q[p]];i=p}}
function pop(){if(method==="sorted"){q.sort(compareEvent);return q.shift()}let a=q[0],last=q.pop();if(q.length){q[0]=last;let i=0;while(true){let a=i*2+1,b=a+1,j=i;if(a<q.length&&compareEvent(q[a],q[j])<0)j=a;if(b<q.length&&compareEvent(q[b],q[j])<0)j=b;if(j===i)break;[q[i],q[j]]=[q[j],q[i]];i=j}}return a}
if(method==="heap"){let copy=q;q=[];for(const e of copy)push(e)}
function commit(e){if(opt.observe)JSON.stringify(S);let lot=e.lot===undefined?null:S.lots[e.lot];const refuse=reason=>z.refusals.push({id:e.id,reason});if(e.parent&&!seen.has(e.parent))return refuse("missing parent");if(seen.has(e.id))return refuse("duplicate event");let child=null;
if(e.kind==="outage")S.routeOpen=false;else if(e.kind==="repair")S.routeOpen=true;
else if(e.kind==="dispatch"){if(lot.status!=="warehouse"||(opt.intervene&&lot.id===0))return refuse("dispatch denied");lot.status="transit";child={id:"a:"+lot.id+":0",t:e.t+2,phase:2,kind:"arrival",lot:lot.id,parent:e.id,attempt:0}}
else if(e.kind==="arrival"){if(lot.status!=="transit")return refuse("lot not in transit");if(!S.routeOpen){child={id:"a:"+lot.id+":"+((e.attempt??0)+1),t:14,phase:2,kind:"arrival",lot:lot.id,parent:e.id,attempt:(e.attempt??0)+1}}else{lot.status="clinic";child={id:"c:"+lot.id,t:e.t+1,phase:3,kind:"care",lot:lot.id,parent:e.id}}}
else if(e.kind==="care"){if(lot.status!=="clinic"||S.treasury<10)return refuse("precondition");lot.status="used";S.treasury-=10;S.provider+=10}
seen.add(e.id);z.journal.push({id:e.id,t:e.t,phase:e.phase,parent:e.parent,kind:e.kind,lot:e.lot??null});if(child){if(compareEvent(e,child)>=0)throw Error("causality");push(child)}
if(S.lots.reduce((a,l)=>a+l.qty,0)!==100||new Set(S.lots.map(l=>l.id)).size!==20||S.treasury+S.provider!==1000)throw Error("balance");
}
if(method==="tick"){for(let t=z.cursor;t<=stop;t++){evaluated++;while(true){let batch=q.filter(e=>e.t===t).sort(compareEvent);if(!batch.length)break;let e=batch[0];q.splice(q.indexOf(e),1);commit(e)}}}
else{while(q.length){if(method==="sorted")q.sort(compareEvent);if(q[0].t>stop)break;evaluated++;commit(pop())}}
z.pending=[...q].sort(compareEvent);z.cursor=stop+1;return {...z,evaluations:evaluated,event_count:z.journal.length}}
let base=measure("A04","sorted",()=>simulate("sorted")),heap=measure("A04","heap",()=>simulate("heap")),tick=measure("A04","tick",()=>simulate("tick")),rev=simulate("heap",{reverse:true}),obs=simulate("heap",{observe:true}),cp=simulate("heap",{},null,20),resume=simulate("sorted",{},cp),inter=simulate("heap",{intervene:true}),dup=simulate("heap",{duplicate:true});const proj=r=>[r.state,r.journal,r.pending];
raw.A04={base,heap,tick,reverse:rev,observation:obs,checkpoint:cp,resume,intervention:inter,duplicate:dup};
check("A04_three_backends",eq(proj(base),proj(heap))&&eq(proj(base),proj(tick)),"same committed trace and per-lot state");check("A04_permutation",eq(proj(base),proj(rev)),"insertion order");check("A04_observe",eq(proj(base),proj(obs)),"passive read");check("A04_checkpoint",eq(proj(base),proj(resume)),"heap to sorted resume");check("A04_intervene",inter.state.lots.filter(l=>l.status==="used").length===19&&base.state.lots.filter(l=>l.status==="used").length===20,"one dispatch denied, consequences attributed by lot");check("A04_duplicate",eq(proj(base),proj(dup))&&dup.refusals.some(e=>e.id==="dup:0"),"duplicate arrival cannot transfer again");
let order=new Map(base.journal.map((e,i)=>[e.id,i]));check("A04_parent_order",base.journal.every(e=>!e.parent||order.get(e.parent)<order.get(e.id)),"parent precedes committed child");
// A05 progress guard and stale proposal, explicit negative fixtures.
let t=0,dt=1,n=0,guard=false;while(n<1000){if(dt<1e-12||t+dt===t){guard=true;break}t+=dt;dt/=2;n++}
let state={version:2,stock:10};let proposal={read_version:1,delta:-3};let before=JSON.stringify(state);let rejected=proposal.read_version!==state.version;if(!rejected){state.stock+=proposal.delta;state.version++}
raw.A05={zeno:{n,t,dt,guard},stale:{proposal,state,rejected,no_mutation:before===JSON.stringify(state)}};
check("A05_Zeno",guard,"explicit nonprogress rejection");check("A05_stale",rejected&&raw.A05.stale.no_mutation,"stale proposal rejected before mutation");
return {raw,rows,checks,scope:"Synthetic A01-A05; separate from original research. V8 wall timings, not CPU/RSS; no ratified error threshold."}
}
console.log(JSON.stringify(runAlgorithms(),null,2));
