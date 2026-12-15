import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import compile from './compile_P02_core.mjs';
const root=process.argv[2]||'.';const p=path.join(root,'audit/P02');const manifest=JSON.parse(fs.readFileSync(path.join(p,'source_manifest.json'),'utf8'));const inputs={};for(const [f,sha] of Object.entries(manifest.github_blob_shas)){const b=fs.readFileSync(path.join(root,f));const got=crypto.createHash('sha1').update('blob '+b.length+'\\0'.replace('\\0','\0')).update(b).digest('hex');if(got!==sha)throw Error('Git blob mismatch '+f);inputs[f]=b.toString('utf8');}const res=compile(inputs,manifest.github_blob_shas);const out=process.argv[3]||path.join(p,'recompiled');fs.mkdirSync(out,{recursive:true});for(const [k,v] of Object.entries(res.files))fs.writeFileSync(path.join(out,k),v);console.log(JSON.stringify(res.receipt,null,2));
