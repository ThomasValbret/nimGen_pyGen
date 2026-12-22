# Lost Humanity — Audit QA « jeu »

Date : 23 décembre 2026, Europe/Paris. Mandat : auditer la finalité simulation ET jeu, indépendamment de la conformité des chantiers. Livraison documentaire uniquement ; aucune correction du moteur ni fusion.

## 1. Verdict

**Le dépôt contient des mécanismes capables de produire de la matière à jouer et à raconter. Le produit inspecté en expose une boucle interactive, mais ne démontre pas encore une expérience donnant envie de rester et de raconter ses propres décisions.** Ce verdict est une appréciation QA [H], pas le résultat d'un playtest humain.

Le manque prioritaire n'est pas un nombre insuffisant de variables simulées. Il se situe entre **ce qui existe dans le monde, ce que le personnage sait, ce que le joueur peut décider et ce que l'écran lui permet de reconnaître ensuite**. L'exemple le plus net est une question sur un horaire : la projection conserve l'heure déclarée et sa source, mais l'interface ne montre que « Horaire déclaré reçu » [C, F01].

Trois corrections de périmètre évitent un diagnostic périmé. Une branche produit existe avec `python -m worldfit play` : « il n'existe aucune interface jouable » serait faux. Le code de la ville contient des transitions de travail, d'objets, de contacts, de déplacements et de comptes : « ce n'est qu'un générateur statique » serait faux. En revanche, ni l'existence de cette interface ni celle de ces transitions ne prouve leur intérêt ludique, leur intégration multiscalaire ou leur qualité en session humaine [C pour le code ; H pour l'expérience].

## 2. Méthode, statuts et limites

**C** : constat vérifié dans un fichier épinglé, une trace publiée inspectée ou une nouvelle exécution. La nature de la preuve est toujours précisée. **H** : interprétation ou hypothèse. **R** : recommandation. **A** : arbitrage ouvert. **D / LOGICAL_DELEGATION** : conclusion nécessaire dans le périmètre du mandat, sans choix créatif implicite. **KEEP** : propriété à préserver, sans exiger de figer chaque ligne de code.

« Présent-démontré » signifie démontré au niveau précisé : une primitive exécutée n'est pas une expérience humaine démontrée. « Absent » est limité au profil ou au chemin inspecté ; ce n'est jamais une affirmation sur tous les fichiers de toutes les branches.

Le clone réseau a échoué. Les 238 fichiers suivis de `main` ont néanmoins été reconstruits à partir de l'archive jointe `G2_v2_nimGen_pyGen_94fd654.zip`. Tous les arbres de premier niveau correspondent aux objets distants et l'arbre racine calculé correspond au commit épinglé. Il s'agit d'un **instantané source complet de main, sans son historique Git**, et non d'un assemblage de quelques modules. Les expériences ont commencé après cette vérification. Le même arbre a été retrouvé après les sessions.

Trois nouvelles simulations courtes ont été exécutées avec Python 3.13.5, bibliothèque standard, paramètres du dépôt inchangés. Les graines, horizons et interventions sont des choix de test, pas des données empiriques. Aucune campagne historique n'a été relancée. Le temps simulé n'est pas du temps de jeu humain.

**Non exécutés :** le navigateur produit, le prototype navigateur P07, ENGINE-03 comme application autonome, la ville et les autres branches P11. Le produit et ENGINE-03 ont été inspectés statiquement ; la ville par sections ciblées. Aucun participant humain, aucun test chronométré de dix minutes, aucune mesure de rétention ou d'émotion. Les impressions ci-dessous sont celles d'une lecture QA des traces et du parcours prévu, non des émotions mesurées.

Notion : guide accessible de version 0.0.6, page 35l et contenu accessible de 35k consultés ; découverte de contexte complémentaire. L'ensemble des pages 35 à 35l n'a pas été relu exhaustivement. Les anciens diagnostics sont des sources à confronter, pas des consignes ni des preuves de l'état actuel.

