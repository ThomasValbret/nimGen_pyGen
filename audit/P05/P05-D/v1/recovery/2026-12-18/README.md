# Récupération et publication P05-D v1

Le dossier [historique du lot](../..) porte les 51 fichiers de la livraison d'origine. Le [rapport de récupération](LH_P05-D_foyers-travail-et-vie-quotidienne_rapport-recuperation_v1_2026-12-18.md) décrit leur provenance. Le [reçu de publication](publication_receipt.json) indique le commit vérifié et les résultats de la relecture depuis GitHub.

Contrôler la livraison depuis la racine du dépôt avec Python 3.

```sh
python -B audit/P05/P05-D/v1/recovery/2026-12-18/scripts/verify_recovery.py
```

Le contrôle lit le [ZIP d'origine](../../original/Lost_Humanity_P05-D_v1.zip), vérifie ses entrées, le [manifeste historique](../../manifest.json), leurs copies au chemin historique, les paquets gzip de transfert et le SHA-256 de la trace brute. Pour contrôler le rapport depuis les seuls fragments, copier [original/pass1.gz.part00 à part03](../../original) et [restore_analysis.py](../../restore_analysis.py) dans un dossier de travail neuf en gardant cette arborescence. Lancer `python -B restore_analysis.py` puis comparer le résultat au SHA-256 dans [original/provenance.json](../../original/provenance.json).

Le [verrou des entrées](input_lock.json) conserve les commits et les chemins vérifiés. Les [contrôles historiques](../../README.md) et leurs sorties d'origine sont disponibles pour les travaux autorisés ultérieurs. Le [reçu historique de porte](../../gate_receipt.json) fixe la portée scientifique de la livraison.
