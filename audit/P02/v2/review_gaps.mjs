import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import review from './review_gaps_core.mjs';
const here=path.dirname(fileURLToPath(import.meta.url));
const base=path.resolve(here,'..');
const out=process.argv[2]?path.resolve(process.argv[2]):here;
const files=[
  "candidate_items.jsonl",
  "v2/item_contracts/commun.jsonl",
  "v2/item_contracts/individu.jsonl",
  "v2/item_contracts/foyer_equipage.jsonl",
  "v2/item_contracts/village_ilot.jsonl",
  "v2/item_contracts/ville.jsonl",
  "v2/item_contracts/polity_colonie.jsonl",
  "v2/item_contracts/espece.jsonl",
  "v2/item_contracts/unscoped.jsonl",
  "v2/M40_port_spec.json",
  "v2/historical_schema_fields.json",
  "v2/semantic_review_groups.jsonl",
  "v2/mechanism_semantic_review.json",
  "mechanism_source_fields.jsonl"
];
const input=Object.fromEntries(files.map(p=>[p,fs.readFileSync(path.join(base,p),'utf8')]));
const result=review(input);
fs.mkdirSync(out,{recursive:true});for(const [p,data] of Object.entries(result.files))fs.writeFileSync(path.join(out,p),data,'utf8');
console.log(JSON.stringify(result.receipt,null,2));