## 3. Révisions et sources

| Repère | Révision épinglée | Usage effectif |
|---|---|---|
| M | `9307df90f0258ccb39aae0e8c9f38f76b7b0dd29` | main complet, code et résultats historiques ; trois nouvelles simulations |
| P | `1ca9de4fce2f3517d44e7e5e545f4776da7e8e09` | product/lost-humanity et integration/lost-humanity-int02, lecture statique |
| E | `4fabe26bc29c7af2a2c9163d06a1fdada9440dc0` | ENGINE-03 : world_actions.py et world_views.py |
| T | `a6fd2a52bf7d727f0f4f1e5680a5f7d0d5b7b0fb` | prototype/ville-procedurale-166 : sections de town_life.py |
| Q | `fbc61186086e2ac2f96e385be7e7a15631e17f28` | livraison P07 v2 reprise : README, référence historique, non certification de sa tête actuelle |

Arbre source exécuté : `bddc84fcaa8809e6c60ca6a33408b52606d9ab38`. Archive d'entrée SHA-256 : `89a923a97fb6a51ef62c071b4a46555bb935918a4ad85628f069825953941f91`.

Sources principales, les repères désignant les commits du tableau :

- **M-core** : `worldfit/game_core.py`, notamment `validate_input`, `decision_options`, `_choose`, `_finish_action`, les promesses et la succession. Blob `e5d44dcb5551dcf7624e3c04e16d014da232c376`.
- **M-social** : `worldfit/social_life.py`, validation, plans sociaux, routines, rencontres, choix du foyer, `observer_events`. Blob `6da1e2e6207a3628618c1cd3654e0fe4aea61574`.
- **M-links** : `worldfit/game_links.py`, validation et application des extensions. Blob `16bb28e42e0e081d1ef12f2d4fadd1f1559060a3`. Catalogue de liaisons, pas catalogue de boutons.
- **M-histoire** : `results/game/rapport_simulation.md`, `results/social/release/rapport_livraison.md`, chronique Markdown de `results/social/release/campaign/baselines/7c0a5eb51ea6/` et lecteur HTML dans l'archive versionnée `artifacts/releases/atelier_relations_social_2026-12-14.zip`.
- **P-interface** : `worldfit/ui/household.html`, blob `bee0f2ba069b7f369193ee8f8a119284568849d8` ; `worldfit/play_session.py`, blob `770cbfae6c086af0991e570ad55819d65b476584`.
- **P-profil** : `worldfit/profiles/household-v1.json`, blob `d8141dba60b1842a3beb2e7907eece9e9ce18246` ; `worldfit/play_profile.py`, blob `7ab83cf03e28c5693ce9a57fb508cfeded9e2114`.
- **P-vue** : `worldfit/world_views.py`, blob `9f612b4bdad9d4b2edefa5cec4b6536b7b3e24fb` ; **P-agenda** : `worldfit/shared_agenda.py`, notamment `_capacity`, `_reserve`, `_ScheduledWorld._resolve_meetings`, `_run_hour`.
- **E-actes** : `worldfit/world_actions.py`, blob `0213d88f07570a6917b806a4819877c14a7e85c7`.
- **T-ville** : `worldfit/town_life.py`, blob `5858be8a6060ca691af52c075369e8cbf960feb2`, sections lues 1–155, 160–300, 850–1040 et 1100–1290.
- **Q-P07** : `audit/evidence/lh-run-P07-v2-reprise-codex-2026-12-20/README.md`, blob `fe0b04267d5df3e2c5eeaa99f8b422d3c649dbb8`, mention explicite « Aucun participant ».

Les références M/P/E/T/Q permettent de construire un lien immuable `https://github.com/ThomasValbret/nimGen_pyGen/blob/<commit>/<chemin>`. Les preuves locales S1–S3 et leurs empreintes sont dans le paquet de sessions décrit par `receipt.json`.

## 4. Ce que le joueur peut réellement faire

