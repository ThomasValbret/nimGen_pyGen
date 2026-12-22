# nimGen_pyGen

Prototype Python de monde procédural **worldfit 0.3.0**, transféré le 14 décembre 2026. Le code de simulation, les configurations et les tests sont ceux de la livraison vérifiée ; ce transfert ne réalise pas encore un portage en Nim.

## Démarrage

Pour jouer et reprendre le profil foyer de Lost Humanity, lancer `python -m worldfit play --db foyer.sqlite` depuis la racine du dépôt. [Démarrage, reprise et parcours navigateur](docs/integration/produit-v1/lancement.md).

Avec Python 3.11 ou ultérieur, depuis la racine du dépôt :

```bash
python -m worldfit chronicle --seed foyer-a --days 30 --output results/social/manual
python audit_social.py --output results/social/my_audit
```

Ouvrir ensuite `results/social/manual/chronique.html` dans un navigateur. Les modes de jeu utilisent la bibliothèque standard ; l'atelier d'ajustement historique et l'audit `--full` demandent les dépendances indiquées dans `pyproject.toml`.

## Livrables conservés

- [Rapport de livraison sociale](results/social/release/rapport_livraison.md).
- [Reçu de vérification : 135 tests et 20 contrôles de campagne](results/social/release/verification.json).
- [Contrat de causalité et limites](docs/causalite_sociale.md).
- [Archive complète de la livraison](artifacts/releases/atelier_relations_social_2026-12-14.zip), avec les sept traces intégrales et leurs lecteurs HTML.
- [Provenance du transfert](docs/transfert_2026-12-14.md).

Les sources, données, recettes, tests, modèles et rapports sont directement versionnés. Les gros états et journaux sociaux générés sont conservés sans modification dans l'archive complète ; les résumés, livres, comparaisons et chroniques Markdown restent directement consultables dans `results/social/release/campaign`.

Pour retrouver toutes les traces et le lecteur déjà calculé :

```bash
python -m zipfile -e artifacts/releases/atelier_relations_social_2026-12-14.zip replay_archive
```

Ouvrir `replay_archive/atelier_relations/results/social/release/campaign/baselines/7c0a5eb51ea6/chronique.html`.

## Documentation de l'atelier importé

## Version 0.3.0 — interactions situées et chronique causale

Le mode social ajoute des horaires, tâches communes, relations adressées, rendez-vous réciproques, observations, déclarations, enquêtes et engagements familiaux. Le vol dans le mode village est corrigé : le bénéfice dépend du bien utile encore manquant, de la quantité accessible et des coûts ; un besoin ordinaire n'ouvre plus l'exception normative réservée à l'urgence corporelle critique.

Depuis les sources, avec Python 3.11 ou ultérieur et sans dépendances supplémentaires pour les modes de jeu :

```bash
python -m worldfit chronicle --seed foyer-a --days 30 --output results/social/manual
python audit_social.py --output results/social/my_audit
```

Ouvrir ensuite `results/social/manual/chronique.html` dans un navigateur. Ce lecteur hors ligne permet de choisir le point de vue d'une personne ou la vue auteur, de suivre les événements et d'examiner les causes et options réellement enregistrées. Il lit une trace ; il ne contrôle pas directement la partie.

`chronicle` accepte `--config @foyer.json`, `--parameters @parametres.json` et `--actions @actions.json`. La configuration complète du cas F/H/A est `data/game/social_household.json`. Les hypothèses et origines des paramètres sont dans `data/game/social_parameters.json`. Les premières racines du scénario (famille, dispositions, postes, ressources) sont choisies ; la liaison et la découverte ne sont pas injectées comme événements futurs.

Exemple : le collègue refuse une relation. Les deux personnes peuvent encore travailler ensemble ; ce refus doit empêcher une relation intime réciproque.

```bash
python -m worldfit chronicle --seed foyer-a --days 30 --actions '[{"tick":0,"kind":"social.consent","actor":"person-0002","target":"person-0000","allowed":false}]' --output results/social/refus
```

