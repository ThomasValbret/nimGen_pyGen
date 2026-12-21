# Relais EXP-01

Le [contrat](contracts.json) et le [reçu](acceptance_receipt.json) consignent le garde-fou G4-D04 validé dans `SocialWorld` et les prémisses d’activation de la vacance disputée. Le cas disputé produit `EmploymentContention` avant toute mutation. Le refus couvre le lot et l’échéance entière. Une demande future reste en file jusqu’à son échéance et conserve ce comportement après reprise à partir d’un snapshot.

- **P07 et propriétaire de l’emploi.** Fournir la source versionnée de PREF-01, le traitement des égalités, la fenêtre et l’échéance de décision, la progression et le sort des demandes pendantes. Déclarer la vacance, l’UID stable de l’action d’instance et le mandat des autorités d’admission, de capacité et de commit. Le banc P07 conserve son UID de fixture `p07_fixture:8bc884657295814bf5699134`. `p02:61036a79ac3ab647` identifie l’offre d’emploi au catalogue.
- **Intégration et IMP-02.** Consommer le statut `BLOCKED_PRECONDITIONS` pour l’activation contestée. Le banc de référence conserve l’emploi ordinaire. Les ports D/G et `WorldPorts` d’ENGINE-01 apportent le patron versionné d’admission et de reçu. L’essai `engine01_boundary` vérifie qu’un créneau D autorisé par G laisse `social.job_join` sans route d’engagement.
- **Consommateurs de la qualification D2.** Réutiliser les deux axes indépendants du [banc brut](witnesses.jsonl) pour le futur contraste. Le [contre-exemple rejoué](legacy-witnesses.jsonl) montre le changement de titulaire quand seuls les noms de transport sont échangés dans l’ancien chemin. Le préenregistrement P07 reste la référence pour fixer l’oracle métier et l’échéance avant d’essayer priorités, égalité et reprise des candidatures soumises à une politique.

## Relecture

Depuis la racine d’un checkout de la branche EXP-01, récupérer les révisions externes aux ancêtres directs, puis vérifier les entrées, la couverture du manifeste, les témoins et la suite.

```sh
git fetch --no-tags origin \
  db7a3280da4c66b059a2ab37dd3884eab50bb31d \
  fbc61186086e2ac2f96e385be7e7a15631e17f28 \
  edfc153789c692d519543bba7b70b190cb751e46 \
  0dc70931f74758664d29ddd1b7a507c589bfb422 \
  eb6d22b5770553a0585dac032b0dd1ff97376705
python -B audit/implementation/employment/verify_inputs.py
python -B audit/evidence/lh-run-P11-v1-2026-12-21/scripts/verify_g5.py \
  --package audit/evidence/lh-run-P11-v1-2026-12-21
sha256sum -c audit/implementation/employment/manifest.sha256
```

Définir un chemin absent pour les témoins régénérés. Le fichier se remplit à mesure que le banc passe les assertions.

```sh
P11_EMPLOYMENT_EVIDENCE=/chemin/neuf/exp-01-witnesses.jsonl \
  python -B -m unittest discover -s tests -v
cmp /chemin/neuf/exp-01-witnesses.jsonl audit/implementation/employment/witnesses.jsonl
```