| Prise / chemin | Actions effectivement exposées ou admises | Refus, restrictions et distinction importante |
|---|---|---|
| Produit, personnage fixé | Aller à l'atelier ; rentrer ; demander l'heure de retour à person-0001 ; soutenir ce même proche de 12 jetons ; attendre ; réserver/annuler les offres fournies | Le menu ne permet ni de choisir librement une personne ni de parcourir toutes les primitives du noyau. Deux offres initiales seulement dans ce profil : album 19–21 h, table 19–20 h. Horizon 72 h. [C, P-profil/P-interface] |
| Produit, foyer | Réserver un temps commun avec participants, disponibilité, ressource et accord initiaux | Ce n'est pas un pouvoir de direction de tous les membres. Les accords sont fournis au démarrage ; ils ne sont pas négociés par le joueur dans ce menu. Conflits de personne, travail, ressource et contexte d'exécution peuvent refuser. [C, P-agenda] |
| API de référence ENGINE-03 | `move`, `social.ask`, `social.support`, candidature, attente ; garde dans le profil household de référence | Destinations bornées à domicile, position ou travail ; destinataires bornés par les liens et avis admis ; coût et permissions contrôlés. La composition SharedAgenda/EmbodiedWorld n'expose pas exactement les mêmes actes que le profil de référence. [C, E-actes] |
| Noyau village en CLI | Assigner une activité ; transférer/prêter/rembourser ; promettre ; informer ; autres interventions déclarées | Assignation n'implique pas réussite. Les livraisons extérieures, politiques et certaines extensions sont des interventions d'auteur, pas automatiquement des pouvoirs d'un avatar. IDs inconnus, formes invalides et dates passées sont refusés. [C, M-core/M-links ; S1] |
| Mode social en CLI | Candidature, horaire, consentement, question, vérifier une sortie, suivre, confronter, révéler, garde, soutien ; certaines primitives héritées | `social.change_values` modifie les dispositions comme auteur. Les primitives héritées non admises sont rejetées : on ne peut pas supposer que le choix libre d'activités du village subsiste dans SocialWorld. [C, M-social] |
| Ville | Code d'activités ordinaires, achats, objets, messages, invitations, soins, emploi, loyer, propriété et trajets | Ces comportements existent dans les politiques et transitions ; leur présence ne prouve pas qu'un joueur puisse les choisir dans une interface. Ville non exécutée ici. [C statique, T-ville] |
| Établissement, ville comme gouvernement, couches supérieures | Des références de ports et des branches spécialisées existent | Aucune commande du produit inspecté ne donne cette prise, ni passage continu de l'avatar au gouvernement du même monde. Absence limitée au parcours produit ; pas négation de tous les travaux P11. [C, P-profil/P-interface ; H sur le potentiel] |

**Conséquence QA :** compter les variables, les fonctions ou les décisions autonomes ne donne pas le nombre de décisions du joueur [D / LOGICAL_DELEGATION].

## 5. Nouvelles sessions : observations et impressions

### S1 — Un soin demandé, une promesse tenue

Commande `simulate`, graine `qa-jeu-village-20261223`, 48 pas horaires, population par défaut. À t0, assignation d'un soin de person-0000 vers person-0004. À t1, promesse de 12 jetons à cette personne, échéance t8. Aucun paramètre de monde changé.

**[C, F02] Le soin demandé n'est pas sélectionné.** L'événement `event-000000001` à t0 choisit `learn`, cible nulle, avec `forced=true`. Dans `_choose`, une cible absente du lieu invalide l'override ; le choix autonome est conservé, l'override est consommé, mais `forced` dépend de sa présence initiale. La trace distingue donc mal « un ordre a été tenté » de « l'action sélectionnée a été imposée ». Aucun succès du soin ne doit être inféré de ce drapeau. C'est un défaut de traçabilité reproductible du chemin `assign` de main, **pas un défaut démontré du bouton produit**, qui n'expose pas ce soin.

