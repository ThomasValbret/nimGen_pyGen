"""Read-only, offline exploration of exported world states (author view).

This module does not run the simulation, infer missing facts, merge identities,
or grant a player access to hidden information. It accepts a JSON snapshot and
keeps the original source text for download. Numerical leaves are rendered by
Python as text so browser Number rounding cannot change large integer values.
"""
from __future__ import annotations

import argparse
import hashlib
import html
import json
from pathlib import Path
from typing import Any


def _pairs(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key!r}")
        result[key] = value
    return result


def _nonfinite(value: str) -> None:
    raise ValueError(f"non-finite JSON value: {value}")


def read_snapshot(raw: bytes) -> dict[str, Any]:
    value = json.loads(raw.decode("utf-8"), object_pairs_hook=_pairs,
                       parse_constant=_nonfinite)
    if not isinstance(value, dict):
        raise ValueError("a snapshot must be a JSON object")
    return value


def child_pointer(parent: str, key: str | int) -> str:
    return parent + "/" + str(key).replace("~", "~0").replace("/", "~1")


def resolve_pointer(value: Any, pointer: str) -> Any:
    """Resolve an RFC 6901 pointer, rejecting malformed escapes and indices."""
    if pointer == "":
        return value
    if not isinstance(pointer, str) or not pointer.startswith("/"):
        raise ValueError("expected an empty pointer or a leading slash")
    current = value
    for token in pointer[1:].split("/"):
        decoded, index = "", 0
        while index < len(token):
            if token[index] != "~":
                decoded += token[index]
                index += 1
            else:
                if index + 1 == len(token) or token[index + 1] not in "01":
                    raise ValueError("invalid JSON pointer escape")
                decoded += "~" if token[index + 1] == "0" else "/"
                index += 2
        if isinstance(current, dict):
            current = current[decoded]
        elif isinstance(current, list):
            if (not decoded.isascii() or not decoded.isdecimal()
                    or (len(decoded) > 1 and decoded.startswith("0"))):
                raise ValueError("invalid array index")
            current = current[int(decoded)]
        else:
            raise ValueError("pointer traverses a scalar")
    return current


def make_payload(raw: bytes, *, source_label: str = "snapshot.json",
                 declared_ref: str | None = None) -> dict[str, Any]:
    """Index every node without reducing, rewriting or interpreting its state."""
    snapshot = read_snapshot(raw)
    nodes: list[dict[str, Any]] = []
    entities: list[dict[str, str]] = []
    scalar_count = 0

    def visit(value: Any, pointer: str, key: str) -> None:
        nonlocal scalar_count
        node: dict[str, Any] = {"pointer": pointer, "key": key}
        if isinstance(value, (dict, list)):
            pairs = value.items() if isinstance(value, dict) else enumerate(value)
            pairs = list(pairs)
            node.update(kind="object" if isinstance(value, dict) else "array",
                        children=[{"key": str(k), "pointer": child_pointer(pointer, k)}
                                  for k, _ in pairs], count=len(pairs))
            nodes.append(node)
            for k, item in pairs:
                visit(item, child_pointer(pointer, k), str(k))
        else:
            scalar_count += 1
            kind = ("null" if value is None else "boolean" if isinstance(value, bool)
                    else "string" if isinstance(value, str) else "number")
            node.update(kind=kind, text=json.dumps(value, ensure_ascii=False,
                                                  allow_nan=False))
            if isinstance(value, str):
                node["string_value"] = value
            nodes.append(node)

    visit(snapshot, "", "(racine)")
    # These are source collection names, NOT inferred organizational layers.
    for collection in ("persons", "objects", "households", "buildings", "institutions", "polities"):
        items = snapshot.get(collection)
        if not isinstance(items, dict):
            continue
        for key, record in items.items():
            if not isinstance(record, dict):
                continue
            label = next((record[field] for field in ("name", "label", "title")
                          if isinstance(record.get(field), str)), "")
            entities.append({"collection": collection, "key": str(key), "label": label,
                             "pointer": child_pointer(child_pointer("", collection), key)})
    return {
        "format": "LH.observatory.export.v1", "view": "AUTHOR_FULL_STATE",
        "warning": "Vue auteur complète, pas une vue de joueur ni une preuve de complétude des six couches.",
        "source": {"label": source_label, "sha256": hashlib.sha256(raw).hexdigest(),
                   "declared_ref": declared_ref, "reference_verified_by_tool": False},
        "nodes": nodes, "entities": entities, "scalar_count": scalar_count,
        "source_text": raw.decode("utf-8"),
    }


