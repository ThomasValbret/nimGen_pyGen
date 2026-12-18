import {execFileSync} from "node:child_process";
import {writeFileSync,mkdirSync} from "node:fs";
const specs={
  "items": [
    "94fd654febe73f0c54c094fbd17e37aec80f8662",
    "audit/P02/v2/candidate_items.jsonl"
  ],
  "mechs": [
    "94fd654febe73f0c54c094fbd17e37aec80f8662",
    "audit/P02/v2/mechanism_contracts_candidates.jsonl"
  ],
  "routes": [
    "2e7a104349191e543ad5aaa5e89c81e4b0774319",
    "audit/P04/representation_routes.jsonl"
  ],
  "boundaries": [
    "2e7a104349191e543ad5aaa5e89c81e4b0774319",
    "audit/P04/boundary_routes.jsonl"
  ],
  "scheduler": [
    "6cffe91b1e6be3c90b781eb8dfc9b99eb4f2f8fa",
    "audit/P03_reconciliation/v1/mechanism_scheduler_matrix.jsonl"
  ],
  "diff": [
    "6cffe91b1e6be3c90b781eb8dfc9b99eb4f2f8fa",
    "audit/P03_reconciliation/v1/P04_port_diff.jsonl"
  ]
}
;const sources={
  "items": {
    "commit": "94fd654febe73f0c54c094fbd17e37aec80f8662",
    "path": "audit/P02/v2/candidate_items.jsonl",
    "git_blob_sha": "4ef6cdd07b46ee3219f7f72a5d8f391e43eb8b25"
  },
  "mechs": {
    "commit": "94fd654febe73f0c54c094fbd17e37aec80f8662",
    "path": "audit/P02/v2/mechanism_contracts_candidates.jsonl",
    "git_blob_sha": "79c75b6cc07291c76fc6b9d29b8335f6a80baf51"
  },
  "routes": {
    "commit": "2e7a104349191e543ad5aaa5e89c81e4b0774319",
    "path": "audit/P04/representation_routes.jsonl",
    "git_blob_sha": "3e612576f643a1197ed36fa5602c653c536df5c3"
  },
  "boundaries": {
    "commit": "2e7a104349191e543ad5aaa5e89c81e4b0774319",
    "path": "audit/P04/boundary_routes.jsonl",
    "git_blob_sha": "8cddf23be95af561ed6cdf0d42e9029987ef9e06"
  },
  "scheduler": {
    "commit": "6cffe91b1e6be3c90b781eb8dfc9b99eb4f2f8fa",
    "path": "audit/P03_reconciliation/v1/mechanism_scheduler_matrix.jsonl",
    "git_blob_sha": "300637ff6a483245f3f45412ab7700af698a8b7c"
  },
  "diff": {
    "commit": "6cffe91b1e6be3c90b781eb8dfc9b99eb4f2f8fa",
    "path": "audit/P03_reconciliation/v1/P04_port_diff.jsonl",
    "git_blob_sha": "88aa3e2fcff3cac6c0a9ee79a63febffd8cbdcb9"
  }
}
;
function audit(inputs,sources){
const l=k=>inputs[k].trim().split(/\r?\n/).map(JSON.parse),items=l("items"),mechs=l("mechs"),routes=l("routes"),bounds=l("boundaries"),sched=l("scheduler"),diff=l("diff"),map=a=>new Map(a.map(x=>[x.uid,x])),im=map(items),mm=map(mechs),rm=map(routes),sm=map(sched),dm=map(diff),checks=[],issues=[];
const check=(name,pass,details)=>checks.push({name,pass,details});
for(const [n,a,c] of [["items",items,3632],["routes",routes,3632],["mechanisms",mechs,234],["boundary",bounds,234],["scheduler",sched,234],["diff",diff,234]])check(n,a.length===c&&map(a).size===c,{rows:a.length,unique:map(a).size});
let ports=0,protectedCount=0,unboundFamily=0;
const roles=["reads","writes","projections","events","actions","open_ports","candidate_interface_refs"],norm=a=>JSON.stringify((a||[]).map(x=>x&&typeof x==="object"&&"uid" in x?{uid:x.uid,profile:x.profile}:x));
for(const x of routes){let y=im.get(x.uid);if(!y||["source_id","layer","kind","type","authority"].some(k=>x[k]!==y[k])||x.selection_final!==false)issues.push({kind:"route",uid:x.uid});protectedCount+=Number(x.protected===true);unboundFamily+=Number(x.source_family===null);}
for(const x of bounds){let m=mm.get(x.uid),s=sm.get(x.uid),d=dm.get(x.uid);if(!m||!s||!d||[m,s,d].some(y=>y.source_id!==x.source_id)||d.status!=="KEEP_STRUCTURAL"){issues.push({kind:"mechanism",uid:x.uid});continue;}for(const k of roles){let a=x.ports[k]||[],b=s.ports[k]||[];if(norm(a)!==norm(b))issues.push({kind:"port_diff",uid:x.uid,role:k});for(const p of a){if(p&&typeof p==="object"&&p.uid){ports++;if(!rm.has(p.uid)||rm.get(p.uid).profile!==p.profile)issues.push({kind:"port_ref",uid:x.uid,port:p.uid,role:k});}}}}
check("protected",protectedCount===158,protectedCount);check("no mismatch",issues.length===0,issues.length);check("M40",bounds.filter(x=>x.id&&/^M\d+$/.test(x.id)).length===40,40);check("authority remains open",sched.every(x=>x.authority_instance==="OPEN_NOT_BOUND"),sched.length);
const receipt={status:checks.every(x=>x.pass)?"PASS_STRUCTURAL_ONLY":"PARTIAL",checks,issues,counts:{items:items.length,mechanisms:mechs.length,ports,protected:protectedCount,unboundFamily},scope:"structural equality only; no instance binding or production certification"};
const boundary={status:"R_STRUCTURAL_KEEP_NOT_RUNTIME",sources,mechanisms:bounds.map(x=>({uid:x.uid,source_id:x.source_id,id:x.id,ports:x.ports,source_owner:x.source_owner,source_delay:x.source_delay,source_trigger:x.source_trigger,source_boundary:x.source_boundary,source_return:x.source_return,source_summary:x.source_summary,qualification:x.qualification,authority_instance:"OPEN",scheduler_status:sm.get(x.uid)?.profile_status,delta:dm.get(x.uid)?.status,legacy_time_rng:x.time_rng,adapter:"G1R explicit phase map, interval/prior state, preserve legacy RNG",resolution:"OPEN"}))};
return {receipt,boundary};
}
const inputs=Object.fromEntries(Object.entries(specs).map(([k,[ref,path]])=>[k,execFileSync("git",["show",ref+":"+path],{encoding:"utf8",maxBuffer:32*1024*1024})]));
for(const [k,[ref,path]] of Object.entries(specs)){if(execFileSync("git",["rev-parse",ref+":"+path],{encoding:"utf8"}).trim()!==sources[k].git_blob_sha)throw Error(k+" blob mismatch");}
const r=audit(inputs,sources),d=process.argv[2]||"p04-v2-replay";mkdirSync(d,{recursive:true});writeFileSync(d+"/structural_receipt.json",JSON.stringify(r.receipt,null,2)+"\n");writeFileSync(d+"/boundary_ports.json",JSON.stringify(r.boundary,null,2)+"\n");if(r.receipt.status!=="PASS_STRUCTURAL_ONLY")process.exitCode=1;