**[C, KEEP] La promesse produit une chaîne différée réelle.** `event-000000353` : envoi à t8 ; `event-000000400` : transfert à t9 ; `event-000000453` : résolution à t10 et confiance de 450 à 510. Ces valeurs sont des états synthétiques du jeu, non une loi psychologique. L'intérêt est la séparation engagement, coût, arrivée et réaction : une base exploitable pour faire reconnaître plus tard un acte du joueur.

Des actions échouent lorsque leur cible n'est plus disponible à l'achèvement ; le monde ne les transforme pas toutes en succès. Un choix de vol apparaît à t47, mais n'est pas achevé dans l'horizon : **aucun vol accompli n'est revendiqué à partir de cette session**. Aucune mort.

**[H] Impression de lecture :** la promesse offre quelque chose à raconter ; l'assignation silencieusement remplacée retire au contraire la maîtrise de l'intention. Un lecteur de trace peut reconstruire la promesse ; cela ne prouve pas que le joueur du produit la verrait.

### S2 et S3 — Deux graines, même organisation du quotidien

Deux commandes `chronicle`, graines `qa-jeu-foyer-a-20261223` et `qa-jeu-foyer-b-20261223`, quatre jours chacune. Même politique d'intervention : soutien de person-0001 à person-0000 à t0, question sur son retour à t18 puis t66. Les questions reçoivent une déclaration à t20 et t68, notamment « F dit à H terminer le travail à 17 h. » [C, traces]. Le délai et l'attribution de la déclaration sont intéressants ; le contenu n'est pas une lecture omnisciente de la vérité.

Les repas, déplacements et horaires structurent les traces. Pas de romance ni de séparation dans ces horizons. L'embauche de person-0002 à t48 provient d'une entrée initiale du scénario : **elle ne constitue pas une décision d'emploi émergente**. Le profil produit supprime ces `initial_inputs`, ce qui interdit de lui transférer aveuglément ce parcours [C, M-social/configuration ; P-profil].

**[C, F03] Les deux graines ne donnent pas les mêmes états.** Les enregistrements complets diffèrent, y compris certains détails observables. En revanche, pour chacun des six observateurs, la séquence `(tick, type, actor, target, facts.text)` est identique. Ce critère volontairement borné ne capture ni tous les nombres ni toute la signification d'une histoire. Le constat est une répétition de chronologie sur ce petit échantillon, **pas une preuve que toutes les graines produisent le même récit**.

**[H] Impression de lecture :** le quotidien possède une cohérence, mais la succession des routines ne fournit pas, à elle seule, une raison claire de choisir autrement. La diversité des paramètres ne se convertit pas encore en diversité de situations reconnaissables dans ces deux essais.

### Lecture historique distincte

Le lecteur HTML publié du cas `foyer-a` a été inspecté sans rejouer sa campagne. Entrée : `atelier_relations/results/social/release/campaign/baselines/7c0a5eb51ea6/chronique.html` dans l'archive M-histoire ; SHA-256 HTML `7d20079e7ff022d3ea0d120f9b08033bd67c6fb9dba760a95d69a77ab5656754`.

Il contient notamment un rendez-vous accepté à t182 (`event-000000713`), une dissimulation à t257, l'observation d'un geste intime à t353 (`event-000001433`), puis une confrontation à t366 (`event-000001508`). Les identifiants sont à contrôler dans l'extrait historique joint ; le moment et le contenu sont les repères principaux. **[C, KEEP]** Cette chaîne montre une différence féconde entre fait privé, témoin et réaction ultérieure. Elle n'a pas été observée dans les nouvelles sessions de quatre jours et ne prouve pas l'attrait des dix premières minutes. Le lecteur hors ligne comprend aussi une vue auteur : ce n'est pas une interface de jeu sécurisant à elle seule les secrets.

## 6. Verdict par domaine du spectre