Les primitives propres au mode sont `social.job_join` (candidature soumise aux conditions du poste), `social.change_schedule`, `social.consent`, `social.ask`, `social.check_exit`, `social.follow`, `social.confront`, `social.disclose`, `social.childcare` et `social.support`. `social.change_values` est une intervention d'auteur sur les dispositions, distincte des pouvoirs ordinaires d'un personnage. Les primitives héritées admises sont validées explicitement ; une primitive non prise en charge est refusée avant écriture du livre.

Les preuves de cette version se trouvent dans `results/social/release` et `results/theft`. L'audit par défaut exécute les tests de jeu ; `--full` ajoute les tests de l'atelier empirique et demande ses dépendances NumPy/SciPy. Le contrat de conception est dans `docs/causalite_sociale.md`.

La livraison du 14 décembre contient les traces complètes de la nouvelle campagne sociale et les reçus de correction du vol. Les rapports synthétiques de `results/game` sont conservés comme historique du 13 décembre ; leurs volumineuses traces brutes restent dans l'archive précédente. Les essais sociaux intermédiaires sont exclus. Le manifeste de la livraison source est conservé dans `artifacts/releases/atelier_relations_social_2026-12-14.sha256` ; il décrit le contenu intégral de l’archive, et non uniquement les fichiers décompressés dans ce dépôt.

**Portée du mode social :** il réutilise personnes, comptes, stocks, physiologie, livre et horloge du noyau ; sa politique de routines remplace le choix libre d'activités du village. Il ne valide pas les 153 liaisons dans chacune des nouvelles interactions. Emploi, logement et garde institutionnelle sont des ports collectifs explicites. Les variables de jeu et conditions choisies ne sont pas des données psychologiques mesurées.

**Versions des sauvegardes :** le noyau corrigé utilise `individual-game-prototype-2`, le mode social son propre identifiant de version. Les anciens checkpoints ne sont pas chargés silencieusement sous une autre loi d'évolution. L'archive du 13 décembre reste une livraison historique distincte ; ses anciens résultats ne certifient pas les sources modifiées de cette version.

## Atelier individuel et empirique conservé

**L'atelier comprend désormais un simulateur individuel de jeu et son automate d'expérimentation.** Le modèle relie les habitants, leurs états corporels, leurs activités, leurs relations et leur environnement, avec décisions, contention, effets différés et livre des interventions. Les coefficients du prototype sont des choix de jeu explicites. Le lot historique d'ajustement sur données publiées est également conservé.

Les résultats de la **simulation reliée** sont dans [`results/game/rapport_simulation.md`](results/game/rapport_simulation.md), [`results/game/campaign.json`](results/game/campaign.json) et [`results/game/verification.json`](results/game/verification.json). Les 158 liaisons et leurs témoins sont exportés en JSON et CSV. Les résultats historiques de **l'ajustement empirique**, qui ne sont pas une preuve de couverture du jeu, restent dans [`results/summary.json`](results/summary.json) et [`results/catalogue_status.json`](results/catalogue_status.json). Les 95 anciens contrats non clos de cet atelier ne doivent pas être confondus avec le statut des approximations de jeu nouvellement raccordées.

## Simuler immédiatement

Depuis les sources, avec Python 3.11 ou ultérieur ; le simulateur et son automate utilisent uniquement la bibliothèque standard :

```bash
python -m worldfit simulate --seed village-a --population 40 --steps 168 --output results/game/manual
python audit_individu.py --output results/game
```

`simulate` écrit état initial, état final, livre, événements, trajectoire et projections des 158 variables. `audit_individu.py` lance les tests indépendants, puis les expériences contrefactuelles sur plusieurs graines. Son statut concerne la couche individuelle et ses ports collectifs : les cinq autres couches et la commutation fin/grossier ne sont pas certifiées.

Scénarios disponibles : `village`, `shortage`, `outbreak`, `attachment`, `conflict`. Le pas représente une heure simulée. La population est synthétique ; ce n'est pas une reconstruction du monde réel de 2030.

Exemple d'intervention avec transport explicite :

```bash
python -m worldfit simulate --scenario shortage --steps 72 --actions '[{"tick":0,"kind":"repair_channel"},{"tick":0,"kind":"deliver_water","amount":72000,"delay":6}]' --output results/game/livraison_eau
```

