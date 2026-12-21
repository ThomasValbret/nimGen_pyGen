# Relais P11-ENGINE-05

Le DAG scellé place le lot à la fin de l’incrément V3. Le reçu s’adresse à l’intégration V3 et aux propriétaires E, I/B, H et P06. Ils peuvent reprendre les mêmes identités, unités, graines, cohortes et fenêtres, ainsi que l’ordre des occurrences dans les preuves brutes. [DAG](../../evidence/lh-run-P11-v1-2026-12-21/implementation_dag.json) · [Profils](profiles.json) · [Reçu](campaign_receipt.json)

- E fournit les personnes nommées, la filiation et les bilans de résidence et de présence. Le dénominateur démographique est un registre de personnes synthétiques. Le port `commun.membres[collectif]` reste à l’autorité d’admission et de quorum de sa propre instance.
- I/B reprend le second acte du banc de formation dans sa fenêtre, sous la version lue à l’inscription. Le score (1/2) atteint (2/3) sur activité effective. Le bras où la pratique est indisponible garde son score. La place engagée à l’année 99 est visible dans le point de reprise à 100 ans.
- P06 livre le portefeuille de référence, les pièces de réplication, le savoir corroboré, l’exposition du terminal et le service amont de l’atelier. L’atelier local utilise le dernier service publié de l’amont au début de l’intervalle suivant. Garder les campagnes P06 et ENGINE-05 comme domaines de preuve distincts. [Relais EXP-05](../capability_ports/handoff.json)
- H consomme une unité de stock d’exercice au titre du service local effectivement utilisé. Le stock, la perte et la reprise relèvent du modèle écologique P05-J H. Le titre, l’instrument, la reprise et l’activité adressée d’ENGINE-04 sont importés comme préfixe d’occurrences de leur propre monde avec leurs dates d’origine. [Relais ENGINE-04](../P11-ENGINE-04/handoff.md)
- P04/P04x et le propriétaire du mécanisme peuvent rouvrir la qualification d’une compaction en livrant une classe d’intervention et un contrat de résolution exploitables, avec versions, transfert de résidu et marges préenregistrées. La campagne utilise la résolution détaillée. Consulter le reçu EXP-07 épinglé par la vérification d’entrées.

Le prochain raccord d’exploitation requiert des sources datées pour la population réelle, des coefficients et coûts par domaine, les producteurs et mandats pour le réseau électrique et l’admission collective, ainsi qu’un contrat liant les données locales à la recherche et aux obligations institutionnelles. L’arc documentaire EXP-05 demande le contrat et les contrastes exacts décrits dans son relais.

## Rejeu

Exécuter depuis la racine d’un clone HTTPS complet sur la branche publiée. Utiliser Python 3.11 ou supérieur avec les dépendances du dépôt. Choisir un répertoire de travail neuf et exécuter les commandes en s’arrêtant à la première erreur.

```bash
set -e
a=audit/implementation/P11-ENGINE-05
g=audit/evidence/lh-run-P11-v1-2026-12-21
e=$(mktemp -d)
sha256sum -c "$a/manifest.sha256"
python -B -m audit.implementation.P11-ENGINE-05.verify_inputs > "$e/inputs-verified.json"
cmp "$e/inputs-verified.json" "$a/evidence/inputs-verified.json"
python -B "$g/scripts/compile_g5.py" --repo . --lock "$g/input_lock.json" --out "$e/g5"
python -B "$g/scripts/verify_g5.py" --package "$e/g5" --expected "$g" > "$e/g5-verify.json"
cmp "$e/g5-verify.json" "$a/evidence/g5-verify.json"
P11_ENGINE04_EVIDENCE="$e/engine04-witnesses.jsonl" python -B -m unittest discover -s tests -v
cmp "$e/engine04-witnesses.jsonl" audit/implementation/P11-ENGINE-04/witnesses.jsonl
git worktree add --detach "$e/exp05" 862d64c547b8cf0de33545d362e3a0c7a60c1a71
(cd "$e/exp05" && python -B -m unittest discover -s audit/implementation/capability_ports -p test_discriminators.py -v)
python -B -m audit.implementation.P11-ENGINE-05.campaign --out "$e/campaign" \
  --engine04-witnesses "$e/engine04-witnesses.jsonl"
for f in annual.jsonl.gz checkpoints.jsonl.gz results.json; do
  cmp "$e/campaign/$f" "$a/evidence/$f"
done
```

`annual.jsonl.gz` contient une ligne par scénario, graine, bras et année. Les événements portent un indice qui commence à zéro. L’observation à 100 ans comprend les années 0 à 99. `checkpoints.jsonl.gz` contient les états aux coupures à 100 et 200 ans. Les résultats distinguent les paires, les années de recherche financées, les années exposées et les années-site. Ils donnent le premier événement ou sa censure à chaque horizon. [Résultats](evidence/results.json)
