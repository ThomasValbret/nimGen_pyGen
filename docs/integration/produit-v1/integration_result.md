# Lost Humanity — INT-02 · Résultat d’intégration

**READY_FOR_PRODUCT.** Les opérations d’INT-01 ont été appliquées depuis la base `9307df90f0258ccb39aae0e8c9f38f76b7b0dd29`. Le plan provient de `audit/product-selection-v1` au commit `b4a6f7c77ef58ace11e41e6f17b5f186b6bc0a9d` et garde le SHA-256 `0cf8e0915f5bb9de84e9639eb2e2171f759006e55bb894421c44ababc406804e`. La recette finale porte sur l’archive source neuve du code `76f1ba00786eab46367008c104914bfd4dd210cc`. [Plan consommé](integration_plan.json) · [Reçu du code testé](integration_receipt.json)

## Changements intégrés

- Les lots L0 à L7 donnent l’arbre sélectionné `e7599aa9e9979be8b39e1aafbfc3568b2b56a6d7` avant corrections. 13 cherry-picks et 16 extractions, dans l’ordre prévu. Les commits et chemins sélectionnés, le motif et les SHA-256 des patches sont dans le reçu. Les commandes avaient chacune une sortie neuve. [Patches exacts](extractions.tar.gz)
- Les opérations ont été appliquées sans conflit. Une ligne blanche finale de `scripts/session.py` a été signalée par Git. Les octets de la source P07 ont été conservés, ainsi que les dépendances de test sous `audit/`. Les manifestes historiques restent à leurs révisions.
- Le profil joueur `LH.product.household.v1` branche l’interface issue de P07 sur `EmbodiedWorld`. Le propriétaire `D.social` conserve le personnage, les réservations, les comptes et les actes sur la même chronologie. G porte les accords préalables du scénario. Deux activités gratuites et annulables selon leur contrat permettent d’éprouver un créneau disputé. Le soutien de 12 jetons utilise le transfert du noyau social. SQLite garde ses écritures durables. Le témoin de reprise confirme l’identité, l’ancre, le préfixe et les destinataires.
- En ville, la préparation des actions précède la mutation horaire. Le format v2 ordonne les contacts à la génération. La reprise v1 demande une migration explicite qui conserve les listes historiques. L’accès à l’installation initiale est documenté pour une archive source complète sur Linux.

## Produit exécutable testé

| Contrôle | Résultat |
| --- | --- |
| Suite finale | **255 tests passés** sur archive source neuve hors dépôt et sans PYTHONPATH. Les commandes ciblées ont été exécutées après les lots d’origine |
| Interface | Chromium 156, bureau et mobile. Consultation neutre, seconde réservation refusée, action de soutien, déplacement incompatible sans mutation, interruption sur avis reçu, fermeture et reprise à 20 h, activité terminée à 21 h |
| Reprise et compte | Panne injectée de part et d’autre du commit, retry idempotent, déficit de préfixe et audience manquante refusés. Même identité et même compte dans le pas de jeu et dans sa projection |
| Monde autonome | Le foyer atteint et reprend son horizon de 72 h. Ville exécutée pendant 48 h, 166 habitants vivants, 725 trajets, 21 achats, 8 rendez-vous terminés et bilans eau, énergie, médicaments, monnaie et dette sans résidu |
| Reproductibilité et héritage | Deux processus ville à 18 habitants et 24 h avec deux `PYTHONHASHSEED` donnent des exports identiques. Chronique de 48 h inchangée à graine fixée, 158 UID égaux, 8 artefacts de catalogue régénérés. Rejoueurs P07 legacy 37/37 à leurs entrées |


Sur la machine de recette, l’interface a rejoué le parcours en 22,15 s. Le foyer autonome a pris 99,92 s pour 72 h et sa reprise, avec environ 30 MiB de mémoire résidente maximale et 7,3 Mo de SQLite après fermeture. La ville à 166 habitants a pris 61,22 s pour 48 h et environ 1,53 GiB de mémoire résidente maximale. Ces mesures décrivent les deux scénarios exécutés. [Extraits des journaux](essais-int02.log)

```bash
mkdir -p parties
python -m worldfit play --db parties/foyer.sqlite
python -m worldfit play --db parties/foyer.sqlite --resume
```

Arrêter le premier serveur avant la seconde commande. Les deux commandes ont ouvert le profil sur le port par défaut depuis l’archive source neuve. [Parcours et conditions de reprise](lancement.md)

## Périmètre et jouabilité humaine

La première partie est le foyer local. La ville tourne en mode expérimental explicite et les services institutionnels demeurent dans leurs profils de référence. Les raccords foyer-ville, foyer-services et horaire-annuel restent ouverts. La distribution repose sur l’arbre source complet. Une wheel autonome et les performances urbaines sur un horizon plus long gardent leur propre recette.

**Jouabilité humaine évaluée** : aucun participant. La recette Chromium a vérifié l’interface, l’action, l’avis et la reprise. D3, R2 et les campagnes générales restent hors de ce périmètre.
