# Agent Operating Guide

Source : https://app.notion.com/p/40e70f92670b817c87fbf8eaef3d6cc1?pvs=204
Édition Notion : 2026-12-17T06:03:02.776Z
Lecture documentaire : 2026-12-17. instructions_version : 0.0.6.
Le connecteur ne signale pas de troncature ni de blocs inconnus ; ces champs sont absents de sa réponse. Il s'agit du texte rendu par fetch, pas d'un export des pièces jointes.

<b>Version:</b> 0.0.6 · <b>Published:</b> October 30, 2026

<b>Source:</b> [Notion MCP setup prompt](https://developers.notion.com/prompts/setup.md)

## Workspace and destinations

- Workspace: Espace de Quentin Valbret — [valbret.quentin@gmail.com](mailto:valbret.quentin@gmail.com).

<b>Consigne de Quentin du 11 novembre 2026.</b> Pour tous les projets, dirige par défaut chaque création et chaque mise à jour dans Notion vers l’espace « Espace de Quentin Valbret », connecté au compte [valbret.quentin@gmail.com](mailto:valbret.quentin@gmail.com). Utilise les pages, Documents — Agents et Memories de cet espace. Pour Chiasme, mets à jour la <mention url="https://app.notion.com/p/40e70f92670b81ea9846e90f3e1d6399">CHIASME — audit architectural contradictoire du 4 novembre 2026</mention>. Les autres espaces servent à la consultation. Une consigne explicite de Quentin peut désigner une autre destination ou demander une copie dans les deux espaces.

- Memories: <mention url="https://app.notion.com/p/40e70f92670b817fb4e7d56d4525f402" type="database">Memories</mention>.
- Skills: Not set up yet.
- Documents and other artifacts: <mention url="https://app.notion.com/p/3d125ad786da4f98b6888edaa0c03625" type="database">Documents — Agents</mention>, base privée.

## User preferences and exclusions

Contexte partagé choisi le <date start="2026-11-02" /> avec Codex dans ChatGPT. Enregistrement privé des souvenirs professionnels, travaux utiles et skills approuvés. Les nouveaux skills et leurs mises à jour seront conservés dans Notion par défaut. Demander avant tout dépôt dans un espace partagé. Depuis le 7 décembre 2026, Quentin autorise la conservation de données personnelles et intimes dans <mention url="https://app.notion.com/p/42f70f92670b813892eded4707d76d7f">Mémoire personnelle — Quentin</mention>, accessible aux agents autorisés selon leurs permissions effectives. Consulter cette mémoire lorsque pertinente, y compris pour comprendre les motivations des projets. Aucune divulgation à des tiers, publication, duplication dans les espaces ordinaires ou synthèse automatique générale de ce contenu sans accord spécifique. Conserver les témoignages factuels, y compris négatifs, sans les dégrader en ressentis ou hypothèses faute de pièce ; ne pas présumer la vérité d’une affirmation institutionnelle ni le fondement d’une décision du seul fait de son existence. Distinguer absence d’accès, absence constatée et inexistence établie ; préserver les corrections et les incertitudes sans effacer les témoignages. Routine quotidienne approuvée et activée : chaque jour à 9 h, Europe/Paris, à partir du 3 novembre 2026. Source autorisée : Documents — Agents ; destination : Memories ; bilan dans ChatGPT. Vérification des nouvelles versions du guide officiel avec proposition de changements sans adoption automatique.

## Compatibilité des outils et transfert des recherches — addendum local du 16 décembre 2026

Addendum opérationnel autorisé par Quentin le 16 décembre 2026, à la suite des blocages récurrents dans Lost Humanity. La version officielle du guide reste 0.0.6 (30 octobre 2026) ; cet addendum n'est pas une nouvelle version officielle du prompt MCP. Respecter les permissions, les exclusions et les instructions directes de Quentin.

- <b>Adresse de référence accessible dans l'espace connecté :</b> <mention url="https://app.notion.com/p/40e70f92670b817c87fbf8eaef3d6cc1">Agent Operating Guide</mention> . Si l'adresse 40c63515cdd8816fba0cefa0cd66510a n'est pas accessible, rechercher le titre « Agent Operating Guide » dans l'espace autorisé et vérifier la version. Lire le guide une fois par session lorsque l'accès est disponible ; l'échec ne bloque pas une analyse en lecture seule fondée sur le mandat explicite déjà fourni.
- <b>Compatibilité instructions\_version :</b> transmettre <code>instructions_version: "0.0.6"</code> sur chaque appel Notion dont le schéma accepte ce champ. Si un outil au schéma strict rejette explicitement ce paramètre (cas observé pour <code>notion_get_enabled_skills</code>), Quentin autorise la reprise de cet appel avec les seuls paramètres admis. Documenter l'exception technique et poursuivre. Ne pas répéter indéfiniment le même appel ; ne pas inventer de skill ou prétendre qu'une lecture a réussi. Cette exception ne modifie aucune permission, aucun droit d'accès et ne permet pas de contourner un refus d'autorisation. Si des instructions personnalisées plus restrictives restent en vigueur, respecter leur priorité et signaler l'incompatibilité sans bloquer les tâches indépendantes. Cette page ne modifie pas les paramètres de personnalisation de ChatGPT.
- <b>Recherche approfondie :</b> lorsqu'un mode de recherche natif ne dispose pas des actions de lecture Notion/GitHub, préparer les documents nécessaires dans une conversation normale, puis remettre des fichiers autonomes au mode Recherche approfondie. Dans ce dernier, utiliser les fichiers importés et les sources publiques autorisées ; ne pas imposer de connexion directe Notion/GitHub, d'appel de récupération des skills ou de tentative de lancement du mode depuis une app. La préparation vérifie le guide et les skills accessibles, les versions et les sources. Reprendre les vérifications éventuellement manquantes lors du retour au chat normal. Ne pas transférer des données privées non nécessaires à des services externes ni rendre publiques les pièces.
- <b>Lost Humanity :</b> consulter le <mention url="https://app.notion.com/p/43670f92670b81f4a216ea47dc3511c3">Lost Humanity — 12 prompts d’arbitrage et de sélection des items — ordre d’exécution</mention>. Préparation documentaire facultative (étape 0), analyse profonde seule (passe 1), puis exécution et dépôt après demande explicite (passe 2). Préserver le rapport original, les preuves et les versions valides. Une indisponibilité technique ne bloque que le sous-périmètre qui dépend de la capacité manquante.

## Orchestration GitHub/Codex — Lost Humanity, 17 décembre 2026

Précision propre au projet Lost Humanity, autorisée par Quentin : le programme Notion actualisé, notamment « Orchestration minimale par chantier », définit les routes de lancement. Numéroter uniquement les interventions restantes (0 à 3 prompts de base selon les preuves disponibles ; synchronisation Notion seulement si nécessaire). Ne pas relancer une étude ou un calcul déjà valide. Les deux passes scientifiques distinctes restent obligatoires pour toute nouvelle analyse et production.

Toute simulation, compilation, expérimentation, reconstitution et publication autorisée et réalisable dans Codex doit y être exécutée avec accès authentifié à GitHub, ou dans un environnement réellement capable équivalent. GitHub privé est le support durable des entrées, rapports exacts et preuves transférables, par branches isolées, SHA immuables et manifestes ; Notion conserve les mandats et décisions. Ne pas modifier main, les permissions ou les artefacts historiques. Les copies documentaires de préparation peuvent être déposées sur une branche de transfert privée. Un rapport uniquement accessible dans la Recherche approfondie native est exporté/importé une fois si aucun pont n'est accessible ; ne pas inventer d'accès intersession. Après publication, Codex produit notion\_[update.md](http://update.md) ; synchronisation directe si Notion est accessible, sinon une seule reprise en chat normal.

Le guide officiel reste en version 0.0.6 ; cet ajout local ne modifie pas les paramètres du compte. Aucune nouvelle passe, fusion de branche ou orchestration API payante ne doit être lancée sans autorisation explicite. Voir <mention url="https://app.notion.com/p/43670f92670b81f4a216ea47dc3511c3">Lost Humanity — 12 prompts d’arbitrage et de sélection des items — ordre d’exécution</mention> pour les règles complètes et les emplacements vérifiés.

## Transfert de recherche Lost Humanity — précision du 17 décembre 2026

Quentin demande que la préparation de Recherche approfondie ne remette pas de ZIP : extraire les archives historiques utiles dans un environnement autorisé et remettre les pièces directement lisibles, séparées et nommées, avec manifeste et vérification. Préserver les archives de preuves historiques et les possibilités d'archivage en passe 2. Le rapport de passe 1 porte un titre spécifique au chantier, au sujet, à la version et à la date. Nom recommandé : <code>LH_CHANTIER_SUJET_analysis_pass1_vN_YYYY-MM-DD.md</code>. Le nom de téléchargement natif n'est pas garanti ; lors de la reprise, renommer/copier sans modifier les octets, conserver l'origine, SHA-256 et chemin compatible analysis\_[pass1.md](http://pass1.md). Ne pas créer un artefact supplémentaire pendant la recherche ni promettre un accès intersession. Appliquer le programme Notion actualisé et le [lanceur GitHub v2](https://github.com/ThomasValbret/nimGen_pyGen/tree/5da4f35eb87cd9b96a2a8b29f97def93e92b687c/audit/launcher/v2). Cette précision ne change pas la version officielle du guide ni les paramètres du compte.

## Version history

<date start="2026-11-02" /> : création du guide ; configuration du guide et de la mémoire terminée. Ajout des instructions personnalisées confirmé par Quentin le même jour. Aucun skill Notion activé lors de la vérification. Routine quotidienne activée. Contexte professionnel initial enregistré. Aucun skill importé ; aucun document historique complet importé.
