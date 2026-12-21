# Relais EXP-03 vers P11-ENGINE-04

Le [contrat](contracts.json) et le [reçu](acceptance_receipt.json) qualifient le raccordement technique dans le profil de référence. Le [journal brut](witnesses.jsonl) contient les snapshots, occurrences, micro-pas, vues, refus et versions. Le [contrôle des entrées](inputs-verified.json) rattache les preuves au DAG, au verrou G5 et aux quatre reçus des branches prédécesseures. Le lot historique du 21 décembre reste le préflight de l'expérience enregistrée.

Créer `CivilReturn` avec les ports et autorités du banc approprié. Enregistrer la décision et l'effet attestés dans G avant de traiter la livraison; lire la décision et l'effet séparément dans `cases`. Consommer le reçu `receive_civil_notice` pour `civil_activity`; utiliser `civil_view` pour la vue par audience. Le reçu D expose les références à la source, à la décision, à l'effet, à la réception, au consentement et à l'attestation d'exécution. En cas de redémarrage, utiliser `source_anchor` et conserver les identifiants d'occurrence. Après un changement de version G, relire les droits et le mandat avant de soumettre une nouvelle proposition. Un rejeu identique restitue le reçu original sans débit supplémentaire.

P11-ENGINE-04 peut utiliser les interfaces et les contrastes techniques pour préparer la jonction entre procédure et continuité de service. L'activation exige encore les propriétaires d'instance G/C/D, la compétence, le droit, le mandat et le consentement imputables au second acte du délégué, les attestations de livraison et d'activité ainsi que les règles propres à la succession de service. Les critères de production restent ouverts. Le banc ne revendique aucune clôture D3 ou R2, calibration empirique, certification de production ou mesure de jouabilité humaine.

## Reproduction

Utiliser un clone HTTPS complet qui contient les révisions historiques G5, P05-J, P09 et le préflight EXP-03. Les commandes suivantes s'exécutent depuis la racine du dépôt.

```sh
a=audit/implementation/civil_return
g=audit/evidence/lh-run-P11-v1-2026-12-21
e=$(mktemp -d)
sha256sum -c "$a/manifest.sha256"
python -B -m audit.implementation.civil_return.verify_inputs > "$e/inputs-verified.json"
cmp "$e/inputs-verified.json" "$a/inputs-verified.json"
python -B "$g/scripts/verify_g5.py" --package "$g" > "$e/g5-verify.json"
cmp "$e/g5-verify.json" "$a/g5-verify.json"
P11_CIVIL_RETURN_EVIDENCE="$e/witnesses.jsonl" python -B -m unittest discover -s tests -v
cmp "$e/witnesses.jsonl" "$a/witnesses.jsonl"
```
