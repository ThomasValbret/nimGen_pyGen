function guardProbe(){
const checks=[],raw={};const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);const ck=(id,p,detail)=>checks.push({id,pass:!!p,detail});
const candidates=[
 {id:"unique",rank:2,size:2,consistent:true,converged:true,residual:0,version:3,value:[6,2],expect:"accepted"},
 {id:"nonunique_zero_residual",rank:1,size:2,consistent:true,converged:true,residual:0,version:3,value:[0,0],expect:"refused"},
 {id:"inconsistent",rank:1,size:2,consistent:false,converged:false,residual:1,version:3,value:[0,0],expect:"refused"},
 {id:"nonconverged",rank:2,size:2,consistent:true,converged:false,residual:1,version:3,value:[1,1],expect:"refused"},
 {id:"stale",rank:2,size:2,consistent:true,converged:true,residual:0,version:2,value:[6,2],expect:"refused"},
 {id:"out_of_domain",rank:2,size:2,consistent:true,converged:true,residual:0,version:3,value:[-1,-1],expect:"refused"}];
 function attempt(s,p){let reasons=[];if(p.version!==s.version)reasons.push("stale");if(!p.consistent||p.rank!==p.size)reasons.push("no_unique_solution");if(!p.converged||!Number.isFinite(p.residual)||p.residual>1e-10)reasons.push("nonconvergence");if(p.value.length!==2||p.value.some(x=>!Number.isFinite(x)||x<0||x>10))reasons.push("domain");if(reasons.length)return {status:"refused",reasons};s.value=p.value.slice();s.version++;s.journal.push({value:s.value.slice(),version:s.version});return {status:"accepted",reasons:[]}}
 raw.solver=candidates.map(p=>{const s={value:[10,0],version:3,journal:[]},before=JSON.stringify(s),r=attempt(s,p);return {id:p.id,expected:p.expect,status:r.status,reasons:r.reasons,no_mutation:before===JSON.stringify(s),state:s,pass:r.status===p.expect&&(p.expect==="accepted"?s.version===4&&s.journal.length===1:before===JSON.stringify(s))}});
 for(let a of raw.solver)ck("C05_"+a.id,a.pass,"fixture-level transaction and residual guards; no real authority inferred");
 const cmp=(a,b)=>a.t-b.t||a.id-b.id;
 const events=Array.from({length:200},(_,i)=>({id:i,t:(i*17)%53,from:i%3,to:(i+1+(i%2))%3,qty:1+(i*29)%31})).map(e=>({...e,to:e.to===e.from?(e.from+1)%3:e.to}));
 function apply(s,e){let old=s.slice(),ok=s[e.from]>=e.qty;if(ok){s=s.slice();s[e.from]-=e.qty;s[e.to]+=e.qty}if(s.reduce((a,b)=>a+b,0)!==300||s.some(v=>v<0))throw Error("conservation");return {s,entry:{id:e.id,t:e.t,accepted:ok,before:old,after:s.slice()}}}
 function create(){let pending=[],states=[[100,100,100]],trace=[],publicTrace=[],sealed=false,rollbacks=0,reexecutions=0,evaluations=0,seen=new Set();return {
  inspect(){return {pending:pending.map(x=>({...x})),states:states.map(x=>x.slice()),trace:JSON.parse(JSON.stringify(trace)),publicTrace:JSON.parse(JSON.stringify(publicTrace)),sealed,rollbacks,reexecutions,evaluations}},
  receive(e){if(sealed)return "refused_sealed";if(seen.has(e.id))return "refused_duplicate";if(!Number.isInteger(e.id)||!Number.isInteger(e.t)||e.qty<1)return "refused_input";seen.add(e.id);let i=pending.findIndex(x=>cmp(e,x)<0);if(i<0)i=pending.length;if(i<pending.length){rollbacks++;reexecutions+=pending.length-i}pending.splice(i,0,{...e});states.length=i+1;trace.length=i;for(let j=i;j<pending.length;j++){let z=apply(states[j],pending[j]);states.push(z.s);trace.push(z.entry);evaluations++}return "staged";},
  seal(){if(sealed)return "refused_sealed";if(pending.length!==200)return "refused_incomplete";sealed=true;publicTrace=trace.slice();return "committed"}
 }}
 let oracle=[];let s=[100,100,100];for(let e of [...events].sort(cmp)){let z=apply(s,e);s=z.s;oracle.push(z.entry)}
 function shuffle(seed){let a=events.slice(),r=seed;for(let i=a.length-1;i>0;i--){r=(Math.imul(r,1664525)+1013904223)>>>0;let j=r%(i+1);[a[i],a[j]]=[a[j],a[i]]}return a}
 raw.rollback=Array.from({length:20},(_,i)=>{let c=create(),a=shuffle(i+1);let before=c.inspect(),early=c.seal(),earlyUnchanged=eq(before,c.inspect());c.receive(a[0]);let d0=c.inspect(),duplicate=c.receive(a[0]),dupUnchanged=eq(d0,c.inspect());let noEarly=true;for(let e of a.slice(1)){if(c.receive(e)!=="staged")throw Error("unexpected input rejection");if(c.inspect().publicTrace.length)noEarly=false}let seal=c.seal(),final=c.inspect();let late=c.receive({id:9000,t:-1,from:0,to:1,qty:1}),lateUnchanged=eq(final,c.inspect());return {seed:i+1,early,earlyUnchanged,duplicate,dupUnchanged,noEarly,seal,late,lateUnchanged,traceEqual:eq(final.publicTrace,oracle),stateEqual:eq(final.states.at(-1),s),rollbacks:final.rollbacks,reexecutions:final.reexecutions}});
 ck("C06_complete_batch",raw.rollback.every(x=>x.early==="refused_incomplete"&&x.earlyUnchanged&&x.seal==="committed"),"actual seal API");
 ck("C06_duplicate",raw.rollback.every(x=>x.duplicate==="refused_duplicate"&&x.dupUnchanged),"actual duplicate input");
 ck("C06_late",raw.rollback.every(x=>x.late==="refused_sealed"&&x.lateUnchanged),"actual receive after seal, compare all state");
 ck("C06_no_publication",raw.rollback.every(x=>x.noEarly),"public journal empty until seal");
 ck("C06_trace",raw.rollback.every(x=>x.traceEqual&&x.stateEqual),"exact sorted oracle, all 20 permutations");
 return {checks,raw,scope:"C05 synthetic commit guard; C06 single-host coordinator with complete sealed batch, not distributed Time Warp or GVT. Supersedes only the weak C04 late-rejection witness."}
}
console.log(JSON.stringify(guardProbe(),null,2));