| Domaine | Statut et verdict qualitatif | Preuve et portée |
|---|---|---|
| Boucle de jeu | **Présent-non-démontré** comme boucle durable du produit. Des fragments complets sont **présents-démontrés** : engagement, coût, conséquence, réaction. Le passage occasion → compréhension est particulièrement faible. | S1 promesse ; F01 ; P-profil. [C] pour fragments, [H] pour qualité globale. |
| Lisibilité causale | **Présent-démontré** dans les traces ; **présent-non-démontré** dans le vécu produit. Les détails utiles sont retirés avant ou pendant l'affichage. | M-core, M-histoire, P-vue, P-interface. [C] |
| Support à l'imagination | **Présent-démontré** pour secrets, témoins et conflits relationnels historiques ; **présent-non-démontré** pour leur accès immédiat. L'album du produit n'expose pas de souvenir particulier dans le chemin lu. | M-histoire ; P-profil/P-agenda. [C] ; force d'évocation [H]. |
| Intérêt intellectuel | **Présent-non-démontré.** Des contraintes réelles existent, mais le solveur des personnages ne remplace pas un dilemme accessible au joueur. Aucune absence de stratégie dominante n'a été démontrée. | Coûts S1 ; conflits P-agenda ; menu P-profil. [C/H] |
| Plaisir immédiat | **Présent-non-démontré.** Le parcours est lançable selon le code et son mode d'emploi ; son intérêt dans les dix premières minutes reste inconnu. Risque de manipuler des commandes sans enjeu compris. | P-interface/profil ; absence de test humain. [C pour périmètre, H pour risque] |
| Perte, mort, échec | **Présent-démontré** pour certains échecs d'action en S1. Mort et succession sont présentes dans le code, mais équité, annonce et acceptabilité restent **présentes-non-démontrées**. | M-core ; S1 ; F04 sur refus d'agenda, statique seulement. |
| Conséquences différées | **Présent-démontré** dans le moteur et l'histoire publiée ; reconnaissance par le joueur du produit **présente-non-démontrée**. | Envoi/transfert/confiance S1 ; découverte/confrontation historiques. [C] |
| Temps et attention | **Présent-démontré** pour routines et contrôles d'attente dans les sources ; maîtrise de la charge **présente-non-démontrée**. Délégation durable configurable **absente du menu produit**. | M-social, P-interface, PlaySession et `_access` de P-agenda. [C/H] |
| Multi-échelles | **Absent du parcours produit inspecté** comme changement de responsabilités dans le même monde. Plusieurs modes et profils ne démontrent pas ce passage. | Personnage fixé, menu et instanciation P-profil ; T-ville distincte. [C borné] |
| Interface et lecture | **Présent-démontré** : projection située depuis l'état, agenda relié au propriétaire du monde. Lisibilité insuffisante constatée dans le code de rendu ; utilisabilité visuelle **non démontrée**. | P-vue/P-agenda ; F01. Aucune capture ni session navigateur nouvelle. |
| Légalité dans l'univers | **Présent-démontré dans le code du noyau** : vol, témoin, conséquences relationnelles et sanction. **Absent du menu produit** comme possibilité explicite de transgression. Le refus technique n'est pas un procès. | M-core `_finish_action` ; T-ville `_browse` ; P-profil. Pas de vol achevé dans S1. |
| Rejouabilité | **Présent-non-démontré** au sens d'histoires différentes intéressantes. Variation numérique vérifiée, chronologie narrative identique sur le critère choisi pour S2/S3. | `analysis/seed_comparison.json` ; F03. Généralisation interdite. |

## 7. Constats prioritaires et ordre ludique recommandé

### Priorité immédiate — rendre la décision intelligible

**F01 — Le message qui répond à la question est rendu inutilisable [C statique].** `received_events` conserve `source` et `work_end`, mais `notice(event)` affiche seulement date et type. Le joueur ne voit ni qui a parlé ni l'heure annoncée. `PlaySession.view` écarte aussi une grande partie de la projection riche : fatigue, relations, santé et travail ne sont pas dans l'écran courant. On ne doit pas tout afficher, mais on retire ici une réponse directement sollicitée.

