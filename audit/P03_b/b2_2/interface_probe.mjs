import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
function probe(contracts){
 const clone=x=>JSON.parse(JSON.stringify(x));
 const norm=x=>x===null||typeof x!=="object"?x:Array.isArray(x)?x.map(norm):Object.fromEntries(Object.keys(x).sort().map(k=>[k,norm(x[k])]));
 const equal=(a,b)=>JSON.stringify(norm(a))===JSON.stringify(norm(b));
 function structural(s,v,path="$"){
  if(s.enum&&!s.enum.includes(v))return [path+":enum"];
  if(s.type==="object"&&(v===null||typeof v!=="object"||Array.isArray(v)))return [path+":object"];
  if(s.type==="array"&&!Array.isArray(v))return [path+":array"];
  if(s.type==="string"&&typeof v!=="string")return [path+":string"];
  if(s.type==="boolean"&&typeof v!=="boolean")return [path+":boolean"];
  const e=[];if(s.minLength!==undefined&&typeof v==="string"&&v.length<s.minLength)e.push(path+":minLength");
  if(s.pattern&&typeof v==="string"&&!new RegExp(s.pattern).test(v))e.push(path+":pattern");
  if(s.type==="object"){for(const k of s.required??[])if(!Object.hasOwn(v,k))e.push(path+"."+k+":required");for(const [k,x] of Object.entries(v))if(s.properties?.[k])e.push(...structural(s.properties[k],x,path+"."+k));else if(s.additionalProperties===false)e.push(path+"."+k+":additional");}
  if(s.type==="array")for(const [i,x] of v.entries())if(s.items)e.push(...structural(s.items,x,path+"["+i+"]"));return e;
 }
 const handoff=contracts["contracts/resolution_handoff_b.json"].schemas, kernel=contracts["contracts/kernel_execution_b.json"].schemas,time=contracts["contracts/time_contract_b.json"].schemas,replay=contracts["contracts/replay_contract_b.json"].schemas,rng=contracts["contracts/rng_contract_b.json"].schemas;
 const bare=x=>{const y=clone(x);delete y.$schema;return y};
 const copies=[
 ["event root",time.event,replay.event],
 ["snapshot root",handoff.snapshot,replay.snapshot],
 ["checkpoint snapshot",handoff.snapshot,replay.checkpoint.properties.snapshot],
 ["checkpoint hazard",handoff.hazard,replay.checkpoint.properties.snapshot.properties.hazards.items],
 ["kernel proposal event",time.event,kernel.kernelResult.properties.proposed_events.items],
 ["kernel rng address",rng.address,kernel.kernelRequest.properties.rng_addresses.items],
 ["checkpoint rng profile",rng.rngProfile,replay.checkpoint.properties.rng_profile],
 ["checkpoint numeric profile",kernel.numeric,replay.checkpoint.properties.numeric_profiles.items]
 ].map(([name,a,b])=>({name,pass:equal(bare(a),bare(b))}));
 const m=contracts["g2_bindings_b.json"].find(x=>x.id==="B03").mechanisms.find(x=>x.family==="M01");
 const [p1,p2]=m.writes;
 const stamp={tick:"20",microstep:"0",phase:"commit"};
 const mkPort=(schema,key,value)=>({schema_uid:schema,instance_uid:"fixture:"+key,authority_key:key,unit_uid:"fixture:unit",version:"1",value,status:"fact"});
 const mkBinding=k=>({authority_key:k,owner_uid:"fixture:owner",valid_from_tick:"0",valid_until_tick:"100",version:"1",source_uid:"fixture:synthetic-authority"});
 const address={protocol_uid:"fixture:protocol",world_uid:"fixture:world",mechanism_uid:m.uid,mechanism_revision:"fixture:1",subjects:[{role_uid:"fixture:actor",entity_uid:"fixture:person"}],occurrence_uid:"fixture:occurrence",usage_uid:"fixture:hazard",draw_index:"0",distribution_uid:"fixture:integer-hazard",distribution_revision:"1",rejection_attempt:"0"};
 const event={event_uid:"fixture:event",mechanism_uid:m.uid,mechanism_revision:"fixture:1",occurrence_uid:"fixture:occurrence",due_tick:"25",created_at:stamp,parents:["fixture:commit"],owner_uid:"fixture:owner",authority_key:"fixture:source",read_versions:[{key:"fixture:source",version:"1"}],conflict_policy_uid:"fixture:policy",kind:"fixture:transfer",payload:{},state:"planned"};
 const hazard={process_uid:"fixture:process",occurrence_uid:"fixture:occurrence",threshold:"9",integrated_hazard:"4",residual:"5",numeric_profile_uid:"fixture:integer",last_tick:"20",rate_law_revision:"1",paused:true,rng_address:address,active_age_ticks:"3"};
 const snapshot={world_uid:"fixture:world",protocol_uid:"fixture:protocol",now:stamp,calendar_profile_uid:"fixture:calendar",representation_uid:"fixture:detail",resolution_policy_uid:"fixture:policy",anchored_uids:["fixture:person"],authority_keys:["fixture:source","fixture:dest"],state_ports:[mkPort(p1,"fixture:source","100"),mkPort(p2,"fixture:dest","0")],commit_ids:["fixture:commit"],pending_events:[event],hazards:[hazard],residuals:[],ledger_head:"fixture:ledger",authority_bindings:[mkBinding("fixture:source"),mkBinding("fixture:dest")]};
 const result={status:"proposed",deltas:[{authority_key:"fixture:source",expected_version:"1",unit_uid:"fixture:unit",quantity:"-5"},{authority_key:"fixture:dest",expected_version:"1",unit_uid:"fixture:unit",quantity:"5"}],proposed_events:[],threshold_ticks:[],invalidate_keys:[],read_versions:[{key:"fixture:source",version:"1"}],rng_used:[],error_report:{},state_updates:[]};
 const fixture={snapshot,result,handoff:clone(snapshot)};
 fixture.handoff.representation_uid="fixture:aggregate";
 function verify(f){
  const s=f.snapshot,r=f.result,h=f.handoff;const errors=[...structural(handoff.snapshot,s,"snapshot"),...structural(kernel.kernelResult,r,"result"),...structural(handoff.snapshot,h,"handoff")];if(errors.length)return errors;
  const t=BigInt(s.now.tick),allowed=new Set(m.writes),port=new Map(s.state_ports.map(x=>[x.authority_key,x])),byKey=new Map();
  for(const a of s.authority_bindings){if(BigInt(a.valid_from_tick)>=BigInt(a.valid_until_tick))errors.push("authority_interval");if(!byKey.has(a.authority_key))byKey.set(a.authority_key,[]);byKey.get(a.authority_key).push(a);}
  for(const [key,ls] of byKey){const sorted=[...ls].sort((a,b)=>BigInt(a.valid_from_tick)<BigInt(b.valid_from_tick)?-1:BigInt(a.valid_from_tick)>BigInt(b.valid_from_tick)?1:0);for(let i=1;i<sorted.length;i++)if(BigInt(sorted[i].valid_from_tick)<BigInt(sorted[i-1].valid_until_tick))errors.push("authority_overlap:"+key);}
  const active=(key,date)=>(byKey.get(key)??[]).filter(a=>BigInt(a.valid_from_tick)<=date&&date<BigInt(a.valid_until_tick));
  for(const p of s.state_ports){if(!allowed.has(p.schema_uid))errors.push("unknown_port");if(active(p.authority_key,t).length!==1)errors.push("authority_count");}
  const seen=new Set(s.commit_ids);
  for(const e of [...s.pending_events,...r.proposed_events]){if(seen.has(e.event_uid))errors.push("duplicate_event");seen.add(e.event_uid);if(BigInt(e.due_tick)<t||BigInt(e.due_tick)<BigInt(e.created_at.tick))errors.push("past_due");if(e.parents.some(p=>!s.commit_ids.includes(p)))errors.push("missing_committed_parent_fixture");if(active(e.authority_key,BigInt(e.due_tick)).every(a=>a.owner_uid!==e.owner_uid))errors.push("owner_mismatch");}
  for(const z of s.hazards){if(BigInt(z.threshold)-BigInt(z.integrated_hazard)!==BigInt(z.residual)||BigInt(z.residual)<0n)errors.push("hazard_residual");}
  if(r.status==="refused"&&(r.deltas.length||r.state_updates.length||r.proposed_events.length))errors.push("refusal_writes");
  let sum=0n;for(const d of r.deltas){const p=port.get(d.authority_key);if(!p||p.version!==d.expected_version)errors.push("stale_write");if(p?.unit_uid!==d.unit_uid)errors.push("unit_mismatch");sum+=BigInt(d.quantity);}if(sum!==0n)errors.push("balance_fixture");
  if(!equal(s.hazards,h.hazards)||!equal(s.pending_events,h.pending_events)||!equal(s.commit_ids,h.commit_ids)||!equal(s.anchored_uids,h.anchored_uids))errors.push("handoff_lost_commitment_or_process_state");
  return errors;
 }
 const mutations=[
 ["valid",x=>{},"accept"],
 ["overlap authority",x=>x.snapshot.authority_bindings.push({...x.snapshot.authority_bindings[0],owner_uid:"fixture:other"}),"reject"],
 ["owner mismatch",x=>x.snapshot.pending_events[0].owner_uid="fixture:other","reject"],
 ["stale write",x=>x.result.deltas[0].expected_version="0","reject"],
 ["missing parent",x=>x.snapshot.pending_events[0].parents=["fixture:missing"],"reject"],
 ["duplicate event UID",x=>x.snapshot.pending_events.push(clone(x.snapshot.pending_events[0])),"reject"],
 ["past due",x=>x.snapshot.pending_events[0].due_tick="19","reject"],
 ["hazard residual mismatch",x=>x.snapshot.hazards[0].residual="6","reject"],
 ["hazard age missing",x=>delete x.snapshot.hazards[0].active_age_ticks,"reject"],
 ["read/write unit mismatch",x=>x.result.deltas[0].unit_uid="fixture:other-unit","reject"],
 ["unknown port UID",x=>x.snapshot.state_ports[0].schema_uid="fixture:unknown","reject"],
 ["refusal writes",x=>x.result.status="refused","reject"],
 ["paused hazard reset on handoff",x=>x.handoff.hazards[0].active_age_ticks="0","reject"]
 ];
 const checks=mutations.map(([name,fn,expected])=>{const x=clone(fixture);fn(x);const errors=verify(x);return {name,expected,actual:errors.length?"reject":"accept",errors,pass:(errors.length?"reject":"accept")===expected}});
 return {fixture,copies,checks,scope:"Nonempty synthetic fixture with exact G2 M01 UIDs. Partial schema subset and fixture-specific semantics. Not production binding, full JSON Schema, or R1 certification."};
}
const root=path.dirname(path.dirname(fileURLToPath(import.meta.url)));const paths=["contracts/time_contract_b.json","contracts/rng_contract_b.json","contracts/resolution_handoff_b.json","contracts/kernel_execution_b.json","contracts/scheduler_workloads_b.json","contracts/replay_contract_b.json","g2_bindings_b.json"];const cs=Object.fromEntries(paths.map(p=>[p,JSON.parse(fs.readFileSync(path.join(root,p),'utf8'))]));const r=probe(cs);console.log(JSON.stringify(r,null,2));if(r.checks.some(c=>!c.pass)||r.copies.some(c=>!c.pass))process.exitCode=1;
