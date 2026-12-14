"""Exports and an offline causal reader for the social-life simulation.

Rendering never advances a world, derives beliefs from hidden state, or writes
new explanations. It displays the facts and reasons recorded by the runtime.
The author view is deliberately labelled; character views use observer_events.
"""
from __future__ import annotations

from collections import Counter
import hashlib
import html
import json
from pathlib import Path
from typing import Any

from .game_core import canonical_bytes


def write_json(path: Path, value: Any) -> None:
    path.write_text(json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n", encoding="utf-8")


def event_label(event: dict) -> str:
    facts = event.get("facts", event.get("payload", {}))
    if not isinstance(facts, dict):
        facts = {}
    text = event.get("text") or facts.get("text") or facts.get("description") or event.get("description")
    return str(text or event.get("type", event.get("kind", "événement")))


def write_reader(path: Path, world: Any) -> None:
    """One self-contained file; no CDN, network request, or generated fiction."""
    before = canonical_bytes(world.snapshot())
    author_events = world.observer_events(None)
    views = {"author": {"name": "Atelier — faits complets", "events": author_events}}
    for uid, person in sorted(world.persons.items()):
        views[uid] = {"name": person["name"], "events": world.observer_events(uid)}
    data = {"seed": world.seed, "hours": world.tick, "views": views,
            "names": {uid: p["name"] for uid, p in world.persons.items()},
            "summary": world.social_summary()}
    if canonical_bytes(world.snapshot()) != before:
        raise AssertionError("Reading a social chronicle modified the world")
    payload = json.dumps(data, ensure_ascii=False, sort_keys=True).replace("<", "\\u003c").replace("&", "\\u0026")
    template = r'''<!doctype html>
<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Chronique causale — atelier de simulation</title>
<style>
:root{color-scheme:light;--bg:#f4f1e8;--card:#fffdf6;--ink:#203d32;--muted:#607369;--line:#c9d2c3;--accent:#a44226}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 system-ui,sans-serif}
header{padding:28px 4vw 20px;border-bottom:1px solid var(--line);background:#e8eddf}h1{font-size:clamp(25px,4vw,36px);margin:0 0 8px}
header p{max-width:950px;margin:6px 0}.eyebrow{font-size:12px;font-weight:700;letter-spacing:.13em;text-transform:uppercase;color:var(--muted)}
.controls{display:flex;gap:12px;flex-wrap:wrap;margin-top:20px;align-items:end}label{display:flex;flex-direction:column;font-size:13px;font-weight:650;gap:5px}
select,input,button{font:inherit;border:1px solid #aebcae;background:var(--card);border-radius:7px;padding:8px 11px;color:var(--ink)}input[type=search]{min-width:240px}button{cursor:pointer}button:hover{background:#e7ecd9}
main{display:grid;grid-template-columns:minmax(320px,1fr) minmax(330px,1fr);gap:22px;padding:22px 4vw}.panel{background:var(--card);border:1px solid var(--line);border-radius:12px;overflow:hidden}
.panel h2{font-size:17px;margin:0;padding:16px 18px;border-bottom:1px solid var(--line)}.meta{color:var(--muted);font-size:13px}.event{display:block;width:100%;text-align:left;border:0;border-bottom:1px solid #dde2d8;border-radius:0;padding:13px 18px}.event.selected{background:#e2ead7;border-left:4px solid var(--accent);padding-left:14px}.event strong{display:block;font-size:15px}.event small{display:block;color:var(--muted);margin-bottom:3px}.list{max-height:70vh;overflow:auto}.detail{padding:18px;overflow:auto;max-height:77vh}pre{white-space:pre-wrap;overflow-wrap:anywhere;font-size:12px;background:#eff1e8;padding:12px;border-radius:6px}h3{font-size:15px;margin-top:22px}.tag{display:inline-block;font-size:11px;border:1px solid var(--line);padding:2px 6px;border-radius:12px;margin:2px}footer{padding:0 4vw 25px;color:var(--muted);font-size:13px}.paging{display:flex;align-items:center;justify-content:space-between;padding:12px 18px;border-top:1px solid var(--line)}.notice{border-left:3px solid var(--accent);padding:5px 12px;color:#664b38}.link{display:block;margin:6px 0;text-align:left;width:100%}.empty{padding:30px 18px;color:var(--muted)}table{border-collapse:collapse;width:100%;font-size:13px;margin:10px 0}td,th{border-bottom:1px solid var(--line);padding:8px;text-align:left;vertical-align:top}summary{cursor:pointer;color:var(--muted);margin:14px 0}
@media(max-width:850px){main{grid-template-columns:1fr}.list{max-height:50vh}.detail{max-height:none}input[type=search]{min-width:180px}}
</style></head><body>
<header><div class="eyebrow">Monde approximatif · événements réellement exécutés</div>
<h1>Une histoire, plusieurs connaissances</h1>
<p>Choisissez un personnage, puis un événement. Le lecteur montre les observations et les raisons conservées par le moteur. La vue « Atelier » donne accès aux faits privés pour examiner la causalité.</p>
<div class="controls"><label>Point de vue<select id="view"></select></label><label>Événements<select id="scope"><option value="social">Moments relationnels</option value="all">Toute la vie quotidienne</option></select></label><label>Rechercher<input id="query" type="search" placeholder="horaire, absence, rendez-vous…"></label><label>Jusqu'au jour<input id="day" type="number" min="1"></label><button id="reset">Réinitialiser</button></div>
<p class="meta" id="meta"></p></header>
<main><section class="panel"><h2 id="list-title">Événements</h2><div class="list" id="list"></div><div class="paging"><button id="prev">Précédents</button><span id="page"></span><button id="next">Suivants</button></div></section>
<section class="panel"><h2>Fait, décision et antécédents</h2><div class="detail" id="detail"><p>Choisissez un événement de la chronique.</p></div></section></main>
<footer>Lecteur de traces, pas interface de contrôle de la partie. Les paramètres sont des conventions de jeu. Aucun texte ici n'est une reconstitution libre par un modèle de langage.</footer>
<script id="chronicle-data" type="application/json">__DATA__</script>
<script>
'use strict';
const D=JSON.parse(document.getElementById('chronicle-data').textContent); const $=id=>document.getElementById(id);
const escape=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const pretty=x=>'<pre>'+escape(JSON.stringify(x,null,2))+'</pre>'; const dayOf=t=>Math.floor((t||0)/24)+1;
const clock=t=>'J'+dayOf(t)+' · '+String((t||0)%24).padStart(2,'0')+' h';
const facts=e=>e.facts??e.payload??{};const label=e=>e.text??facts(e).text??facts(e).description??e.description??e.type??e.kind;
const routine=new Set(['social_departure','social_arrival','social_meal','social_provisions_arrived','social_shared_task']);
const terms={attraction:'Envie de revoir cette personne',familiarity:'Familiarité',lost_wage:'Revenu perdu',commitment:'Engagement existant',parental_time:'Temps parental',fatigue:'Fatigue',material_security:'Sécurité matérielle du foyer',attachment:'Attachement',children:'Enfants et garde',exit_cost:'Coût de sortie du foyer',dishonesty_cost:'Coût du mensonge',honesty:'Importance de la sincérité',material_risk:'Risque matériel',independence:'Autonomie',housing_and_care:'Logement et garde',uncertainty:'Incertitude',recent_question:'Question déjà posée',information:'Information attendue',already_known:'Information déjà connue',lead:'Piste disponible',privacy:'Coût de l’intrusion',work:'Travail abandonné',care:'Obligation de garde',direct_evidence:'Observation directe',directness:'Préférence de confrontation',false_accusation:'Risque d’accusation erronée',routine:'Continuité de la journée',family_time:'Présence familiale',schedule_continuity:'Engagements prévus',family_commitment:'Engagement envers le foyer',injury:'Atteinte subie',exit_value:'Valeur de l’option de sortie'};
const acts={meet:'Rencontrer',keep_routine:'Tenir les engagements prévus',routine:'Poursuivre la journée',conceal:'Garder le secret',disclose:'Révéler',leave:'Quitter le foyer',ask:'Demander une explication',check_exit:'Vérifier la sortie',follow:'Suivre la personne',confront:'Confronter',negotiate:'Proposer un arrangement',separate:'Se séparer'};
function decisionTable(d){let s='<p>Choix : <strong>'+escape(acts[d.chosen]??d.chosen)+'</strong></p><table><thead><tr><th>Possibilité</th><th>Valeur de jeu</th><th>Contributions enregistrées</th></tr></thead><tbody>';for(const a of d.alternatives??[]){const contributions=Object.entries(a.terms??{}).map(([k,v])=>escape(terms[k]??k.replaceAll('_',' '))+': '+escape(v)).join('<br>');s+='<tr><td>'+escape(acts[a.action]??a.action)+(a.target?' · '+escape(person(a.target)):'')+'</td><td>'+escape(a.score)+'</td><td>'+contributions+'</td></tr>';}return s+'</tbody></table>';}
const person=id=>D.names[id]??id??'';let page=0,selected=null,filtered=[];const perPage=100;
for(const [id,v]of Object.entries(D.views)){const o=document.createElement('option');o.value=id;o.textContent=v.name;$('view').append(o);}
const husband=Object.keys(D.views).find(k=>D.views[k].name==='H');$('view').value=husband??Object.keys(D.views).find(k=>k!=='author')??'author';$('day').value=Math.ceil(D.hours/24);$('day').max=Math.ceil(D.hours/24);
function render(){const current=D.views[$('view').value];const q=$('query').value.toLocaleLowerCase('fr');const last=Number($('day').value)||Infinity;
 filtered=current.events.filter(e=>dayOf(e.tick)<=last&&($('scope').value==='all'||!routine.has(e.type??e.kind))&&(!q||JSON.stringify(e).toLocaleLowerCase('fr').includes(q)));const pages=Math.max(1,Math.ceil(filtered.length/perPage));page=Math.min(page,pages-1);
 $('meta').textContent='Graine : '+D.seed+' · '+D.hours+' heures simulées · '+current.name+' · '+filtered.length+' événements accessibles dans le filtre';
 $('list-title').textContent=$('view').value==='author'?'Faits complets — accès auteur':'Chronique de '+current.name;
 $('list').replaceChildren();for(const e of filtered.slice(page*perPage,(page+1)*perPage)){const b=document.createElement('button');b.className='event'+(e.id===selected?' selected':'');b.innerHTML='<small>'+escape(clock(e.tick))+' · '+escape(person(e.actor))+(e.target?' → '+escape(person(e.target)):'')+'</small><strong>'+escape(label(e))+'</strong>';b.onclick=()=>show(e);$('list').append(b);}
 if(!filtered.length)$('list').innerHTML='<div class="empty">Aucun événement accessible dans ce filtre.</div>';$('page').textContent=(page+1)+' / '+pages;$('prev').disabled=page===0;$('next').disabled=page+1>=pages;
}
function show(e){selected=e.id;const f=facts(e);const debug=$('view').value==='author';let out='<p class="meta">'+escape(clock(e.tick))+' · '+escape(e.id)+'</p><h3>'+escape(label(e))+'</h3>';
 if(debug)out+='<p class="notice">Vue auteur : les personnages ne connaissent pas nécessairement ces faits ni leurs causes.</p>';
 const reasons=e.reason??f.reason??f.reasons??e.reasons; if(reasons)out+='<h3>Raison enregistrée</h3>'+(typeof reasons==='string'?'<p>'+escape(reasons)+'</p>':pretty(reasons));
 const decision=e.decision??f.decision;if(decision)out+='<h3>Options effectivement évaluées</h3>'+decisionTable(decision);
 out+='<details><summary>Données enregistrées dans ce point de vue</summary>'+pretty(f)+'</details>';
 const causes=e.causal_event_ids??f.causal_event_ids??e.causes??f.causes??[];const ids=Array.isArray(causes)?causes.filter(x=>typeof x==='string'):[];
 const known=new Map(D.views[$('view').value].events.map(x=>[x.id,x]));const linked=ids.map(x=>known.get(x)).filter(Boolean);
 if(linked.length){out+='<h3>Événements antérieurs accessibles</h3>';for(let i=0;i<linked.length;i++)out+='<button class="link" data-cause="'+i+'">'+escape(clock(linked[i].tick))+' · '+escape(label(linked[i]))+'</button>';}
 if(debug&&e.parents)out+='<h3>États utilisés par le mécanisme</h3>'+pretty(e.parents);
 $('detail').innerHTML=out;for(const b of $('detail').querySelectorAll('[data-cause]'))b.onclick=()=>show(linked[Number(b.dataset.cause)]);render();
}
for(const id of ['view','query','day','scope'])$(id).addEventListener('input',()=>{page=0;selected=null;$('detail').innerHTML='<p>Choisissez un événement de la chronique.</p>';render();});
$('prev').onclick=()=>{page--;render();};$('next').onclick=()=>{page++;render();};$('reset').onclick=()=>{$('query').value='';$('day').value=Math.ceil(D.hours/24);page=0;render();};render();
</script></body></html>'''
    path.write_text(template.replace("__DATA__", payload), encoding="utf-8")


def simulate_social_to_directory(output: str | Path, *, seed: str = "foyer-a", days: int = 30,
                                 actions: list | None = None, config: dict | None = None,
                                 parameters: dict | None = None) -> dict:
    from .social_life import create_social_world

    if isinstance(days, bool) or not isinstance(days, int) or days < 0:
        raise ValueError("days must be a nonnegative integer")
    out = Path(output)
    out.mkdir(parents=True, exist_ok=True)
    world = create_social_world(seed=seed, config=config, parameters=parameters)
    initial = world.snapshot()
    world.run(days * 24, actions=actions or [])
    write_json(out / "initial.json", initial)
    write_json(out / "final.json", world.snapshot())
    write_json(out / "livre.json", world.book)
    summary = world.social_summary()
    write_json(out / "summary.json", summary)
    with (out / "evenements.jsonl").open("w", encoding="utf-8") as stream:
        for event in world.events:
            stream.write(canonical_bytes(event).decode("utf-8") + "\n")
    author_events = world.observer_events(None)
    for uid in sorted(world.persons):
        write_json(out / ("observations_" + uid + ".json"), world.observer_events(uid))
    write_reader(out / "chronique.html", world)
    lines = ["# Chronique sociale exécutée", "", f"Graine : `{seed}`. Durée : {days} jours de simulation horaire.", "",
             "Les horaires, profils et paramètres sont des conventions de scénario. Les événements ci-dessous proviennent de l'exécution ; la vue complète inclut des faits inconnus de certains personnages.", "",
             "## Résumé mécanique", "", "```json", json.dumps(summary, ensure_ascii=False, indent=2), "```", "",
             "## Événements de la vue auteur", "", "| Jour / heure | Acteur | Événement |", "|---|---|---|"]
    for event in author_events:
        tick = event.get("tick", 0)
        actor = world.persons.get(event.get("actor"), {}).get("name", event.get("actor") or "—")
        label = event_label(event).replace("|", "\\|").replace("\n", " ")
        lines.append(f"| J{tick // 24 + 1}, {tick % 24:02d} h | {actor} | {label} |")
    lines += ["", "Le lecteur HTML permet de sélectionner un point de vue et d'inspecter les données et causes enregistrées. Les JSON des observations sont les projections effectivement produites par le moteur.", ""]
    (out / "chronique.md").write_text("\n".join(lines), encoding="utf-8")
    return {"status": "SOCIAL_SIMULATION_EXECUTED", "seed": seed, "days": days,
            "output": str(out.resolve()), "summary": summary,
            "source_event_counts": dict(sorted(Counter(e["type"] for e in author_events).items())),
            "final_state_sha256": hashlib.sha256(canonical_bytes(world.snapshot())).hexdigest()}
