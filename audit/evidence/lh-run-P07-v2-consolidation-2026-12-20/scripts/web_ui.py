"""Localhost-only experimental P07 browser interface. Two explicitly distinct profiles."""
from http.server import BaseHTTPRequestHandler,HTTPServer
from pathlib import Path
import argparse,json,secrets,sys
from p07_delta import Game,Refusal
from agenda import Agenda,PROPOSALS

HTML='''<!doctype html><html lang="fr"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Lost Humanity • P07</title><style>
:root{color-scheme:light dark;font-family:system-ui;--accent:#287b77}body{max-width:980px;margin:36px auto;padding:0 16px}header{border-bottom:1px solid #8886;margin-bottom:24px;padding-bottom:16px}h1{font-size:1.75rem;margin:.25rem 0}h2{font-size:1.15rem}small{opacity:.75}.tabs,.actions{display:flex;flex-wrap:wrap;gap:8px}button{font:inherit;border:1px solid #8888;border-radius:8px;padding:10px 14px;background:transparent;cursor:pointer}button:hover,button:focus-visible{outline:2px solid var(--accent)}button.primary{background:var(--accent);color:white;border-color:var(--accent)}section{border:1px solid #8886;padding:16px;border-radius:12px;margin:12px 0}.stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(120px,1fr));gap:10px}.stat{padding:10px;border-left:3px solid var(--accent)}#receipts{max-height:300px;overflow:auto}article{border-top:1px solid #8885;padding:8px 0}#status{min-height:1.4em;font-weight:600}pre{white-space:pre-wrap;overflow-wrap:anywhere}label{display:block;margin:10px 0}input{font:inherit;padding:5px;width:70px}footer{margin-top:24px;font-size:.9em;opacity:.8}</style>
<header><small>LOST HUMANITY / P07 / EXPÉRIENCE LOCALE</small><h1>Une journée ordinaire</h1><p>Actions situées, information reçue, conséquences. Aucun score de plaisir ni scénario de crise imposé.</p><div class="tabs"><button id="worldtab" class="primary">Monde SocialWorld</button><button id="agendatab">Banc agenda P05-J distinct</button></div></header>
<div id="status" role="status" aria-live="polite"></div><main id="world"><section><h2>Mon personnage</h2><div class="stats" id="stats"></div><p><small>La vue et le changement de panneau n’avancent pas l’heure. Les actions sont validées par le moteur historique.</small></p><button id="switch">Vue foyer / individu</button></section><section><h2>Actions possibles à tenter</h2><div class="actions" id="acts"></div><label>Horizon <input type="number" id="hours" min="1" max="24" value="4"> heures</label><div class="actions"><button id="advance">Avancer</button><button id="interrupt">Avancer avec interruption</button><button id="refresh">Relire sans agir</button></div></section><section><h2>Informations reçues</h2><p><small>Les causes cachées et les conditions privées d'un employeur ne sont pas affichées. L’admission n’est pas une garantie de réussite.</small></p><div id="receipts"></div></section></main>
<main id="agenda" hidden><section><h2>Agenda expérimental</h2><p>Ce panneau exerce les références P05-J de réservation et de transfert. Il n’écrit pas dans SocialWorld et ne simule pas les sentiments. Les accords sont des données de la fixture.</p><div id="plans"></div><pre id="agendaout"></pre></section></main>
<footer>Sans collecte distante. Aucune validation humaine effectuée. Pour un playtest, suivre le protocole et recueillir séparément les mesures autorisées.</footer>
<script>
const token='__TOKEN__';let tick=0,layer='individu',busy=false;
const $=id=>document.getElementById(id);function line(el,text){const p=document.createElement('p');p.textContent=text;el.append(p)}function button(label,fn){const b=document.createElement('button');b.textContent=label;b.onclick=fn;return b}async function get(path){const r=await fetch(path,{cache:'no-store'});return r.json()}async function post(path,payload){if(busy)return;busy=true;try{const r=await fetch(path,{method:'POST',headers:{'Content-Type':'application/json','X-P07-Token':token},body:JSON.stringify(payload)});const d=await r.json();$('status').textContent=d.reason||d.status||'Action admise; vérifier les retours.';return d}finally{busy=false}}async function render(){const d=await get('/state');tick=d.tick;$('stats').replaceChildren();for(const [k,v] of [['Heure',d.tick],['Vue',layer],['Position',d.position],['Activité',d.activity],['Compte',d.balance]]){let b=document.createElement('div');b.className='stat';line(b,k);line(b,String(v));$('stats').append(b)}$('receipts').replaceChildren();for(const e of d.receipts.slice().reverse()){const a=document.createElement('article');line(a,'h'+e.tick+' · '+e.type);line(a,JSON.stringify(e.details));$('receipts').append(a)}$('acts').replaceChildren();for(const name of d.menu){$('acts').append(button(name,async()=>{await post('/act',{name,tick});await render()}))}}async function renderAgenda(){const d=await get('/agenda');$('plans').replaceChildren();for(const [name,p] of Object.entries(d.proposals)){const box=document.createElement('section');line(box,name+' · '+p.start+'–'+p.end+' h · '+p.participants.join(', ')+' · coût '+p.cost);box.append(button('Accords fournis : réserver',async()=>{await post('/reserve',{name,accept:true});await renderAgenda()}),button('Refuser',async()=>{await post('/reserve',{name,accept:false});await renderAgenda()}));$('plans').append(box)}$('agendaout').textContent=JSON.stringify(d.state,null,2)}function tab(which){$('world').hidden=which!=='world';$('agenda').hidden=which!=='agenda';$('worldtab').className=which==='world'?'primary':'';$('agendatab').className=which==='agenda'?'primary':'';if(which==='world')render();else renderAgenda()}$('worldtab').onclick=()=>tab('world');$('agendatab').onclick=()=>tab('agenda');$('switch').onclick=()=>{layer=layer==='individu'?'foyer':'individu';render()};$('refresh').onclick=render;for(const [id,interrupt] of [['advance',false],['interrupt',true]])$(id).onclick=async()=>{await post('/advance',{tick,hours:Number($('hours').value),interrupt});await render()};render().catch(e=>$('status').textContent=String(e));
</script></html>'''

