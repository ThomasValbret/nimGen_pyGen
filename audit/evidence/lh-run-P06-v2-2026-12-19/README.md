# Lost Humanity — P06 v2

Lire composition_report.md pour les résultats, decision_P06.md pour les décisions, evidence/pass1_provenance.json pour le rapport source, puis gate_receipt.json et publication_receipt.json. Le paquet conserve les interfaces P06 et les 32 ouvertures individuellement instruites. Le script registers.py régénère les tables à partir des commits épinglés dans input_lock.json. Les entrées new data/ sont des instructions de port; les données de campagne sont dans les bruts synthétiques et n’incluent aucune microdonnée humaine.

Le profil exécuté est P06.V2.fixture.1. La publication scellée porte un répertoire d’évidence conforme à l’orchestrateur, équivalent à audit/P06/v2. Les preuves V1 sont référencées par SHA et restent accessibles dans leur branche.

Pour rejouer, ouvrir la recette evidence/recipes/python-final.json, remplacer commit et directory par l’identifiant et le chemin du paquet scellé, puis utiliser le SHA-256 de la nouvelle recette avec lh.py run. Conserver l’entrée P05-J vérifiée. Le paquet Python utilise la version de NumPy exposée par le runtime verrouillé et les opérateurs propriétaires inchangés. Les six sorties brutes sont comparables octet pour octet dans le profil enregistré. La recette Nim distincte contrôle le témoin entier. Le reçu réel, extérieur au manifeste, contient la vérification indépendante depuis Git.