Les quantités de cet exemple sont des conventions de test : eau en ml, nourriture/énergie en kJ, monnaie en jetons. L'apport est enregistré comme entrée au périmètre comptable et voyage avant d'être accessible. Les entrées s'écrivent dans le livre ; elles ne changent pas la graine.

Pour assigner une activité à une personne :

```bash
python -m worldfit simulate --steps 48 --actions '[{"tick":0,"actor":"person-0000","kind":"assign","activity":"learn"}]' --output results/game/apprentissage
python -m worldfit links --output results/game/individual_links.json
```

Les paramètres se trouvent dans `data/game/default_parameters.json`, `data/game/schema_game.json` et les scénarios dans `data/game/scenarios.json`. Les fichiers de paramètres ne deviennent pas des valeurs empiriques parce que les contrôles du moteur passent. Les valeurs d'une projection gardent leur domaine : fraction exacte pour un indice normalisé, dictionnaire/record pour les domaines indexés et structures relationnelles.

## Installation

Depuis le dossier contenant `pyproject.toml`, avec Python **3.11 ou ultérieur** :

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e .
python -m worldfit --help
```

Le projet déclare `numpy==2.3.5` et `scipy==1.17.0` pour les ajustements ; le système de construction utilise `setuptools>=68`. Les versions réellement utilisées sont enregistrées dans les rapports d'ajustement et les modèles. L'installation peut nécessiter un accès réseau ; les commandes ci-dessous travaillent ensuite sur les données locales fournies.

Deux formes d'appel sont disponibles après installation : `python -m worldfit` et `worldfit`. Les exemples utilisent la première. Les commandes `evaluate` et `sample` importent seulement le runtime et la bibliothèque standard Python ; depuis les sources, elles fonctionnent aussi sans installation des dépendances scientifiques. La régénération optionnelle des extractions INSEE à partir du classeur utilise `openpyxl`, qui n'est pas nécessaire pour exécuter le lot à partir des CSV fournis.

## Commandes de calibrage et d’évaluation

### `run` — reconstruire le lot

```bash
python -m worldfit run --data ./data --output ./results_replay
```

Cette commande régénère d’abord le catalogue depuis les choix sémantiques versionnés, puis ajuste les sorties du lot une par une, compile les équations FAO et les tables INSEE/PATH, contrôle les quantiles et produit modèles, rapports, manifeste et journal. Le répertoire distinct `results_replay` permet de conserver l'exécution livrée. Les paramètres `--data` et `--output` peuvent être omis ; les chemins par défaut sont les dossiers `data` et `results` du projet.

Pour ajouter des fiches de sortie JSON au lot :

```bash
python -m worldfit run --data ./data --output ./results_extended --jobs-dir ./my_jobs
```

Chaque fichier `*.json` de `my_jobs` contient une fiche ou une liste de fiches. Le champ `data_file` de chaque fiche est résolu relativement à `--data`. Cette racine doit aussi contenir les données standard du lot. Les identifiants doivent être distincts ; les dépendances déclarées sont ordonnées avant calcul et les cycles sont refusés.

`run` reconstruit tout le lot ; les sorties précédemment ajustées sont utilisées comme contraintes gelées lorsqu'une sortie suivante en dépend. Les échecs individuels sont enregistrés dans `job_failures.json` et, le cas échéant, dans `rejected/`. Le statut de lot devient `FITTING_BATCH_PARTIAL` et la commande sort avec le code 2 si une fiche d’ajustement échoue, tout en conservant les résultats acceptés. Les blocages structurels du catalogue restent un registre distinct.

### `fit` — ajuster une seule sortie

```bash
python -m worldfit fit ./recipes/empirical/insee1990_mean.json --data ./data --output ./results_replay
```

Cette commande traite la fiche indiquée et conserve les autres modèles sans les réentraîner. Elle écrit le modèle dans `models/<id>.json`, son rapport dans `fits/<id>.json`, actualise le manifeste et les fiches connues, conserve des instantanés dans `history/` et ajoute une entrée au journal.

Si cette sortie change, les descendants connus sont marqués **`RECHECK_REQUIRED`** dans `stale_dependencies.json`. Le résumé et le rapport agrégés existants reçoivent le statut **`STALE_AFTER_SINGLE_OUTPUT_REFIT`**. Leur contenu antérieur ne doit donc pas être lu comme une nouvelle validation globale. Consulter le manifeste courant et le rapport de la sortie modifiée, puis traiter les dépendances concernées ou reconstruire un lot avec `run`.

Lorsqu'une fiche déclare `lower_quantile_model`, `fit` charge normalement ce modèle inférieur dans le dossier `models` de la sortie choisie. Un fichier inférieur gelé peut aussi être fourni explicitement :

```bash
python -m worldfit fit ./recipes/empirical/insee1990_median.json --data ./data --output ./results_replay --lower-model ./results/models/insee1990_q25.json
```

Ces exemples réutilisent le dossier `results_replay` produit par `run`, avec ses fiches de dépendance connues. La dépendance doit correspondre à la fiche et ses unités/domaines doivent être compatibles. Une dépendance connue comme périmée est refusée.

### `evaluate` — calculer la valeur d'un modèle gelé

```bash
python -m worldfit evaluate ./results/models/insee1990_mean.json --values '{"parent_rank":"10"}'
python -m worldfit evaluate ./results/models/bmr_M_30_60.json --values '{"body_mass_kg":"70"}'
```

La sortie JSON contient une valeur rationnelle `exact`, son affichage `decimal` et l'unité déclarée. Pour le premier modèle, `parent_rank` est un **indice de ventile parental**, dans le domaine indiqué par le modèle, et la sortie est un rang de revenu de l'enfant. Ce nom d'entrée ne signifie pas que le nombre fourni est un revenu en euros.

Pour les équations de métabolisme basal, le choix du fichier sélectionne la strate d'âge et la catégorie de sexe de la source ; il faut vérifier `source_stratum`. Le runtime ne reçoit ici que la masse. Le domaine algébrique « masse positive » ne définit pas à lui seul une plage de validité empirique.

Les entrées sont attendues dans les unités du modèle, sans conversion implicite. Utiliser des chaînes pour les décimales dont la représentation exacte compte. Les entrées non finies, catégories absentes, violations des domaines déclarés et violations des bornes de sortie sont refusées ; il n'y a pas d'écrêtage silencieux.

### `sample` — tirer une catégorie conditionnelle

```bash
python -m worldfit sample ./results/models/income_quintile_initialization.json --context 2 --seed monde-demo --entity personne-uid-0001 --phenomenon revenu-initial-uid --occurrence 0
python -m worldfit sample ./results/models/path2018_cigarette_endpoint.json --context 'overall | Overall' --seed monde-demo --entity personne-uid-0001 --phenomenon statut-cigarette-uid --occurrence 0
```

Le contexte doit correspondre exactement à une clé du champ `contexts`. Pour les tables PATH, la clé combine le nom de la variable de contexte, ` | ` et sa catégorie source. Pour connaître les contextes disponibles :

```bash
python - <<'PY'
import json
from pathlib import Path
model = json.loads(Path('results/models/path2018_cigarette_endpoint.json').read_text())
print('\n'.join(model['contexts']))
PY
```

La catégorie tirée et l'usage autorisé du modèle sont renvoyés en JSON. Une région manquante, telle que la Corse dans la table concernée, provoque une erreur explicite. Aucun contexte ou zéro de remplacement n'est inventé.

Les UID d'entité et de phénomène doivent être stables et indépendants des noms d'affichage. `occurrence` identifie une occurrence du phénomène. Une action du joueur doit modifier un état, une contrainte ou un contexte par une interaction déclarée ; elle n'a pas à modifier la graine.

## Exemple réutilisable : ajustement multivarié synthétique

Cet exemple vérifie le fonctionnement logiciel avec deux entrées. **Toutes ses valeurs sont artificielles.** La relation `value = 5 + 2*x + 3*y` est une vérité de test construite, sans signification sociale, physiologique ou comportementale. Son faible résidu éventuel mesure une reproduction numérique, pas une validation du monde.

Les fichiers de cet exemple sont déjà fournis et son ajustement a été exécuté dans `examples/synthetic/results`. Les étapes suivantes permettent de régénérer ses entrées.

### Préparer le CSV de test

Depuis la racine du projet :

```bash
python - <<'PY'
import csv
from pathlib import Path

