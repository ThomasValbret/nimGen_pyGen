# Lost Humanity — P07 v1 — Qualification ciblée

Complément du 19 décembre 2026 à la livraison `65ee4663a7357cd3e5dab042fee6814010727201`. Reprise additive. Le parent contient les preuves de production précédentes et la transmission de 5 740 octets telle que publiée. [Provenance du rapport attendu](analysis_pass1.provenance.json) · [Porte scientifique](gate_receipt.json) · [Décisions](decision_P07.md)

## Essayer la console

Depuis la racine du dépôt, sur la branche de qualification. Le dépôt local doit avoir récupéré les commits exacts de [l’input lock](input_lock.json). Si un commit manque, récupérer le SHA correspondant avec `git fetch --no-tags origin SHA`.

```sh
qual=audit/evidence/lh-run-P07-v1-2026-12-19-qualification
inputs=../p07-inputs-reproduction
python -B "$qual/scripts/prepare_inputs.py" "$PWD" "$inputs"
python -B "$qual/scripts/play.py" "$inputs/base" --case garde --seed p07-protocole
```

La commande `voir` affiche le point de vue. Les intentions admises avancent d’un pas. `attendre 18` déroule au plus 18 heures et s’arrête si une observation arrive. À l’heure 18, choisir une garde directe, une garde déléguée, un déplacement ou l’attente selon la prise. Utiliser `--case foyer` pour la variante aux horaires ordinaires et `--perspective travail` pour le titulaire candidat à l’emploi. Le mandat de délégation fourni pour l’essai relève de la fixture. [Protocole utilisable par Quentin](playtest_protocol.md)

## Rejouer les nouveaux contrôles

Conserver les sorties déposées. Les commandes écrivent dans un autre dossier.

```sh
parent=audit/evidence/lh-run-P07-v1-2026-12-18-production
replay=../p07-qualification-replay
mkdir -p "$replay/evidence" "$replay/results"
cp "$qual/evidence/35h-instruments-i1-i10.md" "$replay/evidence/"
python -B "$qual/scripts/reconcile.py" "$inputs" "$parent" "$replay"
python -B "$qual/scripts/experiment.py" "$inputs" "$replay"
python -B "$qual/scripts/boundaries.py" "$inputs" "$replay"
diff -q "$qual/results/checks.json" "$replay/results/checks.json"
diff -q "$qual/results/boundaries.json" "$replay/results/boundaries.json"
diff -q "$qual/results/policies.json" "$replay/results/policies.json"
```

L’essai supplémentaire n’exige aucun moteur graphique. Le banc tourne sous Python 3.12.14 et utilise le moteur SocialWorld existant, les opérateurs de référence P05-J et le store P08. Les registres lient les identités documentaires. Les quatre verbes du prototype conservent leurs liaisons internes et leurs preuves de portée, avec UID de primitive G2 ouvert.

## Relais

Veiller à la distinction entre la compatibilité des schémas, le raccord de banc et les droits des instances. Le contre-exemple de dernière place conservé dans `results/ordinary_life.json` motive un arbitrage sur la priorité métier. Les autres preuves, contrôles et limitations applicables à P08, P09, P10 et P11 sont dans [handoff.json](handoff.json).

L’original annoncé pour la passe 1 est le fichier `LH_P07_incarnation-et-jouabilite_analysis_pass1_v1_2026-12-18.md`. Dès disponibilité, vérifier le titre et sa provenance, puis utiliser le mécanisme `import-report` de l’orchestrateur si compatible. Conserver les octets et l’empreinte, ainsi que l’alias dans un dépôt additif distinct de la transmission du 17 décembre.
