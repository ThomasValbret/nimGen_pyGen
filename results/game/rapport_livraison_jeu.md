# Couche individuelle : simulation approximative de jeu exécutée

Date de livraison : 13 décembre 2026.

## Résultat

Le modèle individuel est relié à une boucle de simulation : corps, besoins, moyens matériels, activités, apprentissage, relations, croyances et conséquences différées partagent un même état. Les nombres des scénarios et les coefficients nouveaux sont des conventions de prototype révisables. Ils ne constituent pas une estimation de la psychologie ou de la société réelles.

- Statut de la campagne exécutée : **PASS** ; 28/28 contrôles de campagne.
- Tests indépendants du simulateur : **35**.
- Registre initial conservé : **158 variables nommées exposées**.
- Campagne : **3 graines**, **40 personnes par monde**, **168 heures** par trajectoire de référence.
- Comparaisons d'interventions : **30**.
- Variables dont la valeur diffère à horizon après une intervention : **106**. Ce nombre ne certifie pas, à lui seul, que chacune médiatise une conséquence distincte.
- Parmi celles-ci, **105** ont un témoin issu d'une action de personne ; les interventions sur les ports collectifs sont comptées séparément.

## Cadrage retenu pour cette exécution

La demande précise qu'il s'agit d'une simulation approximative pour un jeu. L'absence de loi scientifique ne ferme donc pas le mécanisme : une forme simple, des unités cohérentes, des paramètres explicites et des expériences contrefactuelles permettent de l'exécuter. Les coefficients historiques de l'atelier empirique restent séparés de ces choix de jeu.

Les états sont calculés en entiers ; les projections du registre utilisent aussi des fractions exactes encodées comme chaînes. Les tirages sont adressés par graine et identités stables. Une lecture des projections n'avance pas le monde. Le livre contient les entrées exogènes ; les événements du monde possèdent leur propre trace.

## Relations et formes communes

| Forme | Rôle dans le jeu | Raison du choix |
|---|---|---|
| Bilan de stocks | Eau, nourriture, énergie, médicaments et comptes | Rend les entrées, sorties et transferts vérifiables. |
| Capacité limitée | Effort et actions dépendant de l'état corporel | Une ressource ou une capacité manquante peut empêcher une activité. |
| Hystérésis | Déclenchement et résolution des besoins | Évite les bascules à chaque franchissement infinitésimal. |
| Relaxation bornée | Affects, préférences, croyances et relations | Introduit une mémoire et une vitesse de changement, sans divergence numérique. |
| Apprentissage saturant | Compétence, pratique, oubli | La progression dépend du contexte et ralentit près de la borne. |
| Somme multicritère | Arbitrage entre actions perçues faisables | Les poids persistants et les conséquences contextuelles permettent des choix opposés par la même règle. |
| Réservation et file | Contention, transport et circulation | Deux demandeurs ne consomment pas la même unité de stock. |
| Exposition et sensibilité | Transmission fictive | L'état du milieu et celui du receveur participent au résultat. |

Les formes sont partagées. Les 158 noms ne correspondent pas à 158 réseaux de neurones, ni à un entraînement par habitant. Les domaines indexés gardent leurs partenaires, objets, organes, agents infectieux, propositions ou activités. Le fichier CSV joint précise les liaisons, consommateurs déclarés et points d'entrée pour chaque item.

## Expériences contrefactuelles réellement exécutées

Chaque comparaison utilise une graine identique et change la politique d'entrée indiquée. La comparaison exclut le livre, les empreintes et les seuls parents de provenance. Les valeurs ci-dessous décrivent cette implémentation et ces contextes.

