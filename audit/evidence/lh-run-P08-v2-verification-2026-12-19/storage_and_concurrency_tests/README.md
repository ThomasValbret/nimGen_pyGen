# Stockage, concurrence et reprise

Les [tests du paquet v2 initial](parent_tests.md) décrivent transferts, reprises, compaction et enquête P07. Le [rejeu indépendant](../evidence/parent_replay/) enregistre 144 contrôles et les quinze SIGKILL locaux. P07 rejoue une question incarnée avec antécédent daté et réception différenciée. P06 v2 rejoue son checkpoint conjoint F/H.

Le [complément](../scripts/contention.py) soumet deux réservations distinctes à deux processus locaux qui lisent le même stock. Les reçus couvrent les deux ordres imposés, douze départs synchronisés, la version obsolète, l’engagement unique, le bilan du stock, l’obligation pendante, la date de réception et le retry. Le même scénario appelle le résolveur du lot P05‑J avec et sans priorité déclarée. [Résultats bruts](../evidence/raw/contention.json)

Le [témoin P05‑F](../evidence/source_witnesses/p05f_export19_replay.json) reprend trois admissions et neuf refus, dont mandat révoqué à l’engagement. Le [témoin P05‑J](../evidence/source_witnesses/p05j_omitted_anchor.json) documente la perte d’ancre acceptée par l’ancien lecteur de fixture et refusée par le lecteur exact.

Panne OS, alimentation, média, multifôte, archive froide distante et réception externe restent non éprouvées dans ces campagnes.
