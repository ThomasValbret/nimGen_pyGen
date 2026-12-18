# P05-C v1 — contrôle d’intégrité et reçu de publication

L’archive originale du 16 décembre est complète sur GitHub. Les 37 fichiers du ZIP correspondent aux fichiers consultables individuellement, dont les 36 indexés par le manifeste original. Le contrôle a relu 42 entrées ZIP par CRC, vérifié l’empreinte SHA‑256 externe et exécuté le vérificateur de manifeste fourni dans une copie extraite. Les deux versions archivées de `README.md` et de `gate_receipt.json` sont conservées dans [publication_2026-12-17/original](../../publication_2026-12-17/original/).

Les pièces de référence sont [le ZIP d’origine](../../archives/Lost_Humanity_P05-C_v1.zip), [l’analyse originale](../../analysis_pass1.md), [sa copie nommée](../../LH_P05-C_personnalite-affects-et-relations_analysis_pass1_v1_2026-12-16.md), [le rapport de production](../../research_P05-C.md), [les résultats bruts](../../results/), [le manifeste original](../../manifest.json) et [le reçu de la restauration de 2026-12-17](../../publication_2026-12-17/publication_receipt.json).

Le [complément du 18 décembre](../../followup/2026-12-18/) reste partiel. Sept fichiers correspondent aux empreintes annoncées par le producteur. Le rapport, l’archive complète, la campagne et les résultats bruts complémentaires restent à récupérer. Le blob disponible pour les métriques a une empreinte différente de celle annoncée pour l’original. Les références et les empreintes exactes figurent dans [le journal de contrôle](logs/integrity.json).

Le transfert documentaire du 17 décembre compte 241 fichiers stables entre les deux commits contrôlés. Le manifeste en décrit correctement le SHA‑256 pour 238 fichiers. Les trois autres fichiers correspondent octet pour octet à leurs sources P04x épinglées. Le journal fournit les trois SHA‑256 mesurés et les 71 tailles absentes du manifeste historique. Le statut du verrou historique reste `INPUTS_UNVERIFIED` pour l’ouverture dans la session de recherche.

Les [versions amont](input_lock.json) comprennent les deux ZIP P04 v2, les pièces Git de clôture P04, la reconstruction P04x X01r–X15r, G1R et G2 v2. Le ZIP de clôture P04, les preuves brutes P04 initiales et la campagne brute P04x X01–X15 restent des lacunes d’archives. L’intégrité des pièces disponibles a été contrôlée sans relancer de campagne. La porte scientifique P05-C reste `PARTIAL`.

## Vérifier l’archive d’origine

Depuis un clone du dépôt, ces commandes extraient le ZIP dans un répertoire neuf et exécutent son vérificateur de manifeste.

```sh
verification_dir=$(mktemp -d)
git show dd7a797424ef811451219a5c419b15bd8b7ca685:audit/P05-C/v1/archives/Lost_Humanity_P05-C_v1.zip > "$verification_dir/Lost_Humanity_P05-C_v1.zip"
printf '%s\n' "efbd12eed4cda908e6bc9855e53e7004759ae7efe2b069fbf5b88bb670410c52  $verification_dir/Lost_Humanity_P05-C_v1.zip" | sha256sum --check
unzip -tq "$verification_dir/Lost_Humanity_P05-C_v1.zip"
unzip -oq "$verification_dir/Lost_Humanity_P05-C_v1.zip" -d "$verification_dir"
python -IB "$verification_dir/audit/P05-C/v1/verify_manifest.py"
```

Le [reçu final](publication_receipt.json) indique le commit du lot de vérification relu dans un dépôt Git indépendant.
