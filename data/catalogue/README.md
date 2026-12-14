# Catalogue individuel exécutable : contrats et compilation

Ce paquet conserve les **158 fiches** de l'arbitrage individuel. Il transforme une table explicite de choix sémantiques en contrats exécutables, registre des kernels, blocages et audit des dépendances. Le compilateur n'infère ni une psychologie, ni une loi biologique, ni les parents causaux depuis le nom d'une variable.

## Régénération

Depuis un dossier contenant le paquet et le registre d'arbitrage :

```bash
python -B catalogue_compiled/compile_catalogue.py \
  --registry registre_individu_arbitre.json \
  --out catalogue_compiled
```

La bibliothèque standard Python suffit. Aucun accès réseau, moteur de monde, chemin de travail d'origine ou horodatage variable n'intervient dans le calcul. Le hash du registre doit correspondre à celui enregistré dans la table des choix : une source modifiée exige une relecture explicite des choix et une nouvelle version, pas une réutilisation silencieuse.

Les options `--choices`, `--fixtures`, `--external-index` et `--kernel-contracts` permettent de fournir les fichiers sources depuis un autre emplacement. Par défaut, ils sont lus à côté du compilateur.

## Sources à conserver

| Source | Rôle |
|---|---|
| `registre_individu_arbitre.json`, fourni au compilateur | Autorités, familles, domaines, parents de transition, de vue et d'initialisation arrêtés dans l'arbitrage. Ce fichier demeure externe et n'est jamais modifié. |
| `semantic_choices.json` | Choix manuels versionnés pour chaque fiche : kernel, ports, requête intrinsèque, domaine opérationnel, justifications et blocages. |
| `kernel_contracts.json` | Inventaire versionné des opérateurs et de leurs clés d'entrée. Les champs emboîtés sont précisés dans les contrats des fiches et contrôlés par les fonctions. Ce fichier ne prétend pas être un JSON Schema complet. |
| `fixtures_spec.json` | Valeurs et résultats attendus synthétiques indépendants du compilateur. Aucune valeur n'est présentée comme une mesure. |
| `external_schema_index.json` | Index des schémas externes, avec hash de provenance ; évite d'imposer le CSV initial complet pour vérifier les références. |
| `kernels_reference.py` | Implémentations, validation des données effectivement lues et runner. |
| `compile_catalogue.py` | Compilation mécanique, contrôle de couverture, audit et exécution des fixtures. |

Les autres JSON sont des résultats régénérables. `second_pass_relational_contracts.json` est une vue de lecture produite par le compilateur, jamais une seconde source de décisions.

## API d'intégration

```python
from kernels_reference import (
    KernelError, execute_item, run_kernel, run_fixtures,
)
from compile_catalogue import compile_catalogue

# Le wrapper worldfit peut charger le catalogue une fois.
items_by_id = {item["id"]: item for item in compilation["items"]}
result = execute_item(items_by_id[item_id], inputs, params=None)
report = run_fixtures(fixture_doc["fixtures"], items_by_id=items_by_id)

# Expérience explicite sur un opérateur, sans fiche :
result = run_kernel(kernel_id, inputs, params)

# Compilation importable, sans effet sur la source :
summary = compile_catalogue(registry_path, out_dir=output_directory)
```

`execute_item(item_record, inputs, params=None)` choisit le kernel depuis la fiche. Le champ **`bound_params`** fixe sa requête et ses restrictions intrinsèques. Les seuls marqueurs substitués automatiquement sont les objets `{"$context": "nom_du_champ"}`, lus dans `inputs["context"]`. Les expressions `{"ref": "context.person"}` ou `{"ref": "row.object"}` restent des expressions du langage de requête.

Un paramètre supplémentaire peut remplir une clé libre ; il ne peut pas remplacer une restriction intrinsèque par une autre valeur. Une tentative produit `INTRINSIC_OVERRIDE`. Une fiche incomplète produit `ITEM_BLOCKED` et conserve ses blocages documentés. Les erreurs sont des `KernelError` avec attribut `.code`.

`run_fixtures(fixtures, items_by_id=None)` accepte un dictionnaire indexé par ID, ou la liste des fiches. Les fixtures portant `item_id` passent réellement par `execute_item`. Leur champ `params` généré est une copie de lecture ; il ne remplace jamais le contrat compilé. Sans catalogue, ces fixtures rapportent `ITEM_CATALOGUE_REQUIRED`. Les fixtures de kernels seules restent exécutables sans catalogue.

Pour un contrôle autonome :

```bash
python -B catalogue_compiled/kernels_reference.py \
  --fixtures catalogue_compiled/fixtures_synthetiques.json \
  --catalogue catalogue_compiled/individual_compilation.json
```

## Portée actuelle

La compilation conserve **58 contrats exécutables**, **3 lectures d'archives** et **2 instruments**, soit **63 fiches exécutables sur ports fournis**. Les **95 autres fiches** restent visibles : 54 blocages sémantiques, 31 modèles paramétriques dont la fonction substantive reste indéfinie, et 10 opérateurs partiels qui ne suffisent pas à déterminer la sortie.

Les **26 kernels** disposent de **80 fixtures synthétiques**, dont des cas qui passent par les contrats de **25 fiches distinctes**. Les 38 autres fiches exécutables ne disposent pas encore d'une fixture individuelle ; elles ne sont pas déclarées testées par identité de nom ou simple partage d'un kernel. Le résumé produit leur liste exacte.

Un filtre de registre est exécutable quand ses lignes typées sont fournies. Cela n'affirme pas que l'on connaît les faits du monde, que le registre est sincère, que les droits sont appliqués physiquement, ou que la génération d'un événement juridique ou affectif a été résolue.

Les quatre réducteurs `consentement`, `identites_declarees`, `nom_civil` et `statut_juridique` vérifient un événement explicite, son sujet, son émetteur, son ordre, sa portée, son type et sa version. La production de cet événement reste une autre fonction. Les droits d'accès sont filtrés sur l'objet demandé ; un template doit annoncer explicitement son périmètre d'objets. La charge portée est une masse en `kg`, avec rejet des volumes et sans conversion implicite.

## Contrats numériques et limites

Les entrées numériques utilisent des entiers ou des chaînes décimales/rationnelles exactes. Les flottants binaires sont rejetés, et les fractions sont rendues en chaînes. Une donnée absente provoque une erreur. La somme d'un ensemble explicitement vide peut valoir zéro par identité mathématique ; cela ne fabrique pas une quantité inconnue.

Les bornes choisies, les unités et les valeurs synthétiques ne sont pas des coefficients mesurés. Une relaxation exige sa cible et son taux ; une décision pondérée exige toutes les conséquences perçues ; une mise à jour bayésienne exige sa vraisemblance. Ces fonctions n'inventent aucun de ces parents.

L'audit vérifie les références déclarées et repère les cycles de schémas. Il distingue les parents d'initialisation, les lectures de l'état précédent et les parents de sortie. Les profils génétiques des géniteurs peuvent employer le même schéma que l'enfant sans désigner la même instance. Les composantes de rétroaction restent à ordonner dans le temps ou à résoudre conjointement.

Ni les fixtures ni cet audit ne prouvent l'incidence causale, l'adéquation empirique, la fermeture physique du monde, l'équivalence fin/grossier ou le déterminisme du futur moteur. Ils établissent le comportement contractuel de cette bibliothèque et la possibilité de la régénérer depuis ses sources.
