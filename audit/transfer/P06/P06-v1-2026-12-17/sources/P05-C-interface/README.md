# P05-C v1 — livraison partielle

Les scripts de campagne, de périmètre et de contre-exemples ont été publiés. Les résultats intégraux originaux, le registre complet des fonctions, le manifeste SHA-256 local et analysis_pass1.md sont dans l'archive remise à Quentin Lost_Humanity_P05-C_v1.zip, SHA-256 efbd12eed4cda908e6bc9855e53e7004759ae7efe2b069fbf5b88bb670410c52. Le dépôt distant n'est pas le paquet intégral. Le rapport pass1 original a été copié à l'identique avant toute production, SHA-256 35d2362028cfbeb00ddbaeb73a1ed5607957f8c6e7a42ba7cdf3d23d337ef7e7.

Rejouer dans une copie indépendante du dossier :

```sh
python -m pip install numpy==2.3.5 scipy==1.17.0 pytest
python -B scope_build.py /chemin/vers/snapshot-G2-94fd654
python -B campaign.py --g2-root /chemin/vers/snapshot-G2-94fd654
python -B counterexamples.py
```

Le scope peut varier dans l'ordre des rôles issus d'ensembles Python non ordonnés. Les temps CPU varient. Ne pas présenter ces commandes comme une réexécution depuis le dépôt distant déjà effectuée. Les observations sont synthétiques, aucune estimation sur des humains, aucune insertion des nouvelles fonctions dans le runtime. Les 21 OWNED restent ouverts. Voir decisions.jsonl et gate_receipt.json.

Publication_manifest.json référence les fichiers relus à 68500ad91cadf289173111db836be6619c3b9bc6; le README de cette livraison remplace celui de la publication intermédiaire.
