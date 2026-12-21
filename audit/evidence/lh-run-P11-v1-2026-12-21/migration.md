# Migration G2 v2 vers le registre G5 v1

G5 ajoute une version de lecture du registre. Garder G2 et les historiques accessibles sous leurs commits d’origine. La migration documentaire conserve une bijection d’UID pour les 3 632 candidats, 158 payloads protégés identiques, les cinq nouvelles entrées de provenance et les surcouches META séparées des contrats parents. Les compteurs, engagements, journaux et réservations des mondes existants exigent un plan de migration de monde propre à leurs versions.

1. Vérifier la livraison et les entrées épinglées.
2. Compiler le registre vers un dossier neuf avec le verrou.
3. Générer et examiner la table de migration documentaire avec le script ci-dessous.
4. Pointer les consommateurs documentaires vers G5 dans une nouvelle configuration explicite. Maintenir les consommateurs historiques sur leurs SHA. Résoudre les ports d’instance dans le DAG avant tout raccord runtime.
5. Pour revenir à G2, remettre la configuration précédente. Les cinq lignes documentaires et les deux surcouches restent visibles dans G5.

~~~sh
python3 -B scripts/migrate_catalogue.py --package . --repo /chemin/clone --out /chemin/plan-de-migration.json
~~~

Le script produit un plan append-only. Toute création d’alias, rupture d’identité ou modification d’autorité détectée fait échouer la migration documentaire. Une évolution intentionnelle exigerait un delta analysé et une migration versionnée séparée.
