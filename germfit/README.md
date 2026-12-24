# Germes — admission G0 (partielle)

Python 3.11+ ; bibliothèque standard uniquement. Depuis la racine du dépôt :

```sh
python -S audit_monde.py
python -S -m germfit --smoke --output admission.json
python -S -m unittest discover -s tests -p test_germes_g0.py -v
```

L'auditeur renvoie **2** pour `G0_PARTIAL`, **1** pour un blocage. Il ne renvoie
pas de réussite globale tant que les portes d'intégration sont ouvertes.
`--output` refuse d'écraser un reçu existant.

Le contrôle compare le contenu complet de main épinglé, pas son historique Git.
Les nouveaux fichiers G0 sont épinglés séparément dans le reçu de publication.
Le nouveau test et les caches Python sont exclus de la projection historique.
La campagne sociale publiée est vérifiée par empreintes, **jamais rejouée** ici.
Le smoke test est une nouvelle fixture de compatibilité du foyer hérité,
**pas** un laboratoire, une colonie, une démo Germes ou un essai humain.

Le noyau est inchangé. Le raccord navigateur/SQLite/ville/P07/ENGINE-03 reste
ouvert ; les éléments déjà présents sur d'autres branches ne sont pas déclarés
absents du projet. Les contrats, programmes et robots Germes ne sont pas livrés.

Plan et backlog : page Notion 35m, §10. Aucune analyse ni aucun plan de jeu
n'est déplacé dans ce README. Les reçus machine se trouvent dans
`receipts/germes/G0/`.
