function cosim(){
 const results=[],checks=[],crossing=Math.log(8/3)/1.25,ck=(id,p,detail)=>checks.push({id,pass:!!p,detail});
 function trial(s,h){const F0=s.x-s.y/4;let z=0;for(let i=1;i<=512;i++){
  // two independent endpoint maps consume identical signed transfer proposal; no mutation
  const xa=s.x-z,yb=s.y+z;const next=h*(F0+xa-yb/4)/2,res=z-next;
  if(!Number.isFinite(res)||Math.abs(z)>1e100)return {status:"divergence",iterations:i,residual:null};
  if(Math.abs(res)<=1e-12){if(xa<0||yb<0)return {status:"out_of_domain",iterations:i,residual:Math.abs(res)};return {status:"converged",iterations:i,residual:Math.abs(res),z,x:xa,y:yb}}
  z=next;
 }return {status:"budget_exhausted",iterations:512,residual:null}}
 function simulate(step,eventAware){let s={t:0,x:10,y:0,journal:[]},calls=0,iterations=0,stagedNoMutation=true,localizations=0,maxMass=0,maxResidual=0;let event=null;
  function stage(h){const old=JSON.stringify(s),r=trial(s,h);calls++;iterations+=r.iterations;stagedNoMutation&&=old===JSON.stringify(s);if(r.status!=="converged")throw Error("unexpected step failure");maxResidual=Math.max(maxResidual,r.residual);return r;}
  while(s.t<8&&event===null){let h=Math.min(step,8-s.t),p=stage(h);if(eventAware&&p.x<=5){let lo=0,hi=h;for(let i=0;i<60&&hi-lo>1e-12;i++){let mid=(lo+hi)/2,q=stage(mid);localizations++;if(q.x<=5)hi=mid;else lo=mid;}h=hi;p=stage(h);}
  const before=[s.x,s.y];s={t:s.t+h,x:p.x,y:p.y,journal:[...s.journal,{time:s.t+h,transfer:p.z,before,after:[p.x,p.y]}]};maxMass=Math.max(maxMass,Math.abs(s.x+s.y-10));if(s.x<=5)event=s.t;
  }
  return {step,eventAware,event,event_error:Math.abs(event-crossing),final:[s.x,s.y],threshold_state_error:Math.abs(s.x-5),mass_residual:maxMass,max_coupling_residual:maxResidual,calls,iterations,localizations,commits:s.journal.length,stagedNoMutation,journal:s.journal}
 }
 for(const dt of [.5,.25,.125,.0625])for(const ea of [false,true])results.push(simulate(dt,ea));
 const initial={t:0,x:10,y:0,journal:[]},before=JSON.stringify(initial),bad=trial(initial,4),noMutation=before===JSON.stringify(initial);
 const early=results.filter(x=>x.eventAware);
 ck("C07_paired_transfer",results.every(x=>x.mass_residual<1e-10),"shared transfer, floating fixture precision");
 ck("C07_stage_isolation",results.every(x=>x.stagedNoMutation),"snapshot unchanged across all speculative evaluations");
 ck("C07_threshold",early.every(x=>x.threshold_state_error<=1e-8),"event-localized commit at threshold");
 ck("C07_refinement",early.at(-1).event_error<early[0].event_error,"refinement approaches analytic oracle; not exact time equality");
 ck("C07_reject_step",bad.status!=="converged"&&noMutation,"divergent macrostep rejected without mutation");
 return {analytic_crossing:crossing,results,negative:{step:4,...bad,noMutation},checks,scope:"Two partition endpoint maps with iterated shared flux; not arbitrary FMUs. Fixture tolerances only. No CPU benchmark."}
}
console.log(JSON.stringify(cosim(),null,2));