| Expérience | Graine | État mécanique divergent | Choix effectifs divergents | Variables modifiées |
|---|---|---|---|---:|
| water_channel | village-a | True | True | 78 |
| water_channel | village-b | True | True | 83 |
| water_channel | village-c | True | True | 80 |
| water_delivery | village-a | True | True | 76 |
| water_delivery | village-b | True | True | 81 |
| water_delivery | village-c | True | True | 79 |
| care | village-a | True | True | 84 |
| care | village-b | True | True | 90 |
| care | village-c | True | True | 95 |
| learning | village-a | True | True | 72 |
| learning | village-b | True | True | 52 |
| learning | village-c | True | True | 69 |
| information | village-a | True | False | 10 |
| information | village-b | True | False | 13 |
| information | village-c | True | False | 12 |
| promise | village-a | True | False | 8 |
| promise | village-b | True | False | 8 |
| promise | village-c | True | False | 8 |
| credit | village-a | True | True | 76 |
| credit | village-b | True | True | 74 |
| credit | village-c | True | True | 76 |
| hazardous_workshop | village-a | True | True | 73 |
| hazardous_workshop | village-b | True | True | 60 |
| hazardous_workshop | village-c | True | True | 69 |
| calendar | village-a | True | True | 72 |
| calendar | village-b | True | True | 67 |
| calendar | village-c | True | True | 71 |
| secrecy | village-a | True | False | 12 |
| secrecy | village-b | True | False | 11 |
| secrecy | village-c | True | False | 11 |

Les détails de chaque couple sont dans `counterfactuals/<expérience>/<graine>/comparison.json`. Les deux traces d'effets sont livrées à côté. Une absence d'effet dans un contexte reste une absence de témoin ; elle n'est pas assimilée à une réfutation universelle.

## Trajectoires de référence

| Graine | Habitants vivants à la fin | Fatigue moyenne | Nombre d'événements |
|---|---:|---:|---:|
| village-a | 40 | 467 | 9305 |
| village-b | 40 | 470 | 9276 |
| village-c | 40 | 487 | 9331 |

Pour chaque graine : `initial.json`, `final.json`, `livre.json`, `evenements.jsonl`, `trajectoire.jsonl` et projections initiales/finales des 158 variables sont livrés.

## Vérification et portée

| Contrôle de campagne | Résultat |
|---|---|
| projection_read_is_pure | PASS |
| observation_does_not_change_future | PASS |
| all_original_individual_items_exposed | PASS |
| checkpoint_replay_byte_exact | PASS |
| replay:village-a | PASS |
| replay:village-b | PASS |
| replay:village-c | PASS |
| intervention_has_effect:water_channel | PASS |
| intended_family_has_effect:water_channel | PASS |
| intervention_has_effect:water_delivery | PASS |
| intended_family_has_effect:water_delivery | PASS |
| intervention_has_effect:care | PASS |
| intended_family_has_effect:care | PASS |
| intervention_has_effect:learning | PASS |
| intended_family_has_effect:learning | PASS |
| intervention_has_effect:information | PASS |
| intended_family_has_effect:information | PASS |
| intervention_has_effect:promise | PASS |
| intended_family_has_effect:promise | PASS |
| intervention_has_effect:credit | PASS |
| intended_family_has_effect:credit | PASS |
| intervention_has_effect:hazardous_workshop | PASS |
| intended_family_has_effect:hazardous_workshop | PASS |
| intervention_has_effect:calendar | PASS |
| intended_family_has_effect:calendar | PASS |
| intervention_has_effect:secrecy | PASS |
| intended_family_has_effect:secrecy | PASS |
| source_files_stable_during_campaign | PASS |

Les tests négatifs et les résultats détaillés sont dans `test_execution.txt`. Le reçu `verification.json` est distinct des anciens résultats de l'atelier d'ajustement. Les empreintes des fichiers qui définissent cette exécution sont conservées dans `campaign.json`.

### Ce qui reste explicitement hors preuve

