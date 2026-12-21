# Relais IMP-02 vers P11-ENGINE-04

La branche `audit/lh-impl-P11-IMP-02-v1` livre `WorldServices` et le profil de référence `LH.P11-IMP-02.world-services-reference.v1`. Sa base `0af88b741cb44f0a2bd0597bc92176a44bcdd879` réunit les reçus EXP-09A et EXP-04. EXP-09A contient ENGINE-02. Les voici avec leurs portées dans [les entrées vérifiées](inputs-verified.json).

## Raccord utilisable

Construire le profil avec le `D.social` et le registre G d’EXP-09A, un propriétaire H.service, son logement achevé, son contrat physique et la liste d’offres dont il conditionne l’exécution. Le [cas exécutable](../../../tests/test_g5_world_services.py) fournit les données de référence. L’hôte authentifie les acteurs et transmet les commandes versionnées au journal (proposition, résolution, engagement).

Le propriétaire du service engage `services.set_conditions` avec un mandat du registre. Les reçus D d’admission et d’exécution d’une offre raccordée identifient la lecture H et l’occurrence source quand elle existe. `dwelling` expose à l’hôte l’intersection entre inventaire achevé et service disponible, ainsi que l’occupation établie par le domicile D. `services.inspect` inscrit un relevé avec présence au domicile et mandat, visible à l’acteur via `observe` à sa date. L’acquittement passe par `notify`. `household_view` projette les événements P07 visibles du personnage à la tête courante, filtrés aux témoins.

L’interruption de 18 h à 19 h laisse la routine avancer jusqu’au créneau. Au créneau l’absence de service refuse le pas qui exécuterait le film lié. Le logement reste occupé, les engagements et les comptes sont conservés. Le rétablissement au même créneau permet une seule exécution. Le banc mesure la puissance et l’accès en amont du logement. L’effet physiologique, la reprise après un créneau dépassé et l’allocation concurrente de logement demandent chacun leurs preuves et autorités.

Le circuit H/E d’EXP-04 tourne dans le même journal avec ses deux personnes distinctes du foyer P07. Toute jonction des identités P07 et E demande un raccord explicite, puis un mandat et un producteur qualifiés pour l’établissement. La succession et le transfert de dette demandent la décision d’un registre compétent et un contrat de reprise par instrument. P11-ENGINE-04 peut reprendre la lecture H versionnée, les observations datées et les dénominateurs du banc. Son autre prérequis, EXP-03, conserve son propre reçu. Voir [les contrats](contracts.json) et [le reçu](acceptance_receipt.json).

## Rejeu

Utiliser un clone HTTPS complet et Python 3.11 ou supérieur avec les dépendances du dépôt. Choisir un répertoire neuf et inscriptible pour les sorties de rejeu, puis lancer depuis la racine.

```bash
a=audit/implementation/world_services
g=audit/evidence/lh-run-P11-v1-2026-12-21
evidence=$(mktemp -d)
sha256sum -c "$a/manifest.sha256"
python -B "$a/verify_inputs.py" > "$evidence/inputs.json"
cmp "$evidence/inputs.json" "$a/inputs-verified.json"
python -B "$g/scripts/compile_g5.py" --repo . --lock "$g/input_lock.json" --out "$evidence/g5"
python -B "$g/scripts/verify_g5.py" --package "$evidence/g5" --expected "$g" > "$evidence/g5.json"
cmp "$evidence/g5.json" "$a/g5-verify.json"
P11_WORLD_SERVICES_EVIDENCE="$evidence/witnesses.jsonl" \
P11_WORLD_SERVICES_TIMINGS="$evidence/timings.jsonl" \
  python -B -m unittest discover -s tests -p test_g5_world_services.py -v
cmp "$evidence/witnesses.jsonl" "$a/witnesses.jsonl"
python -B "$a/summarize.py" results "$evidence/witnesses.jsonl" > "$evidence/results.json"
cmp "$evidence/results.json" "$a/results.json"
python -B "$a/summarize.py" load "$evidence/timings.jsonl" > "$evidence/load.json"
python -B -m unittest discover -s tests -v
```

[Les résultats](results.json) distinguent la paire usuelle, la censure à droite et les cas de stress. [Les mesures locales](load.json) contiennent les coûts CPU et écoulé des tentatives et la taille du fichier SQLite aux points d’arrêt. Les conditions de mesure sont dans [l’environnement](measurement-environment.json). Les durées varient entre rejeux. Chaque groupe conserve son effectif et son unité. Les observations et acquittements ont des témoins, avec des coûts qui restent à mesurer.
