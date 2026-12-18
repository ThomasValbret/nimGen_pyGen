# P05-F — recherche et décisions de production sur l’export (19)

Le mandat §8, le guide 0.0.6 et 35h §12.14 ont été relus. Les indications « passe 1 » dans le rapport joint décrivent la session de recherche. Cette production relève du Prompt 3/3. Le rapport de 41 539 octets a le SHA-256 `ec378f7c1f1c104dc46aa7aa09238bd79583ab3a6493ccbf94146d17d2648d4e`. La transcription publiée précédemment porte le même titre et présente un autre état d’ouverture des sources. Les deux versions gardent leurs conclusions et leur provenance. [Programme §8](https://app.notion.com/p/43670f92670b81f4a216ea47dc3511c3) · [Guide](https://app.notion.com/p/40e70f92670b817c87fbf8eaef3d6cc1) · [Méthode](https://app.notion.com/p/43570f92670b81b89a2cc27ec2afc020)

## Entrées et limites

L’orchestrateur a contrôlé les octets et les empreintes de 82 pièces manifestées, dont 80 annexes, ainsi que 69 regroupements de sources et le verrou. Les quatre documents principaux cités dans le rapport ont été récupérés dans Git. Cette opération concerne la passe 2. Le statut historique de l’export (19), `INPUTS_PARTIAL — NOT_READY_FOR_RESEARCH`, reste celui du rapport. Les décisions structurelles se fondent sur les révisions effectivement relues en passe 2.

P04 v2 apporte le complément de représentation du 17 décembre et deux ZIP publiés le 18, relus et contrôlés. Pour P04x, le rapport de recherche original est identifié et la reconstruction G1R est vérifiée par SHA-256 et CRC. Le paquet historique d’exécution X01–X15 reste indisponible. Le présent témoin ne dépend pas de ce paquet. [P04 v2](https://github.com/ThomasValbret/nimGen_pyGen/tree/c3f43cfdfd2dd89fd1ec4604e12b6f1a4b9fcd7e/audit/P04/v2/publication_2026-12-18) · [Provenance P04x](https://github.com/ThomasValbret/nimGen_pyGen/blob/0a90a12ec2083bba9d99c5d3d6756f91e465c884/audit/P04x/provenance_2026-12-18/README.md)

## Ajustements hors simulation

| Sortie | Qualification et résultat |
| --- | --- |
| M02, production sous recettes et budgets explicites | KEEP de la borne exacte conditionnelle. 324 cas synthétiques hors ajustement. La forme exacte a un MAE de 0 et respecte les bornes. L’affine (288 violations) et Cobb-Douglas (194) échouent aux contraintes du profil. Le complément conserve 980 profils et les cas où un mélange améliore une recette fixe. |
| M17, acceptation d’un crédit dans la fixture | KEEP du profil d’offre et de budget imposés. Brier 0 pour la règle exacte du profil, contre 0,0772 pour le logit et 0,1953 pour la règle fondée sur le budget seul. Ces cibles synthétiques laissent le comportement réel ouvert. |
| Indice agrégé de la branche agricole | KEEP du modèle descriptif Insee sur une série de 45 années. MAE 13,69 points sur sept années de test. L’indice caractérise cette série et sa période. Le rendement physique, les élasticités et les effets d’intervention restent ouverts. |
| M16, permission de réserver sous droit et mandat | La condition est booléenne et exacte dans le profil. Le protocole gelé compare le contrôle à l’engagement à l’autorisation mémorisée lors de la proposition, avec les paramètres économiques fixés. Il n’y a aucun coefficient à apprendre pour cette condition. |

Paramètres, partitions, résultats bruts et modèles candidats figurent dans `parameter_registry.jsonl`, `fixtures/`, `evidence/` et `models/model_comparison.json`. Les preuves historiques valides servent de références pour les ajustements. Les données HFCS et les microdonnées de crédit exigent des droits et des sources adaptées. Les lacunes empiriques sont dans `empirical_gaps.csv`.

## Ratification bornée

`P05-F-D07` applique au profil de réservation les conditions vérifiées par le témoin. Si le contrat exige un droit reconnu et un mandat compétent au moment de l’engagement, la proposition antérieure doit encore satisfaire ces gardes. Le témoin fixe un objet, une juridiction et un horizon. La décision laisse ouvertes les politiques qui protègent un engagement déjà acquis et les modalités de notification. G2 v2 conserve ses 3 632 candidats et 158 fiches historiques. Les décisions parents restent valides dans leurs domaines.

L’intervention porte sur une permission dans un scénario contrôlé. La chaîne observable de jeu va de l’autorisation à la réservation puis, après événements distincts, à la livraison et au règlement. Elle permet de tester une conséquence jouable. La validation causale réelle, la compréhension par les joueurs et les choix ludiques demandent d’autres preuves.
