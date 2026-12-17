# Lost Humanity — P05-B v1 — récupération et vérification du 17 décembre 2026

La livraison métier existe déjà, complète pour son dépôt, au commit `dce7aadc10dc89043c592c9ca29936463a0a53eb`, chemin `audit/P05/P05-B/v1/`. La porte scientifique reste **PARTIAL**. Ce complément conserve intégralement le paquet sous `work/` et ajoute les preuves de récupération. Il ne remplace aucun fichier historique.

Le rapport original et son nom canonique ont chacun 39 185 octets, SHA-256 `ec02b0973d83bb1ad6ddd4e76724b61bf6662cad8bc44b60a7df2938462fbbf2`. Le titre ancien est incompatible avec `import-report` v2 : aucune réécriture du titre ni tentative d'import incompatible. La provenance originale reste dans `work/input_lock.json` (export reçu `deep-research-report (3).md`).

## Vérification réellement exécutée

Le vérificateur historique a été relu, puis exécuté avec `lh.py run`, recette et empreinte dans `recipes/verify_recipe.json` et `approval_receipt.json`. Résultat : **96/96** entrées. `gate_receipt.json` décrit uniquement cette exécution technique.

Un clone neuf téléchargé de GitHub a été comparé au reçu publié : **99/99** fichiers. L'archive originale a un CRC valide et ses **97/97** fichiers concordent avec la livraison extraite, manifeste compris. Les **51/51** références du manifeste source concordent avec leurs objets Git épinglés ; les **332/332** fichiers du ZIP G2 concordent avec le commit G2. Détails et empreintes dans `recovery/`.

Les mesures historiques sont conservées : 548/548 contrôles synthétiques, 21/21 contrôles complémentaires, 44/44 sorties rejouées bytewise et 26 ajustements. Elles n'ont pas été réexécutées lors de cette récupération : le code, les paramètres, les données et le domaine de preuve sont inchangés. Le plan du nouvel orchestrateur est KEEP. Les 548 contrôles ne sont pas 548 expériences indépendantes.

## Portée scientifique et transmission

`scientific_gate_receipt.json` distingue intégrité, synthétique, empirique, causal et jouabilité. Aucun jeu de données humain n'est ingéré dans cette livraison. Les 26 fits synthétiques ne sont pas des coefficients par défaut du jeu. Les 72 entrées d'adaptateur, les bindings d'instance, R2/D3, la composition runtime et la jouabilité humaine restent ouverts. Les interventions synthétiques démontrent seulement les propriétés de leurs fixtures. Les 4 D, 3 R et 5 A historiques sont KEEP ; aucune nouvelle loi ni décision D. G2 v2 et ses UID sont conservés, `work/g2_delta.jsonl` reste vide.

Les compléments récents P04 (`11a87803…`) et P05-I (`91a314a0…`) ont été examinés : le premier ajoute des preuves de fixture multiclés sans certification runtime, le second est un transfert documentaire. Ils ne remplacent pas les fonctions P05-B. Les documents Notion exacts consultés sont dans `recovery/notion/`.

P05-J peut utiliser les registres et preuves dans leurs limites ; il constitue un chantier distinct. Voir `handoff.json` pour les chemins effectifs et les ouvertures ciblées. `publication_receipt.json` est le reçu existant des 99 fichiers métier ; le reçu du présent complément est conservé à l'extérieur du paquet scellé pour éviter toute autoréférence de commit.

## Reproduction du contrôle

Depuis un clone authentifié contenant les commits épinglés, utiliser l'orchestrateur au commit `7eca9bb3508d4dae7f8d9f1c29e47ff810cb23ab` :

```sh
python -B lh.py run /chemin/verify_recipe.json 8abd4b35ec0077aa37538ecc125dbc0ecab37e13553281c1e12aa1f7f2ed0f5b /chemin/neuf/run
```

Le contrôle complémentaire de lecture seule s'exécute après un clone neuf de `audit/p05-b-v1-complet` et récupération des SHA de `work/source_manifest.json` dans un clone d'objets :

```sh
mkdir /chemin/neuf/recovery
python -B scripts/verify_recovery.py /chemin/clone-neuf /chemin/clone-objets /chemin/neuf/recovery
```

Pour le rejeu historique éventuel, suivre `work/README.md` dans une destination neuve ; aucune calibration à relancer pour cette récupération. Publication du complément par `review`, `publish` et `verify-publication` sur une branche neuve `audit/lh-run-P05-B-v1-verification-20261217`, sans modification de main.