class Handler(BaseHTTPRequestHandler):
    def respond(self,obj,status=200):
        data=json.dumps(obj,ensure_ascii=False).encode();self.send_response(status);self.send_header('Content-Type','application/json; charset=utf-8');self.send_header('Cache-Control','no-store');self.send_header('Content-Length',str(len(data)));self.end_headers();self.wfile.write(data)
    def menu(self):
        g=self.server.game;uid=self.server.actor;p=g.world.persons[uid];pr=g.world.profile(uid);sp=pr.get('spouse');a={'travail':('move',{'destination':pr['work']['place']}),'rentrer':('move',{'destination':p['home']}),'candidater':('social.job_join',{})}
        if sp:a.update({'question horaire':('social.ask',{'target':sp}),'soutien 20':('social.support',{'target':sp,'amount':20})})
        if pr['children']:a['garde 4 h']=('social.childcare',{'hours':4})
        return a
    def do_GET(self):
        if self.path=='/':
            b=HTML.replace('__TOKEN__',self.server.token).encode();self.send_response(200);self.send_header('Content-Type','text/html; charset=utf-8');self.send_header('Cache-Control','no-store');self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b)
        elif self.path=='/state':self.respond({**self.server.game.view(self.server.actor),'menu':list(self.menu())})
        elif self.path=='/agenda':self.respond({'state':self.server.agenda.view(),'proposals':PROPOSALS})
        else:self.respond({'reason':'unknown'},404)
    def do_POST(self):
        if self.headers.get('X-P07-Token')!=self.server.token:self.respond({'reason':'session token required'},403);return
        try:
            length=int(self.headers.get('Content-Length','0'))
            if not 0<length<=4096:raise ValueError('invalid length')
            d=json.loads(self.rfile.read(length));g=self.server.game;uid=self.server.actor
            if self.path in ('/act','/advance') and d.get('tick')!=g.world.tick:raise Refusal('état périmé; relire')
            if self.path=='/act':
                name=d['name'];verb,args=self.menu()[name];self.respond(g.command(uid,uid,verb,args))
            elif self.path=='/advance':g.advance(d['hours'],uid,d['interrupt'] is True);self.respond({'status':'Horizon ou interruption atteint','tick':g.world.tick})
            elif self.path=='/reserve':
                name=d['name'];self.respond(self.server.agenda.propose(name,PROPOSALS[name]['participants'] if d.get('accept') is True else []))
            else:self.respond({'reason':'unknown'},404)
        except (ValueError,TypeError,KeyError) as e:self.respond({'reason':'commande invalide ou refusée: '+str(e)},400)
    def log_message(self,fmt,*args):pass

def create_server(base,seed,case='ordinaire',port=0):
    server=HTTPServer(('127.0.0.1',port),Handler);server.game=Game(base,seed,case);server.agenda=Agenda(case=='garde');server.actor='person-0001';server.token=secrets.token_urlsafe(24);return server

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--base',required=True);p.add_argument('--seed',default='p07-ordinary');p.add_argument('--case',choices=['ordinaire','garde'],default='ordinaire');p.add_argument('--port',type=int,default=8765);a=p.parse_args();s=create_server(a.base,a.seed,a.case,a.port);print(f'http://127.0.0.1:{s.server_port}',flush=True)
    try:s.serve_forever()
    except KeyboardInterrupt:pass
    finally:s.server_close()
