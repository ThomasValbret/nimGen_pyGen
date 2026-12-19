# Lost Humanity — P08 v2 — Production et vérification du 19 décembre 2026

Le rapport intégral de passe 1 v2 fourni dans le fil est conservé sous ses deux noms. Le reçu d’import fixe la capture et son SHA‑256. Le rapport historique v1 et le paquet v2 initial restent accessibles à leurs commits respectifs. [Rapport v1](https://github.com/ThomasValbret/nimGen_pyGen/blob/0ebdec19490e712d6ba10abae07168f561ba487d/audit/evidence/lh-run-P08-v1-2026-12-18/analysis_pass1.md) · [Paquet v2 initial](https://github.com/ThomasValbret/nimGen_pyGen/tree/7dc8988f7d4a9c2351cd52c7734c1c22a1a53d81/audit/evidence/lh-run-P08-v2-2026-12-19)

Le dépôt complémentaire regroupe trois preuves. Le rejeu complet de la campagne initiale reprend ses 144 contrôles, dont 15 interruptions locales, les circuits P05‑J, les relais P06 et P07, l’enquête tardive et les horizons à deux sujets. Le protocole complémentaire compare diff et delta de frontière avec un même index et un même checkpoint, sur 96 paires. Il ajoute un test de concurrence au marché et la matrice Nim GCC/Clang. Le rejeu de l’export 19 P05‑F vérifie séparément le mandat effectif contre le témoin mis en cache. [Rejeu complet](evidence/parent_replay/) · [Données complémentaires](evidence/raw/) · [Témoins de source](evidence/source_witnesses/)

Le CSV à la racine contient les 12 cellules du complément. Les CSV des deux exécutions du protocole initial sont conservés sous `evidence/parent_replay/`. Les temps de production du delta, d’engagement et de reprise sont étagés. Les limites expérimentales utiles à P09 figurent dans `gate_receipt.json`.

## Rejouer

Dans un checkout dédié, récupérer le commit `ba70ba3ffc697fbdaaebcec69f54d598b99a8665` de l’orchestrateur, puis importer `refs/heads/p08-v2-verification-source` depuis `evidence/verification_harness.bundle`. Utiliser Python 3.12.14 et Nim 2.2.6. Pour exercer les deux classes de compilateurs, rendre GCC et Clang accessibles dans le PATH. Les versions et l’origine des paquets Clang sont dans `evidence/tools/` et `evidence/raw/environment.json`. Le préenregistrement `workload_profiles.json` reprend les octets du protocole du bundle.

```sh
git fetch /chemin/evidence/verification_harness.bundle refs/heads/p08-v2-verification-source
sha256sum /chemin/evidence/recipe.json
python -B audit/orchestrator/lh.py run /chemin/evidence/recipe.json 38c1f8fd67b4219b01b443c30d53279ab3ab4b0057f636637ac9f0b958939a07 /chemin/run-neuf
python -B /chemin/scripts/verify.py /chemin/paquet /chemin/paquet-v2-initial
```

Le script de vérification contrôle les deux copies du rapport, le manifeste et les projections déterministes. Les durées, allocations mémoire et ordres nativement concurrents ont leur propre périmètre de comparaison. Le reçu extérieur de publication est sous `audit/orchestrator-receipts/P08-v2-verification-2026-12-19/publication_receipt.json` sur la branche dédiée.
