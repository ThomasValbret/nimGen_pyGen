# Lost Humanity — P00 — Récupération des acquis

La baseline P00 reste qualifiée **G0 PARTIAL**. Les sept fichiers de référence et les quatre pièces associées sont ceux de la livraison du 14 décembre 2026. Le dépôt de récupération ajoute les originaux dont les octets ont été retrouvés et contrôlés. [Baseline P00 au commit historique](https://github.com/ThomasValbret/nimGen_pyGen/tree/29e4256a43a9b78732efafb7d8b8f53d6d5627bd/audit/P00)

- [Rapport de récupération](LH_P00_audit-des-acquis_recovery_v1_2026-12-18.md) et [reçu G0](gate_receipt.json).
- [Verrou des sources](input_lock.json), [manifeste](manifest.json), [relais](handoff.json) et [reçu de publication](publication_receipt.json).
- [Originaux restaurés](originals/), [journal de contrôle](logs/verify_recovery.json) et [état des pièces restantes](logs/recovery_access.json).

Dans un clone disposant du commit P04x référencé dans le verrou, vérifier la livraison depuis la racine du dépôt.

```sh
python -B audit/P00/scripts/verify_recovery.py
```

Si le ZIP original est fourni, la même commande accepte `--proof-zip /chemin/Lost_Humanity_P00_preuves_2026-12-14.zip`. Elle contrôle la taille, le SHA-256, le CRC, la couverture et les 355 entrées du manifeste interne, puis recoupe les empreintes des 30 comparaisons du reçu historique.