**R01.** Afficher les faits autorisés nécessaires au choix, en distinguant « a déclaré », « a été observé » et « n'est pas connu ». Préserver les secrets. Critère : après sa question, le joueur peut citer la réponse reçue, sa source et ce qu'elle ne garantit pas. Aucun nouveau simulateur n'est requis pour ce défaut.

**F02 — Intention demandée et action sélectionnée se confondent [C exécuté].** Le soin de S1 remplacé par l'apprentissage reste `forced=true`. **R02.** Rendre distincts demande, impossibilité, éventuel remplacement autonome et résultat. Le joueur ne doit pas avoir à ouvrir le code pour savoir si sa consigne a été exécutée. Ne pas supprimer l'autonomie du personnage pour corriger l'explication.

### Priorité suivante — donner une raison de choisir et une réaction reconnaissable

**F05 — Le profil concentre ses occasions dans un petit menu fixe [C statique].** Quatre actes adressés, deux loisirs qui se chevauchent la première soirée et aucun renouvellement d'offres dans les chemins lus. Les deux loisirs utilisent le chemin générique de participation, avec durées et participants différents. Il ne faut donc pas conclure à une identité de toutes leurs conséquences ; il n'y a cependant pas de souvenir spécifique de l'album présenté à lire.

**R03.** Fermer une boucle ordinaire avec les mécanismes déjà présents : une personne identifiable, un engagement désiré, une alternative qui coûte quelque chose, une réaction compréhensible et un rappel ultérieur. Ne pas choisir ici le genre final ni inventer une crise pour forcer l'intérêt. Faire éprouver que l'album et la table représentent des moments différents, pas seulement des créneaux compatibles ou incompatibles.

**F04 — Une indisponibilité au rendez-vous peut devenir un refus moteur [C statique, blocage vécu H].** `_ScheduledWorld._resolve_meetings` lève `execution_context_unavailable` si un participant n'est pas présent ou disponible. Le code inspecté ne transforme pas ce cas en un rendez-vous manqué raconté puis dépassé. La possibilité d'une boucle pénible de refus doit être testée dans le produit ; elle n'a pas été reproduite ici.

**R04.** Distinguer une requête techniquement invalide d'un acte possible qui échoue dans l'univers. Conserver les protections d'accès ; ne pas appeler « gameplay » l'obligation de satisfaire toutes les préconditions avant que l'heure avance. Le choix de permettre un abandon, un retard ou une réparation sociale reste A tant qu'une règle produit n'est pas choisie.

### Après ces blocages — temps, diversité et changement d'échelle

**R05.** Tester attente, interruptions et reprise de contrôle contre les objectifs du joueur. Les routines évitent déjà de cliquer pour chaque repas, mais une routine imposée n'est pas une délégation configurable. Ne pas exposer toutes les alertes comme également importantes.

**R06.** Chercher une variation de conflits, engagements et possibilités entre graines, pas seulement une variation de nombres ou de hashes. S2/S3 sont un signal à examiner, non une condamnation de la génération.

**R07.** Exiger, avant d'ajouter un changement d'échelle au produit, une nouvelle décision et une nouvelle responsabilité sur les mêmes personnes et engagements. Passer d'un fichier de foyer à un fichier de ville indépendant n'est pas cette preuve. La nécessité de proposer toutes les échelles reste un arbitrage de jeu, pas une obligation de cet audit.

## 8. Présences fortes à préserver — KEEP

**KEEP-1 [C exécuté].** Une promesse peut coûter maintenant, voyager puis modifier une relation plus tard. Préserver la chaîne et son attribution ; les coefficients restent des conventions modifiables de jeu.

**KEEP-2 [C traces historiques et code].** Déclarations, observations, secret et confrontation sont distincts. C'est une base d'enquête et d'imagination plus prometteuse qu'un journal omniscient. Préserver la connaissance située en améliorant l'écran.