STYLE = """
body{font-family:system-ui,sans-serif;max-width:1100px;margin:2rem auto;padding:0 1rem;line-height:1.5}
input{padding:.5rem;max-width:95%;width:32rem}button{padding:.45rem;margin:.2rem;cursor:pointer}
pre{white-space:pre-wrap;overflow-wrap:anywhere;padding:1rem;border:1px solid}code{overflow-wrap:anywhere}
li{margin:.4rem 0}.notice{border:2px solid;padding:1rem}#results{max-height:24rem;overflow:auto}
details{margin:1rem 0}label{display:block;margin-top:1rem}
""".strip()
SCRIPT = r"""
'use strict';
const data=JSON.parse(document.getElementById('payload').textContent);
const nodes=new Map(data.nodes.map(n=>[n.pointer,n]));
const el=id=>document.getElementById(id);
let matches=[],offset=0,current='';
function button(text,fn){const b=document.createElement('button');b.textContent=text;b.addEventListener('click',fn);return b;}
function show(pointer){
 const n=nodes.get(pointer);if(!n){el('status').textContent='Chemin absent de cet export.';return;}
 current=pointer;el('pointer').value=pointer;el('status').textContent=n.kind+(n.children?' · '+n.count+' entrées':'');
 el('value').textContent=n.text===undefined?'Conteneur : les enfants sont accessibles ci-dessous.':n.text;
 const list=el('children');list.replaceChildren();
 for(const c of n.children||[]){const row=document.createElement('li');row.append(button(c.key,()=>show(c.pointer)));list.append(row);}
}
function drawMatches(){
 el('results').replaceChildren();
 for(const n of matches.slice(offset,offset+100)){
  const row=document.createElement('li');row.append(button(n.pointer||'(racine)',()=>show(n.pointer)));
  const text=document.createElement('span');text.textContent=' '+(n.text===undefined?n.kind:n.text);row.append(text);el('results').append(row);
 }
 el('search-count').textContent=matches.length+' correspondances · '+(matches.length?offset+1:0)+'–'+Math.min(offset+100,matches.length);
 el('previous').disabled=offset===0;el('next').disabled=offset+100>=matches.length;
}
el('search').addEventListener('input',()=>{
 const q=el('search').value.toLocaleLowerCase();offset=0;
 matches=q?data.nodes.filter(n=>(n.pointer+' '+(n.text||'')).toLocaleLowerCase().includes(q)):[];drawMatches();
});
el('previous').addEventListener('click',()=>{offset=Math.max(0,offset-100);drawMatches();});
el('next').addEventListener('click',()=>{offset+=100;drawMatches();});
el('go').addEventListener('click',()=>show(el('pointer').value));
el('root').addEventListener('click',()=>show(''));
el('parent').addEventListener('click',()=>show(current.slice(0,current.lastIndexOf('/'))));
el('references').addEventListener('click',()=>{
 const n=nodes.get(current);const target=n.string_value===undefined?n.key:n.string_value;
 matches=data.nodes.filter(v=>v.string_value===target);offset=0;drawMatches();
 el('search').value='';el('status').textContent='Valeurs textuelles exactement égales à '+target+' ; correspondance lexicale, pas preuve de relation sémantique.';
});
for(const entity of data.entities){
 const row=document.createElement('li');row.append(button(entity.collection+' / '+entity.key+(entity.label?' · '+entity.label:''),()=>show(entity.pointer)));el('entities').append(row);
}
el('download').addEventListener('click',()=>{
 const url=URL.createObjectURL(new Blob([data.source_text],{type:'application/json;charset=utf-8'}));
 const a=document.createElement('a');a.href=url;a.download='snapshot-source.json';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
});
show('');drawMatches();
""".strip()


