"""Read-only G2 scope audit for the additive P05-F campaign."""
import json,sys,hashlib,zipfile,stat
from pathlib import Path

def digest(b):return hashlib.sha256(b).hexdigest()
def blob(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def tree_id(z):
    root={}; count=0
    for i in z.infolist():
        if i.is_dir():continue
        names=i.filename.split('/')[1:]; assert names
        d=root
        for k in names[:-1]:d=d.setdefault(k,{})
        mode=(i.external_attr>>16)&0xffff
        d[names[-1]]=('100755' if mode&0o111 else '100644',blob(z.read(i)));count+=1
    def sha(d):
        parts=[]
        for k,v in sorted(d.items(),key=lambda kv:(kv[0]+('/' if isinstance(kv[1],dict) else '')).encode()):
            mode,h=('40000',sha(v)) if isinstance(v,dict) else v
            parts.append(mode.encode()+b' '+k.encode()+b'\0'+bytes.fromhex(h))
        b=b''.join(parts);return hashlib.sha1(b'tree '+str(len(b)).encode()+b'\0'+b).hexdigest()
    return sha(root),count,{p:sha(root[p]) for p in ('worldfit','tests','data')},sha(root['data']['catalogue'])

def main(root,archive_dir):
    root=Path(root); archive_dir=Path(archive_dir); b=root/'audit/P02/v2'
    read=lambda p:[json.loads(s) for s in p.read_text().splitlines() if s.strip()]
    m=read(b/'mechanism_contracts_candidates.jsonl'); items={r['uid']:r for r in read(b/'candidate_items.jsonl')}
    rev={r['uid']:r for r in read(b/'specialized_mechanism_review.jsonl')}
    core={'M02','M16','M17'}; mm={r['id']:r for r in m if r.get('id') in core}
    assert len(items)==3632 and len(m)==234 and sum(r['status']=='R_PROTECTED_BASELINE' for r in items.values())==158
    ports=[]
    for family,r in sorted(mm.items()):
        for role in ('reads','writes','projections','events','actions','trigger','open_ports'):
            vals=r.get(role,[]);vals=[vals] if isinstance(vals,str) else vals
            for u in vals:
                assert u in items
                ports.append({'family':family,'uid':u,'label':items[u]['label'],'role':role})
    spec=[]
    for r in m:
        if not (set(r.get('source_family_candidates',[]))&core) or r.get('id') in core:continue
        q=rev[r['uid']];spec.append({'uid':r['uid'],'source_id':r['source_id'],'families':r['source_family_candidates'],'relation':q['relation'],'missing_fields':q['missing_fields_in_extracted_source'],'status':'OPEN_EXACT_BINDING','reason':'No blanket inheritance; supplementary fixtures cover only portions of family tests.'})
    assert len(ports)==80 and len(spec)==21
    witnesses={
        'M02':{'reads':['p02:82c370c223e9c9bb','p02:cf2549895aa627f0','p02:e93b5540afe68eb5','p02:8fe5c801ff3065f3','p02:3cae888a55b510aa'],'events':['p02:1bda8c3ba478ba69'],'actions':['p02:5a2dc21d4e47262b']},
        'M16':{'reads':['p02:9ae39f1d252496e9','p02:e93b5540afe68eb5','p02:5852ed78de58093a'],'writes':['p02:0e51afcfd1890036','p02:fb958233a4dcb932','p02:1cec65d9d4198051'],'events':['p02:313221e6f0acd64c','p02:313223e6f0acd9b2','p02:31321ee6f0acd133','p02:313220e6f0acd499']},
        'M17':{'reads':['p02:0e51afcfd1890036','p02:9ae39f1d252496e9','p02:5e1141217a4333ee'],'events':['p02:b7f9adc179f1bdf4','p02:b7f9abc179f1ba8e','p02:b7f9aec179f1bfa7','p02:b7f9acc179f1bc41','p02:b7f9aac179f1b8db'],'actions':['p02:d10bbdf204f22cf0']}}
    refs=[]
    for f,groups in witnesses.items():
        for role,us in groups.items():
            for u in us:
                assert u in mm[f][role]
                refs.append({'mechanism_uid':mm[f]['uid'],'family':f,'role':role,'uid':u,'label':items[u]['label'],'status':'ADDITIONAL_CONCEPTUAL_FIXTURE_WITNESS_ONLY','binding':'OPEN','evidence':'results.json' if f!='M16' else 'market_results.json; hardening_results.json','note':'Actual schema occurrence; fixture labels are not instance UIDs. No authority change.'})
    archives=[]
    for name in ('G2_v2_nimGen_pyGen_94fd654.zip','Lost_Humanity_P04x_G1R_reconstruction_2026-12-15.zip','LH_P04_pass2_2026-12-16.zip','Lost_Humanity_P05-D_v1.zip','Lost_Humanity_P05-E_v1_2026-12-16.zip'):
        p=archive_dir/name
        with zipfile.ZipFile(p) as z:
            assert z.testzip() is None
            a={'file':name,'sha256':digest(p.read_bytes()),'entries':len(z.infolist()),'crc':'PASS'}
            if name.startswith('G2_'):
                t,n,sub,cat=tree_id(z);assert t=='c3d7a5dee6995f896330ef7d921a72a7d5bffef3' and n==332
                assert sub['worldfit']=='9e09f3edb9da6741a3c5af088080ef434e67547c' and sub['tests']=='013d1c2a430df1d27f5faaab7172d36cd60f45fc' and cat=='9acef6e8f8ea61d7e5cd5d589d43ce2426ee618b'
                a.update(tree=t,files=n,verified_base_subtrees={'worldfit':sub['worldfit'],'tests':sub['tests'],'data/catalogue':cat})
            if name.startswith('Lost_Humanity_P04x'):
                entries=json.loads(z.read('run_manifest.json'))['files']
                assert len(entries)==32 and all(digest(z.read(k))==v['sha256'] and len(z.read(k))==v['bytes'] for k,v in entries.items());a['verified_manifest_entries']=len(entries)
            archives.append(a)
    source=[]
    for f in [b/'candidate_items.jsonl',b/'mechanism_contracts_candidates.jsonl',b/'specialized_mechanism_review.jsonl']:
        data=f.read_bytes();source.append({'path':str(f.relative_to(root)),'sha256':digest(data),'git_blob_sha':blob(data),'bytes':len(data)})
    report=archive_dir/'deep-research-report (17).md'; content=report.read_bytes(); assert blob(content)=='46c821422c1fa0f798690340f70b1ad38c284bd5'
    return {'qualification':'READ_ONLY_SCOPE_AUDIT_NOT_INSTANCE_BINDINGS','g2_commit':'94fd654febe73f0c54c094fbd17e37aec80f8662','source_files':source,'archives':archives,'counts':{'items':len(items),'mechanisms':len(m),'protected':158,'port_occurrences':len(ports),'unique_boundary_uids_including_mechanisms':len({p['uid'] for p in ports}|{r['uid'] for r in mm.values()}),'specializations_open':len(spec),'additional_witness_occurrences':len(refs)},'original_report':{'sha256':digest(content),'git_blob_sha':blob(content),'bytes':len(content),'compared_with_parent':'8ad791e28dfc2532237c088ec631b90ae9491958'},'specializations':spec,'additional_witness_refs':refs,'limitations':['all exact instance bindings remain open','no new G2 UID or port; no G2 mutation','no law or authority assigned to specializations','P04x reconstruction not original','CRC of other archives is not complete scientific validation']}
if __name__=='__main__':print(json.dumps(main(sys.argv[1],sys.argv[2]),ensure_ascii=False,sort_keys=True,indent=2))
