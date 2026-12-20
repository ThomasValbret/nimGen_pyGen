from pathlib import Path
import argparse,threading,urllib.request,urllib.error,json
from web_ui import create_server
p=argparse.ArgumentParser();p.add_argument('--base',required=True);p.add_argument('--out',required=True,type=Path);a=p.parse_args();s=create_server(a.base,'web-smoke');t=threading.Thread(target=s.serve_forever,daemon=True);t.start();url=f'http://127.0.0.1:{s.server_port}';checks=[]
def check(n,x):checks.append({'check':n,'ok':bool(x)})
def get(path):return urllib.request.urlopen(url+path).read()
def post(path,data,token=True):
 req=urllib.request.Request(url+path,json.dumps(data).encode(),{'Content-Type':'application/json',**({'X-P07-Token':s.token} if token else {})})
 try:r=urllib.request.urlopen(req);return r.status,json.load(r)
 except urllib.error.HTTPError as e:return e.code,json.load(e)
try:
 h=s.game.digest();check('html',b'Lost Humanity' in get('/'));state=json.loads(get('/state'));get('/state');check('GET_passive',s.game.digest()==h);check('unknown_token_refused',post('/act',{'tick':0,'name':'soutien 20'},False)[0]==403 and s.game.digest()==h);r=post('/act',{'tick':0,'name':'soutien 20'});check('support_admitted',r[0]==200 and bool(r[1]['admitted']));h=s.game.digest();check('stale_refused',post('/act',{'tick':0,'name':'soutien 20'})[0]==400 and s.game.digest()==h);r=post('/reserve',{'name':'film','accept':True});check('reference_separate',r[1]['status']=='RESERVED_REFERENCE_ONLY' and s.game.digest()==h);check('state_has_no_author_payload','events' not in json.loads(get('/state')));r=post('/advance',{'tick':1,'hours':2,'interrupt':False});check('advance',r[0]==200 and r[1]['tick']==3)
finally:s.shutdown();s.server_close();t.join()
a.out.write_text(json.dumps({'checks':checks,'passed':sum(c['ok'] for c in checks),'total':len(checks),'browser_rendering':'NOT_VISUALLY_TESTED','scope':'HTTP endpoints only, synthetic client'},indent=2)+'\n');print(checks);raise SystemExit(0 if all(c['ok'] for c in checks) else 1)