- Le modèle n'initialise pas la population réelle de 2030. Les habitants sont synthétiques.
- Les cinq autres couches, le raffinement/réagrégation et la commutation fin/grossier ne sont pas implémentés par ce raccord individuel.
- Une variable exposée n'est pas automatiquement une variable dont l'incidence et toute la chaîne aval sont prouvées. Le registre conserve cette distinction.
- Les tests locaux ne prouvent pas l'arité effective de toutes les émissions possibles, sur tout le domaine.
- Le nombre d'actions simulées ne mesure pas l'intérêt par minute de jeu actif. Aucun seuil de plaisir ou d'engagement n'est présenté comme mesuré.
- Aucun passage à huit milliards d'habitants détaillés ni à deux siècles de simulation n'est certifié ici.

### Variables sans témoin de changement dans cette campagne

- `individu.absorption_toxique[agent]`
- `individu.actions_connues`
- `individu.appartenances`
- `individu.aversion_incertitude`
- `individu.charge_toxique[agent]`
- `individu.compteur_contre_factuels_valides`
- `individu.consentement[partenaire,acte]`
- `individu.cout_changement_intention`
- `individu.date_naissance_historique`
- `individu.deuil_en_cours[objet]`
- `individu.duree_confirmation[transition]`
- `individu.etat_gestation`
- `individu.genotype_initial[marqueur]`
- `individu.identifiant_personne`
- `individu.identites_declarees`
- `individu.inertie_revision`
- `individu.latence_message[canal]`
- `individu.legitimite_procedure[institution]`
- `individu.liens_dependance`
- `individu.mandats`
- `individu.nom_civil`
- `individu.normes_interiorisees[norme]`
- `individu.objets_en_garde`
- `individu.obligations`
- `individu.plasticite_confiance[relation]`
- `individu.poids_attachement`
- `individu.poids_autonomie`
- `individu.poids_confort`
- `individu.poids_curiosite`
- `individu.poids_devoir`
- `individu.poids_equite`
- `individu.poids_identite`
- `individu.poids_reciprocite`
- `individu.poids_statut`
- `individu.poids_survie`
- `individu.preference_sensorielle[modalite]`
- `individu.pression_locale`
- `individu.promesses_tenues[relation,contexte]`
- `individu.protections_effectives[exposition]`
- `individu.reactivite_stress`
- `individu.refractarite_restante[transition]`
- `individu.restrictions_mouvement`
- `individu.secrets_connus[proposition]`
- `individu.sensibilite_iniquite`
- `individu.seuil_besoin_entree[besoin]`
- `individu.seuil_besoin_sortie[besoin]`
- `individu.seuil_confiance_action[acte]`
- `individu.seuil_danger_entree[fonction]`
- `individu.seuil_danger_sortie[fonction]`
- `individu.seuil_refus[acte]`
- `individu.statut_juridique`
- `individu.temperature_locale`

## Rejouer et modifier

Depuis le dossier extrait, avec Python 3.11 ou ultérieur :

```bash
python -m worldfit simulate --seed village-a --population 40 --steps 168 --output results/game/manual
python audit_individu.py --output results/game
python -m worldfit links --output results/game/individual_links.json
```

Le simulateur de jeu et son automate utilisent la bibliothèque standard. L'ajustement numérique historique requiert les versions de NumPy et SciPy définies dans le projet.

Les paramètres de prototype sont dans `data/game/default_parameters.json` et `data/game/schema_game.json` ; les scénarios dans `data/game/scenarios.json`. Les interventions se passent sous forme d'une liste JSON avec `--actions @fichier.json`. L'horloge est en heures simulées. Les identifiants des personnes sont dans l'état initial.

## Provenance