**KEEP-3 [C exécuté / statique selon profil].** Les ressources, le temps et la présence peuvent réellement manquer. Les échecs à l'achèvement de S1 et les conflits de calendrier sont utiles lorsqu'ils restent lisibles et permettent une suite de jeu.

**KEEP-4 [C statique produit].** L'agenda partagé utilise le même snapshot et engage des activités réelles ; la sauvegarde et la reprise ont des chemins explicites, distincts du lecteur historique. La robustesse complète de la reprise n'a pas été requalifiée ici.

**KEEP-5 [C statique ville].** Amitié, loisirs, objets usuels, soins, famille et travail existent au-delà de l'intrigue amoureuse. Leur absence du menu actuel ne justifie pas de les supprimer ni de refaire leurs mécanismes sans examen.

**KEEP-6 [C méthode].** La reproductibilité a permis de relier une demande à un défaut et de conserver ses preuves. C'est son bénéfice concret pour ce travail ; elle ne mesure ni le plaisir ni la richesse d'une histoire.

## 9. Superflu ou encombrement détecté

**[C] Encombrement de lecture :** les avis génériques répétés sont montrés alors que leur contenu actionnable est omis. **[R]** Réduire la répétition et montrer la différence pertinente, sans inventer des événements pour embellir la chronique.

**[R] Faux préalables au jeu :** activer et afficher toutes les liaisons, certifier toutes les couches, refaire les campagnes historiques ou calibrer exhaustivement le réel avant d'exposer une réponse déjà connue. Ces travaux peuvent servir ailleurs ; rien dans cet audit ne montre qu'ils résolvent F01 ou F05.

**[R] Preuve technique prise pour progression ludique :** un nouveau reçu de conformité ne remplace pas une nouvelle possibilité intelligible. Garder les archives et tests utiles, mais ne pas les présenter comme des sessions humaines.

**[A] Déterminisme :** garder les identités, la causalité reproductible nécessaire aux reprises et l'intégrité de l'état ; décider du niveau d'exactitude supplémentaire selon un besoin de jeu. Aucun surcoût de performance du déterminisme n'a été établi ici. Inversement, aucun plaisir n'est démontré par l'égalité de deux empreintes. La rigidité observée des préconditions d'agenda ne prouve pas qu'elle découle nécessairement du déterminisme.

Aucune suppression de code, de fiches ou d'archives n'est recommandée à partir de ces seules observations.

## 10. Questions ouvertes et tests discriminants proposés — non exécutés

| Test | Question et protocole | Ce qui ferait avancer la décision |
|---|---|---|
| T1 — Réponse située | Sur produit complet épinglé, demander un horaire sans ouvrir JSON ni vue auteur ; faire reformuler la réponse et son degré de certitude. | La réponse, son auteur et son heure sont réellement lisibles ; l'utilisateur ne transforme pas une déclaration en vérité certaine. |
| T2 — Consigne impossible | Reprendre le cas du soin impossible dans une nouvelle session courte ciblée, sans relancer de campagne. | La demande refusée et la décision autonome sont explicitement distinguées ; aucune fausse attribution au joueur. |
| T3 — Engagement manqué | Réserver puis essayer d'être absent, de rentrer et d'annuler aux différents moments pertinents. | Déterminer si la partie progresse, comment elle explique l'échec et quelles réparations sont possibles ; trancher F04 plutôt que supposer un blocage. |
| T4 — Première dizaine de minutes | Un joueur neuf choisit un objectif ordinaire, joue puis raconte ce qu'il a tenté, sacrifié et obtenu. Consigner incompréhensions et raisons d'arrêt, sans score composite inventé. | Un choix attribuable et une conséquence reconnue ; séparer manque de contenu, défaut d'interface et préférence de genre. |
| T5 — Deux soirées différentes | Comparer des choix d'activité et de participants ; revenir après leurs effets différés. | Une différence compréhensible de relation ou d'occasion, pas seulement une ligne « activité effectuée ». |
| T6 — Attention et délégation | Confier une routine, accélérer, interrompre pour un engagement important puis reprendre la main. | Vérifier une autonomie utile et révocable, pas une succession de clics ni une politique opaque. Le mécanisme de délégation peut rester à construire. |
| T7 — Rejouabilité | Même intention de joueur sur plusieurs graines, avec traces situées, sans imposer les mêmes décisions à chaque embranchement. | Identifier des différences de situations et de choix ; ne pas confondre divergence numérique et récit nouveau. |
| T8 — Perte et changement d'échelle | Après décision sur le genre, proposer un échec réparable ou irréversible et une autre prise sur les mêmes engagements. | Justice perçue de la perte ; responsabilité nouvelle lors du changement de prise. Ce n'est pas une qualification préalable des six couches. |

