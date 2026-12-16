import {execFileSync} from "node:child_process";
import {writeFileSync,mkdirSync} from "node:fs";
const specs={
  "profiles": [
    "2e7a104349191e543ad5aaa5e89c81e4b0774319",
    "audit/P04/representation_profiles.json"
  ],
  "families": [
    "2e7a104349191e543ad5aaa5e89c81e4b0774319",
    "audit/P04/historical_family_routes.jsonl"
  ],
  "routes": [
    "2e7a104349191e543ad5aaa5e89c81e4b0774319",
    "audit/P04/representation_routes.jsonl"
  ],
  "decisions": [
    "6cffe91b1e6be3c90b781eb8dfc9b99eb4f2f8fa",
    "audit/P03_reconciliation/v1/decision_register.jsonl"
  ]
}
;const sources={
  "profiles": {
    "commit": "2e7a104349191e543ad5aaa5e89c81e4b0774319",
    "path": "audit/P04/representation_profiles.json",
    "git_blob_sha": "556bc9dafe7de01f21d7e6e89ada80079b8a8d53"
  },
  "families": {
    "commit": "2e7a104349191e543ad5aaa5e89c81e4b0774319",
    "path": "audit/P04/historical_family_routes.jsonl",
    "git_blob_sha": "2d89fd8905eb4dfa572b55c3981673a13ec08842"
  },
  "routes": {
    "commit": "2e7a104349191e543ad5aaa5e89c81e4b0774319",
    "path": "audit/P04/representation_routes.jsonl",
    "git_blob_sha": "3e612576f643a1197ed36fa5602c653c536df5c3"
  },
  "decisions": {
    "commit": "6cffe91b1e6be3c90b781eb8dfc9b99eb4f2f8fa",
    "path": "audit/P03_reconciliation/v1/decision_register.jsonl",
    "git_blob_sha": "83cbfaef13ee9bc4d76572475407f249090f5ba9"
  }
}
;
function compile(contents,sources){
const l=k=>contents[k].trim().split(/\r?\n/).map(JSON.parse),p=JSON.parse(contents.profiles),f=l("families"),r=l("routes"),d=l("decisions"),m=new Map(r.map(x=>[x.uid,x])),pm=new Map(p.profiles.map(x=>[x.profile,x])),issues=[],counts={};
for(const x of r){if(!pm.has(x.profile)||x.selection_final!==false)issues.push(x.uid);counts[x.profile]=(counts[x.profile]||0)+1;}
for(const x of f){let c={};for(const uid of x.uids){let row=m.get(uid);if(!row||row.source_family!==x.family){issues.push(uid);continue;}c[row.profile]=(c[row.profile]||0)+1;}if(Object.keys(c).length!==Object.keys(x.profiles).length||Object.keys(c).some(k=>c[k]!==x.profiles[k]))issues.push(x.family);}
const unique=new Set(f.flatMap(x=>x.uids));const receipt={status:issues.length===0&&unique.size===693&&f.length===116&&p.profiles.length===12&&d.length===27?"PASS_STRUCTURAL_ONLY":"PARTIAL",profiles:counts,families:f.length,historical_uids:unique.size,unbound:r.filter(x=>x.source_family===null).length,issues,decisions_G1R:d.map(x=>({id:x.id,status:x.status})),scope:"KEEP; no profile ratified as implementation"};
const contracts=p.profiles.map(x=>({...x,record_kind:"profile",status:"R_KEEP_NOT_CERTIFIED",source:sources.profiles,authority_instance:"OPEN",budget_R2:null})).concat(f.map(x=>({...x,record_kind:"historical_family",source:sources.families,profile_source:sources.profiles,authority_instance:"OPEN",budget_R2:null})),[{record_kind:"no_historical_family",count:receipt.unbound,source:sources.routes,policy:"KEEP null family; no lexical inference",status:"OPEN"}]);
return {receipt,contracts};}
const contents=Object.fromEntries(Object.entries(specs).map(([k,[ref,path]])=>{if(execFileSync("git",["rev-parse",ref+":"+path],{encoding:"utf8"}).trim()!==sources[k].git_blob_sha)throw Error(k+" blob mismatch");return [k,execFileSync("git",["show",ref+":"+path],{encoding:"utf8",maxBuffer:32*1024*1024})]}));
const r=compile(contents,sources),d=process.argv[2]||"p04-v2-replay";mkdirSync(d,{recursive:true});writeFileSync(d+"/profile_receipt.json",JSON.stringify(r.receipt,null,2)+"\n");writeFileSync(d+"/representation_contracts.jsonl",r.contracts.map(x=>JSON.stringify(x)).join("\n")+"\n");if(r.receipt.status!=="PASS_STRUCTURAL_ONLY")process.exitCode=1;