def render_html(raw: bytes, *, source_label: str = "snapshot.json",
                declared_ref: str | None = None) -> str:
    payload = make_payload(raw, source_label=source_label, declared_ref=declared_ref)
    # All user-controlled text is either HTML-escaped or in a non-executable JSON
    # block. JS renders with textContent, never innerHTML. No network resources.
    wire = json.dumps(payload, ensure_ascii=False, allow_nan=False)
    for old, new in (("&", "\\u0026"), ("<", "\\u003c"), (">", "\\u003e"),
                     ("\u2028", "\\u2028"), ("\u2029", "\\u2029")):
        wire = wire.replace(old, new)
    import base64
    def digest(text: str) -> str:
        return base64.b64encode(hashlib.sha256(text.encode()).digest()).decode()
    csp = ("default-src 'none'; script-src 'sha256-" + digest(SCRIPT)
           + "'; style-src 'sha256-" + digest(STYLE) + "'; base-uri 'none'; form-action 'none'")
    return f'''<!doctype html>
<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="{html.escape(csp, quote=True)}">
<title>Lost Humanity — Observatoire d'état</title><style>{STYLE}</style></head>
<body><h1>Observatoire d'état — vue auteur</h1>
<p class="notice">{html.escape(payload['warning'])} Aucune loi n'est modifiée. Les données absentes ne sont pas inventées ; les unités et alias ne sont pas harmonisés automatiquement.</p>
<p>Source : <code>{html.escape(source_label)}</code><br>SHA-256 : <code>{payload['source']['sha256']}</code><br>
Référence déclarée, non vérifiée par cet outil : <code>{html.escape(declared_ref or 'non renseignée')}</code><br>
{len(payload['nodes'])} nœuds, {payload['scalar_count']} valeurs élémentaires.</p>
<button id="download">Télécharger l'état source</button>
<details><summary>Entrées des collections d'entités présentes</summary><ul id="entities"></ul></details>
<label for="search">Rechercher dans tous les chemins et toutes les valeurs</label><input id="search" type="search">
<p id="search-count"></p><button id="previous">Précédentes</button><button id="next">Suivantes</button><ul id="results"></ul>
<label for="pointer">Chemin JSON Pointer — vide pour la racine</label><input id="pointer"><button id="go">Ouvrir</button>
<button id="root">Racine</button><button id="parent">Parent</button><button id="references">Occurrences textuelles exactes</button>
<p id="status" role="status"></p><pre id="value"></pre><ul id="children"></ul>
<script type="application/json" id="payload">{wire}</script><script>{SCRIPT}</script></body></html>'''


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshot", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--declared-ref", help="Source revision, displayed as a declaration, not independently verified")
    parser.add_argument("--view", choices=("author",), default="author",
                        help="Only explicit author access is implemented. No player projection is fabricated.")
    args = parser.parse_args(argv)
    try:
        raw = args.snapshot.read_bytes()
        page = render_html(raw, source_label=args.snapshot.name, declared_ref=args.declared_ref)
        with args.output.open("x", encoding="utf-8") as handle:
            handle.write(page)
    except (OSError, ValueError, RecursionError) as error:
        parser.exit(2, f"Observatoire : {error}\n")
    print(json.dumps({"status": "EXPORTED_AUTHOR_VIEW", "output": str(args.output),
                      "source_sha256": hashlib.sha256(raw).hexdigest()}, ensure_ascii=False))


if __name__ == "__main__":
    main()