folder = Path('examples/synthetic/data')
folder.mkdir(parents=True, exist_ok=True)
with (folder / 'training.csv').open('w', encoding='utf-8', newline='') as handle:
    writer = csv.writer(handle)
    writer.writerow(['group', 'observation_uid', 'split', 'x', 'y', 'value', 'evidence_type'])
    for x in range(5):
        split = 'validation' if x == 1 else 'test' if x == 3 else 'train'
        for y in range(5):
            writer.writerow([
                f'x_{x}', f'synthetic_x{x}_y{y}', split,
                x, y, 5 + 2*x + 3*y, 'synthetic_test_fixture'
            ])
PY
```

Toutes les lignes partageant le même groupe restent dans la même partition. Les observations ont des UID distincts. Ces choix rendent le partage apprentissage/sélection/test explicite et réutilisable.

### Fiche JSON

Enregistrer le contenu suivant dans `examples/synthetic/two_inputs.json` :

```json
{
  "id": "synthetic_two_inputs",
  "target": "value",
  "target_scale": "1",
  "data_file": "training.csv",
  "group_field": "group",
  "split_field": "split",
  "inputs": {
    "x": {
      "source_column": "x",
      "minimum": "0",
      "maximum": "4",
      "unit": "1"
    },
    "y": {
      "source_column": "y",
      "minimum": "0",
      "maximum": "4",
      "unit": "1"
    }
  },
  "output_unit": "synthetic_test_score",
  "output_bounds": ["0", "100"],
  "families": [
    {
      "kind": "explicit",
      "basis": [
        {"kind": "constant"},
        {"kind": "linear", "feature": "x"},
        {"kind": "linear", "feature": "y"}
      ]
    }
  ],
  "regularizations": ["0.00000001"],
  "evidence_kind": "synthetic_known_test_law",
  "source_url": null,
  "usage": "software verification only",
  "forbidden_claims": [
    "empirical_validation",
    "social_or_biological_law",
    "causal_intervention_effect"
  ],
  "emits_observable_event": false
}
```

Les coefficients `5`, `2` et `3` ne sont pas donnés au solveur dans la fiche. Ils servent à construire la fixture dont l'ajustement doit retrouver la structure. La régularisation et les bornes sont des conventions de test explicitement choisies.

### Ajuster et évaluer

```bash
python -m worldfit fit ./examples/synthetic/two_inputs.json --data ./examples/synthetic/data --output ./results_synthetic
python -m worldfit evaluate ./results_synthetic/models/synthetic_two_inputs.json --values '{"x":"3","y":"2"}'
```

Le rapport est classé `FITTED_SYNTHETIC`. Il contient les partitions, la famille retenue, les diagnostics du solveur, les contrôles du modèle sérialisé et les métriques sur le test. La cible artificielle au point donné vaut 17 ; la présence d'une régularisation signifie que l'ajustement n'est pas obligé de la reproduire exactement.

Pour une nouvelle relation réelle, remplacer le CSV, les unités, domaines, provenance et statut de preuve. Déclarer les variables explicatives ne démontre pas qu'elles constituent les causes du résultat. Le pipeline exige des cibles ; il ne découvre pas seul les causes ou les données manquantes.

## Comment l'ajustement choisit et vérifie une forme

Le solveur ajuste **une sortie à la fois** par moindres carrés avec régularisation quadratique et contraintes linéaires sur les coefficients. Les familles et les régularisations sont énumérées dans la fiche ; la sélection repose sur la partition `validation`, puis la partition `test` est évaluée après sélection. Sans `split_field`, le pipeline répartit les groupes triés selon une règle déterministe enregistrée dans le rapport. Une observation ou un groupe présent dans plusieurs partitions est refusé lorsque son identité est fournie.

Les familles simples sont une forme affine et une forme affine par morceaux à nœuds fixés. Une famille `explicit` peut combiner constantes, termes linéaires, charnières, indicatrices de catégories et produits de deux variables distinctes. Les termes quadratiques d'une même variable sont refusés par le certificat actuellement implémenté.

Les conditions d'optimalité de Karush–Kuhn–Tucker sont contrôlées **numériquement**, avec des tolérances enregistrées ; le seul signal de réussite de SciPy ne suffit pas à autoriser l'export. Le modèle sérialisé est ensuite évalué en arithmétique rationnelle pour contrôler ses bornes et ses contraintes de composition.

Le contrôle sur tout le domaine exploite une propriété précise : les formes acceptées sont affines séparément en chaque variable à l'intérieur des cellules découpées par les nœuds fixés. Leurs extrema sur ces cellules rectangulaires se trouvent aux sommets. Le contrôle énumère ces sommets et les catégories finies. Il exige donc des domaines numériques bornés et peut refuser un problème dont le nombre de sommets dépasse son budget. Un échantillonnage de quelques points n'est pas substitué à ce contrôle.

Lorsqu'une sortie supérieure est ajustée au-dessus d'un quantile inférieur, le modèle inférieur reste gelé. Les fonctions de quantiles exportées font l'objet d'un contrôle d'ordre sur leur domaine. L'interpolation d'une distribution complète entre quantiles reste un choix de génération : les quantiles observés ne déterminent pas une distribution unique.

Une fiche déclarant `emits_observable_event: true` doit aussi fournir ses facteurs effectifs, témoins d'intervention et ports joueur. Ces vérifications locales ne certifient pas l'incidence dans un monde encore non connecté ; les modèles conservent ce statut explicite.

## Preuves empiriques, conventions et limites

### INSEE — distributions conditionnelles de revenus

Source : Abbas et Sicsic, [*Une nouvelle mesure de la mobilité intergénérationnelle des revenus en France*, Insee Analyses 73, 2022](https://www.insee.fr/fr/statistiques/6441712), avec le [classeur primaire](https://www.insee.fr/fr/statistiques/fichier/6441712/ia73.xlsx). Les détails d'extraction sont dans [`data/social/README.md`](data/social/README.md).

Les sorties ajustées sont des moyennes et quantiles conditionnels de rangs de revenus. La cohorte 1990 et les cohortes regroupées 1989–1992 restent distinctes. Les observations servent à l'initialisation ou à des cibles de calibration ; elles ne fixent pas le futur individuel d'un enfant et n'identifient pas l'effet causal d'augmenter le revenu de ses parents.

Les métriques du lot concernent des contextes de rang parental retenus hors ajustement dans la même publication. Elles ne constituent pas une validation sur une population externe. Les effectifs et erreurs d'échantillonnage par cellule ne sont pas fournis dans les tableaux correspondants et n'ont pas été inventés.

La colonne parentale Q4 de la matrice publiée totalise 99,6 %, anomalie confirmée dans le classeur. La compilation conserve les valeurs brutes et applique explicitement une projection proportionnelle sur le simplexe des probabilités, en enregistrant la modification. Cette transformation est une décision de cohérence du modèle, pas une nouvelle observation. La Corse reste manquante dans la table régionale.

### FAO/WHO/UNU — équations de métabolisme basal

Source : [*Human energy requirements*, 2004, chapitre 5](https://www.fao.org/4/y5686e/y5686e07.htm), tableaux 5.2 et 5.10, également disponibles dans le [PDF officiel](https://www.fao.org/4/y5686e/y5686e00.pdf). Les unités, strates et conventions sont dans [`data/physiology/README.md`](data/physiology/README.md).

Les coefficients de régressions publiées sont exécutés tels quels ; ils ne sont pas réestimés sur des points fabriqués à partir de ces mêmes équations. Une comparaison est faite avec des moyennes de groupes mesurées publiées séparément. L'indépendance des sujets avec les études ayant servi aux équations n'est pas établie : cette comparaison ne constitue pas une validation clinique individuelle indépendante.

Ces relations prédictives décrivent une composante basale adulte. Elles ne représentent ni la dépense totale, ni tous les effets d'une maladie, de la croissance, de la grossesse ou de l'allaitement. Les frontières informatiques des classes d'âge sont des conventions de routage, sans discontinuité biologique postulée. Les coefficients MJ et kcal sont arrondis séparément dans la source ; leur conversion ne doit pas imposer une égalité décimale absente de la publication.

### PATH — transitions tabagiques longitudinales

Sources : [Kasza et al., 2018, tableau 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC6266124/) et [Edwards et al., 2020, tableau 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC7517708/). Les extractions, effectifs, poids et incertitudes sont documentés dans [`data/tobacco/README.md`](data/tobacco/README.md).

Les tables compilées portent sur les états observés à l'entretien suivant, après environ un an. Ce sont des probabilités longitudinales d'état final, pas des hazards instantanés ni la probabilité de toute rechute transitoire entre deux entretiens. Les deux sources ont des populations initiales différentes ; leur assemblage en une chaîne unique n'est pas validé ici.

Les estimations pondérées conservent leurs erreurs standards ou intervalles publiés. Les effectifs bruts ne servent pas à construire une vraisemblance binomiale naïve des pourcentages pondérés. Les contextes d'âge, revenu ou ancienneté d'arrêt restent des conditionnements séparés ; ils ne sont pas multipliés pour inventer une loi jointe. Les éventuelles normalisations de cohérence conservent les valeurs sources, sans inventer leur covariance après projection.

Aucune table de ce lot n'identifie un effet causal du prix, d'une taxe ou d'une politique antitabac. Les adaptations au jeu et le transport vers un autre pays ou une autre période doivent être déclarés et évalués séparément.

## Replay exact et optimisation flottante

**Le modèle gelé et son réajustement ont deux contrats distincts.**

- **Évaluation gelée :** coefficients exportés comme chaînes décimales, calculs en fractions rationnelles exactes, contrôle des domaines et bornes, affichage décimal avec précision et arrondi fixés. Les fractions exactes sont la référence pour comparer deux évaluations.
- **Tirage gelé :** un SHA-256 est calculé à partir de la graine, de l'UID d'entité, de l'UID du phénomène et de l'occurrence. Il fournit un nombre rationnel déterministe ; le choix de catégorie utilise un ordre explicite et des probabilités dont la somme est exactement un. Il n'y a pas de compteur aléatoire global dépendant de l'ordre des appels.
- **Réajustement :** l'optimisation utilise des nombres flottants NumPy/SciPy. Versions, code, sources et fiches sont identifiés dans les exports. Les contrôles numériques ne sont pas un certificat d'optimalité en arithmétique exacte, et l'identité des coefficients après réoptimisation sur toutes les plateformes n'est pas certifiée.

Le replay nécessite les mêmes modèles gelés, mêmes entrées et mêmes règles d'adressage. Changer les données, le modèle, l'ordre des catégories ou la sémantique d'un UID change le contrat. Un nom d'affichage n'a aucun rôle dans le tirage tant qu'il n'est pas utilisé comme UID.

`journal.jsonl` est un journal local des opérations de l'atelier. Le code lui ajoute des entrées sans réécrire les précédentes et évite de répéter immédiatement un événement identique. Ce fichier n'est pas encore le livre des entrées d'un moteur de monde, ni un dispositif empêchant une modification externe.

## Lire les résultats et vérifier l'installation

| Emplacement | Rôle |
|---|---|
| `results/summary.json` | Résumé de l'exécution ; vérifier son éventuel statut de péremption |
| `results/manifest.json` | Modèles courants, empreintes, état du lot et dépendances à recontrôler |
| `results/models/` | Modèles gelés consommables par le runtime |
| `results/fits/` | Partitions, candidats, contrôles et métriques de chaque ajustement |
| `results/checks/` | Contrôles de composition des quantiles et comparaison physiologique |
| `results/job_failures.json`, `results/rejected/` | Fiches bloquées ou rejetées et raisons |
| `results/catalogue_status.json` | État compilé du catalogue, distinct d'une couverture empirique complète |
| `results/journal.jsonl`, `results/history/` | Journal et instantanés produits selon les opérations exécutées |

Les tests existants se lancent avec :

```bash
python -m unittest discover -s tests -v
```

Ils couvrent notamment les contraintes du solveur, l'arrondi qui pourrait effacer une incidence locale, les bornes aux nœuds, les fuites entre partitions, les dépendances, le replay des modèles et tirages, ainsi qu'un ajustement multivarié synthétique. Ils vérifient l'outil et les propriétés déclarées de ses exports ; la plausibilité d'une nouvelle relation réelle requiert ses propres données et critères.

Le raccord de jeu individuel possède ses états, unités, contraintes matérielles, délais et entrées journalisées. Les modèles empiriques ajustés restent des ressources distinctes ; le jeu ne prétend pas appliquer chaque régression de population comme une loi causale individuelle. L'extension aux autres couches conserve cette distinction.


## Exécuter le catalogue et vérifier la livraison

Le dossier `data/catalogue` contient **les sources de la compilation**, pas seulement son résultat : `semantic_choices.json`, `kernel_contracts.json`, `fixtures_spec.json`, `external_schema_index.json` et le registre examiné. Le compilateur applique les décisions explicites et refuse un registre dont le hash ne correspond plus à la version examinée. Il ne déduit pas une sémantique inconnue à partir d’un nom.

```bash
python -m worldfit compile
python -m worldfit audit
python verify_delivery.py
```

`compile` régénère les fiches, leurs références et leurs cas synthétiques. `audit` vérifie les artefacts exportés et écrit `results/checks/bundle_audit.json` ainsi que `results/work_queue.json`. `verify_delivery.py` reconstruit tout le lot, lance l’audit et la suite de tests, puis écrit le reçu `results/verification.json` et le rapport `results/rapport_livraison.md`.

Le reçu de jeu distingue `CONNECTED_AND_EXECUTED` pour l'adaptateur individuel et `INCOMPLETE_OTHER_LAYERS` pour le monde complet. L'audit historique des équations/tableaux reste séparé. La liste des fiches de ce catalogue exécutables sans fixture individuelle est conservée ; les tests d'un opérateur partagé ne deviennent pas artificiellement des tests de chaque liaison.

### Un opérateur ou un item

Exemple **synthétique**, sans seuil physiologique ni paramètre de gameplay adopté :

```bash
python -m worldfit kernel hysteresis_binary --inputs '{"previous":"inactive","value":"7"}' --params '{"low":"3","high":"6","activation_direction":"high"}'
python -m worldfit item 'individu.duree_dans_regime[besoin]' --inputs '{"now":"12","then":"5"}'
```

Le premier appel utilise explicitement un opérateur. Le second choisit l’opérateur et les paramètres intrinsèques du catalogue. Le résultat de ce dernier est la durée exacte `7`, dans la même unité de temps que les entrées. Une fiche encore bloquée provoque `ITEM_BLOCKED` ; modifier une requête intrinsèque via `params` provoque `INTRINSIC_OVERRIDE`.

Pour les structures volumineuses, `--inputs`, `--params` et `--values` acceptent un fichier JSON précédé de `@`, par exemple `--inputs @examples/items/duration.json`. Les schémas de chaque item sont dans `data/catalogue/individual_compilation.json`. Les expressions `context` et les emplacements `$context` relient personnes, objets et instants aux requêtes prédéfinies.

### Vérifier la régénération du catalogue après déplacement

```bash
python -B data/catalogue/verify_regeneration.py --registry data/catalogue/registre_individu_arbitre.json --report results/checks/catalogue_regeneration.json
```

Cette commande compare les huit JSON produits depuis deux copies déplacées de toutes les sources. Elle vérifie la reproductibilité du compilateur documentaire et de ses contrats, sans prétendre certifier un futur simulateur complet.

### Limites précises du calibrage

La certification locale d’arité exige des témoins où une seule entrée indépendante change. Les perturbations conjointes demandent une médiation explicite du moteur. Pour une dépendance empirique entre quantiles, les fichiers de preuve, les groupes et leurs partitions doivent être identiques ; un autre jeu de données exige un raccord de partitions non implémenté ici.

Le contrôle des quantiles calcule aussi la différence entre la moyenne de l’inverse-CDF linéaire et la moyenne ajustée séparément. Il ne modifie aucun coefficient pour cacher cette différence. Les métriques et leurs unités sont dans `results/checks/quantile_order.json`.
