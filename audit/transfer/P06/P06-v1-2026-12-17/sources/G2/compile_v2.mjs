import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import compile from './compile_v2_core.mjs';
const here=path.dirname(fileURLToPath(import.meta.url));
const base=path.resolve(here,'..');
const output=process.argv[2]?path.resolve(process.argv[2]):here;
const files=[
  "candidate_items.jsonl",
  "dependency_edges.csv",
  "crosswalk.csv",
  "mechanism_contracts_candidates.jsonl",
  "semantic_correspondences.jsonl",
  "protected_individual_baseline.jsonl",
  "source_context.json",
  "v2/supplement_context.json",
  "v2/historical_schema_fields.json",
  "v2/M40_port_spec.json",
  "v2/mechanism_semantic_review.json",
  "mechanism_source_fields.jsonl"
];
const input=Object.fromEntries(files.map(p=>[p,fs.readFileSync(path.join(base,p),'utf8')]));
const result=compile(input);
for(const [p,data] of Object.entries(result.files)){const dest=path.join(output,p);fs.mkdirSync(path.dirname(dest),{recursive:true});fs.writeFileSync(dest,data,'utf8');}
console.log(JSON.stringify(result.receipt,null,2));
