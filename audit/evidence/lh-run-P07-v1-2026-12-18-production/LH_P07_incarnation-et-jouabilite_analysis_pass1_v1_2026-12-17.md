LOST HUMANITY — P07 — Prompt 2/2\
Production, expérimentation et dépôt\
Mandat : §10\
Sujet : Incarnation et jouabilité\
Version : v1\
\
ENVIRONNEMENT : Codex Cloud ou local\
Connecteurs : GitHub authentifié en lecture/écriture ; shell Python/Nim ; Notion facultatif.\
\
Relis le mandat actualisé et le guide si accessibles.\
Programme Notion : https\://app.notion.com/p/43670f92670b81f4a216ea47dc3511c3\
Guide : https\://app.notion.com/p/40e70f92670b817c87fbf8eaef3d6cc1\
Dépôt : https\://github.com/ThomasValbret/nimGen_pyGen\
Lanceur v2 : https\://github.com/ThomasValbret/nimGen_pyGen/tree/5da4f35eb87cd9b96a2a8b29f97def93e92b687c/audit/launcher/v2\
Orchestrateur testé : https\://github.com/ThomasValbret/nimGen_pyGen/tree/ba70ba3ffc697fbdaaebcec69f54d598b99a8665/audit/orchestrator\
\
\
RAPPORT ORIGINAL — produit par Prompt 1 de ce parcours:\
LH_P07_incarnation-et-jouabilite_analysis_pass1_v1_2026-12-17.md\
ou export original identifiable par son titre et sa provenance. Conserver analysis_pass1.md.\
\
\
SOURCES AMONT  :\
Prototype worldfit — Git 9307df90f0258ccb39aae0e8c9f38f76b7b0dd29\
Emplacement : racine du dépôt\
Fichiers : worldfit/, data/catalogue/, data/game/, data/SOURCES.md, data/evidence_bindings.json, recipes/empirical/, tests/, results/, pyproject.toml, docs/causalite_sociale.md\
\
P02 v2 — Git 94fd654febe73f0c54c094fbd17e37aec80f8662\
Emplacement : audit/P02/v2/\
Fichiers : candidate_items.jsonl, crosswalk.csv, item_contracts/, M40_port_spec.json, mechanism_contracts_candidates.jsonl, functional_hierarchy.json, historical_schema_fields.json, producer_role_rules.json, historical_producer_routes.jsonl, specialized_mechanism_review\.jsonl, dependency_edges.csv, scc_plan.json, gaps.csv, gate_receipt.json, source_manifest.json, review_receipt.json\
Archive ou transfert conditionnel : G2_v2_nimGen_pyGen_94fd654.zip et Lost_Humanity_P02_complement_historique_2026-12-15.zip — sources du projet ; préférer les fichiers Git déjà disponibles.\
\
P03-R — Git 6cffe91b1e6be3c90b781eb8dfc9b99eb4f2f8fa\
Emplacement : audit/P03_reconciliation/v1/\
Fichiers : G1R/, G1R/KEEP.json, decision_register.jsonl, contracts/, mechanism_scheduler_matrix.jsonl, temporal_overlay.jsonl, adapter_worklist.jsonl, P04_port_diff.jsonl, handoff/, gate_receipt.json, manifest.json\
\
P04 v2 et récupération — Git 9fb1c032d4410293086d6b88a503efb9ea2cad97\
Emplacement : audit/P04/v2/\
Fichiers : analysis_pass1.md, research_P04.md, representation_contracts.jsonl, boundary_ports.json, initial_world_schema.json, data_inventory.csv, refine_tests.json, benchmark_P04.csv, decision_P04.md, handoff.json, manifest.json, scripts/, evidence/, recovery/local_2026-12-16/\
Archive ou transfert conditionnel : Dernière récupération publiée : privilégier GitHub, pas de nouvel import ZIP nécessaire pour ces fichiers.\
\
P05-J — composition — Livraison à rechercher ou attendue ; SHA non confirmé\
Emplacement : audit/P05/integration/vN/\
Fichiers : function_registry.jsonl, function_crosswalk.csv, composition_receipt.json, open_ports.jsonl, g2_delta_index.json\
\
P06 — Livraison à rechercher ou attendue ; SHA non confirmé\
Emplacement : audit/P06/vN/\
Fichiers : tech_crosswalk.csv, technology_candidates.jsonl, prerequisites_edges.csv, research_actor_contracts.jsonl, policy_acts.jsonl, adoption_effects.jsonl, tech_campaign_specs/, decision_P06.md\
\
PASSE 2 AUTORISÉE. Récupère le rapport original et les entrées exactes. Utilise import-report de l'orchestrateur lorsque son format est compatible ; sinon préserve le fichier original et sa provenance sans réécriture. Ne fabrique pas un rapport manquant. Verrouille les SHA, exécute les expérimentations et ajustements nécessaires, calibrations hors simulation sortie par sortie, tests de composition et non-régression. Ratifier les décisions logiquement nécessaires dont les preuves suffisent. Pour les recettes exécutables, utiliser run après contrôle des droits et empreinte approuvée ; review, publish et verify-publication selon le README. Produis le dossier complet et notion_update.md. Distingue preuve synthétique, empirique, causale et jouabilité.\
\
SORTIES ATTENDUES :\
audit/P07/v1/\
player_roles.json, action_registry_candidates.jsonl, observation_contracts.jsonl, game_world_neutrality_tests/, instruments_spec.json, playtest_protocol.md, results/, decision_P07.md\
analysis_pass1.md (original exact), rapport nommé, input_lock.json, manifest.json, gate_receipt.json, handoff.json, notion_update.md, publication_receipt.json, README, scripts, données autorisées, logs et preuves brutes\
\
Utiliser le chemin historique si récupération ; si publication par l'orchestrateur, audit/evidence/lh-run-ID/ ou la destination autorisée effective, consignée dans le handoff. Ne rien écraser.\
\
RÈGLES COMMUNES : simulation ET jeu, G1R applicable, G2 v2 préservé. KEEP des items, contrats, fonctions et preuves valides. Ne pas rouvrir les décisions mûres sans contre-preuve. Ne pas inventer d'UID, de port, de fichier, de mesure ni de publication. Les SHA indiqués sont des références vérifiées ; examiner les livraisons plus récentes avant exécution. Les chemins vN sont des destinations proposées. Ne pas modifier main, écraser les preuves ou fusionner les branches historiques. instructions_version 0.0.6 lorsque le schéma le permet. Limiter les blocages aux sous-périmètres concernés. Pour P05, rester strictement dans le lot et ses dépendances.\
\
[@GitHub](plugin://github@openai-curated-remote?remotePluginId=plugin_connector_1p_1a69035c238881919c4190932b2df699) [@Notion](plugin://notion@openai-curated-remote?remotePluginId=plugin_asdk_app_69c18c28f1188191bf5b8445c4ab0a2e) \