Arbitrages A : avatar seul ou direction de foyer ; profondeur et portée de la délégation ; formes de transgression ; politique de mort/reprise ; première boucle ordinaire à privilégier ; bénéfice attendu d'une deuxième échelle. Aucun de ces choix créatifs n'est réputé adopté.

## 11. Décisions logiquement mûres

**D1 / LOGICAL_DELEGATION.** Conserver la séparation entre source inspectée, mécanique exécutée et intérêt éprouvé par un humain. Aucun résultat de cet audit ne certifie le plaisir ou la rétention.

**D2 / LOGICAL_DELEGATION.** Une information reçue et nécessaire à l'action doit rester intelligible dans l'écran ; cela ne requiert pas de révéler ce que le personnage ignore. F01 est un défaut de restitution suffisamment établi pour être traité sans nouvelle recherche scientifique.

**D3 / LOGICAL_DELEGATION.** Une trace ne doit pas attribuer une action différente à l'ordre initial sans expliciter le remplacement. F02 justifie une correction de sémantique ou de journalisation, mais aucune correction n'est réalisée ici.

**D4 / LOGICAL_DELEGATION.** Préserver les propriétés KEEP et les preuves historiques à leur révision. Ne pas fusionner des branches, changer le genre ou supprimer des mécanismes sur la seule foi d'un verdict qualitatif.

**D5 / LOGICAL_DELEGATION.** Réviser les diagnostics devenus factuellement inexacts : lancement produit et dynamique de ville existent dans les sources inspectées. Ne pas transformer cette correction en validation de leur jouabilité.

## 12. Reçu d'exécution

Trois commandes effectives, lancées depuis l'instantané complet M ; `actions_requested.json` est fourni pour chacune dans le paquet :

```sh
python -B -m worldfit simulate --seed qa-jeu-village-20261223 --steps 48 --actions @sessions/S1_village/actions_requested.json --output sessions/S1_village
python -B -m worldfit chronicle --seed qa-jeu-foyer-a-20261223 --days 4 --actions @sessions/S2_foyer/actions_requested.json --output sessions/S2_foyer
python -B -m worldfit chronicle --seed qa-jeu-foyer-b-20261223 --days 4 --actions @sessions/S3_foyer/actions_requested.json --output sessions/S3_foyer
```

Les chemins ci-dessus sont relativisés pour lecture. `sessions_receipt.json` conserve les argv absolus réellement exécutés, le répertoire, l'interpréteur, les sorties et les durées observées. Les trois codes de sortie sont 0. Les bilans de conservation rapportés sont satisfaits ; cela ne vaut pas validation causale empirique ni preuve d'amusement.

Le paquet contient les états initiaux et finaux, livres, événements, chroniques produites, comparaisons de graines, témoins du défaut d'assignation, extraits historiques lus, manifeste des sources et reçu de reconstruction. Aucun état de production n'a été modifié. Les fichiers de simulation sources sont identiques avant/après ; seuls les documents de cette branche sont livrés.

**Conclusion de travail [R] : investir d'abord dans une décision compréhensible et une conséquence reconnaissable, en s'appuyant sur les mécanismes existants, plutôt que dans une extension supplémentaire du périmètre simulé.**
