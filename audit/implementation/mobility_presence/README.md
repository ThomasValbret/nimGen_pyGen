# EXP-04 · Transport et migration

Le lot ajoute une lecture des bilans de présence et de résidence et étend la validation du trajet H/E livré par ENGINE-01. Le banc crée un checkpoint P08 en transit, rouvre le journal et compare toute la chaîne à une exécution continue. Après une panne qui suit le commit H et précède le commit E, il vérifie que la réception E peut être rejouée une seule fois.

L’activation reste bloquée dans l’instance cible. Les [contrats](contracts.json) détaillent les engagements H, les autorités, la reprise et la règle d’établissement attendus. Le [reçu](acceptance_receipt.json) distingue les résultats du banc de la relecture historique d’un établissement P09. Le [relais](handoff.json) donne à IMP-02 les interfaces et témoins réutilisables.

## Reproduction

Depuis la racine d’un clone, récupérer les révisions externes de `contracts.json` dont le clone ne dispose pas. Par exemple, `git fetch origin <commit>` permet de lire une source de preuve sans changer de branche. Exécuter avec un répertoire de résultats neuf.

```sh
a=audit/implementation/mobility_presence
g=audit/evidence/lh-run-P11-v1-2026-12-21
run=$(mktemp -d ./exp04-check.XXXXXX)
sha256sum -c "$a/manifest.sha256"
PYTHONPATH=. python -B "$a/verify_inputs.py" > "$run/inputs-verified.json"
cmp "$a/inputs-verified.json" "$run/inputs-verified.json"
python -B "$g/scripts/verify_g5.py" --package "$g" > "$run/g5-verify.json"
cmp "$a/g5-verify.json" "$run/g5-verify.json"
EXP04_WITNESSES="$run/witnesses.jsonl" python -B -m unittest discover -s tests -p test_g5_mobility_presence.py -v
cmp "$a/witnesses.jsonl" "$run/witnesses.jsonl"
python -B -m unittest discover -s tests -v
```

Le test du départ sans permission exerce le registre G d’ENGINE-01. Pour l’établissement, le banc conserve l’arrivée et refuse l’action indisponible. Le contraste d’instance N4 reste à exécuter avec une règle et un mandat sourcés.