- Registre individuel conservé : `data/catalogue/registre_individu_arbitre.json`.
- Cadre et arbitrages : [35a](https://app.notion.com/p/43470f92670b8171997bd8055b3c7460) et [35h](https://app.notion.com/p/43570f92670b81b89a2cc27ec2afc020).
- Résultats de l'exécution : fichiers du présent dossier, avec paramètres et graines explicites.

## Lecture des résultats de cette livraison

Le registre comprend 153 liaisons exécutées, 3 archives historiques et 2 instruments. Le CSV complet conserve, pour chaque item, le domaine de source et le domaine retenu pour le jeu ; les indices biologiques ne sont pas rebaptisés mesures réelles.

Le total brut des projections qui changent comprend **105 variables de simulation** et **1 instrument(s)**. Parmi les variables de simulation, **104** ont un témoin associé à une action de personne, les interventions collectives restant distinguées. Les compteurs ne sont donc pas comptés comme des mécanismes de jeu validés.

### Ce qui a changé dans les expériences

| Expérience | Contextes avec effet mécanique | Contextes avec effet dans la famille attendue | Contextes avec choix d'activité différents |
|---|---:|---:|---:|
| calendar | 3/3 | 3/3 | 3/3 |
| care | 3/3 | 3/3 | 3/3 |
| credit | 3/3 | 3/3 | 3/3 |
| hazardous_workshop | 3/3 | 3/3 | 3/3 |
| information | 3/3 | 3/3 | 0/3 |
| learning | 3/3 | 3/3 | 3/3 |
| promise | 3/3 | 3/3 | 0/3 |
| secrecy | 3/3 | 3/3 | 0/3 |
| water_channel | 3/3 | 3/3 | 3/3 |
| water_delivery | 3/3 | 3/3 | 3/3 |

Une croyance ou une relation peut changer sans déplacer immédiatement l'action gagnante : ce résultat est conservé. Une modification du journal ou de la provenance seule ne compte pas comme un effet.

### Deux résultats concrets sur la première graine

Les indices ci-dessous appartiennent au prototype. Ils ne mesurent pas une population réelle.

| Comparaison | Sans l'intervention considérée | Avec l'intervention |
|---|---:|---:|
| Réparer le canal — intégrité corporelle moyenne à 72 h, indice /1000 | 458 | 556 |
| Réparer le canal — confiance moyenne à 72 h, indice /1000 | 469 | 446 |
| Ordonner un soin — personnes au-dessus du seuil de maladie fictive à 48 h | 2 | 37 |
| Ordonner un soin — intégrité corporelle moyenne à 48 h, indice /1000 | 989 | 779 |

Dans le scénario d'infection, le personnage qui reçoit l'ordre de soigner est lui-même initialement infecté. Le changement d'activité modifie les contacts et les trajectoires. Le résultat collectif de cette branche se dégrade : le moteur ne garantit pas qu'un ordre de soin améliore la situation. L'ampleur numérique vient des paramètres fictifs de cette expérience ; elle reste à régler comme gameplay.

### Corrections révélées par l'intégration

- Les décisions utilisent les informations disponibles ; elles ne lisent pas directement les états cachés de personnes distantes.
- Les promesses affectent la confiance après réception de leur résultat ; le deuil attend une observation ou un message.
- Les noms d'affichage, identités civiles et identifiants permanents ont des rôles séparés.
- Une commande de déplacement reçue pendant une activité reste en attente ; elle ne peut pas créer une seconde occupation simultanée.
- Les masses de réserve sont dérivées des mêmes stocks corporels ; la plasticité d'attachement agit sur l'apprentissage relationnel.
- Le contrôleur exige un effet sur la famille visée et vérifie que les sources ne changent pas pendant la campagne.

### Portée des primitives

Les actions de personne (activité, déplacement, information, prêt, promesse, calendrier, consentement, enseignement) sont distinguées des interventions de scénario et des ports collectifs. Modifier directement l'atmosphère, une norme ou l'efficacité d'un équipement dans un test n'est pas présenté comme un pouvoir gratuit d'un avatar.

Le répertoire instancié reste volontairement petit : un agent infectieux fictif, une toxine fictive, quatre compétences et une monnaie locale. Les schémas sont indexés pour accueillir d'autres instances. La gestation possède une demande d'allocation de naissance à la frontière démographique ; la création du nouveau personnage n'est pas mise en œuvre ici.
