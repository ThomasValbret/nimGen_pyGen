# Orchestrateur Lost Humanity

Depuis `audit/orchestrator` sur la branche dédiée, utiliser Python 3.11+ et Git HTTPS avec les droits du dépôt. Le catalogue et le programme voisins restent ceux de 5da4f35. Aucune CI, recherche native, fusion ni transition de passe automatique. Toutes les destinations de travail doivent être neuves, hors livraisons. Ne pas fournir de secret dans les arguments, recettes, sources ou journaux.

## Révision de contrôle

La branche `audit/lh-orchestrateur-v2-controle` prolonge ba70ba3. Les preuves de cette installation figurent dans `controle/`. Le dossier `smoke/` et le premier reçu restent historiques. Depuis un clone neuf avec le PATH indiqué ci-dessous, lancer `./recheck.sh` pour comparer la restauration, les verrous, le transfert et le plan aux résultats déposés. Utiliser ensuite `python -B lh.py verify-publication ../orchestrator-receipts/controle/publication_receipt.json` pour relire le commit de livraison sur GitHub.

P05-B v1 au commit 6bb99dd complète le catalogue en mémoire. Le plan propose une seule récupération conditionnelle. `discover` compare le diff à G2 et les reçus. `recover` récupère aussi les cinq documents publiés dans B. Le champ INDEX_ONLY exclut explicitement les cinq originaux dont seules les empreintes sont connues. Consulter `controle/heads.json` pour ces empreintes. L'ancien rapport sans titre v2 ne doit pas être renommé par déduction. Une source locale doit avoir un identifiant distinct des clés Git du catalogue.

## Installation et contrôles

La CLI utilise la bibliothèque standard. Pour disposer aussi des dépendances Python de worldfit et de Nim sur Linux x86_64 avec GCC, curl, xz et venv, exécuter `./install.sh /workspace/scratch/lh-runtime` dans une nouvelle instance puis appliquer la ligne PATH affichée. Les versions et l'empreinte Nim figurent dans dependencies.lock. L'installation est locale à la machine.

```sh
python -B -m unittest -v
python -B lh.py discover
python -B lh.py plan
python -B lh.py recover /workspace/scratch/reprise01
python -B lh.py prepare example.json /workspace/scratch/technical02
python -B lh.py verify-inputs /workspace/scratch/technical02
```

Utiliser un autre identifiant si le répertoire existe. Les tests emploient des dépôts temporaires avec l'identité Git configurée et ignorent le test Nim si absent. Le dernier exemple reproduit uniquement le contrôle documentaire de controle/prepare.json avec le même nom de dossier.

**Avant toute passe**, comparer les branches distantes avec `discover`. Les sources répertoriées sont téléchargées si nécessaire, les chemins et reçus inventoriés. Examiner les nouvelles têtes signalées, leur diff, les preuves et la provenance avant de modifier les épingles. Une branche inconnue ne remplace jamais une entrée d'elle-même. P04 v2 a déjà été examiné et surchargé dans core.pin. `recover` restaure P05-A via le script XZ historique et rejoue uniquement son vérificateur de manifeste. Il contrôle aussi le dossier local restauré de P04 v2. Les preuves restent dans le répertoire indiqué.

`plan [LOT]` lit le catalogue et les corrections vérifiées hors ligne. KEEP et pending ne produisent aucune intervention. Après vérification des conversations et travaux en cours, préciser si nécessaire `plan P05-B --route pending`, ou choisir keep, recover, report, internal, packet, research ou sync. Les prérequis restent conditionnels au périmètre. Vérifier les mandats complémentaires privés en dehors de Git avant toute passe concernée.

## Transfert et rapport

Adapter example.json aux pièces autorisées du lot. Les chemins Git sont relatifs à la source du catalogue. Pour un fichier local ou un membre précis d'une archive historique, utiliser par exemple

```json
{"source":"conversation P04x","file":"/chemin/original.zip","sha256":"empreinte vérifiée de l’archive","producer":"P04x","path":"dossier/rapport.md"}
```

Le contrôle local porte sur l'empreinte externe et le CRC du membre sélectionné. Confronter les manifestes internes spécifiques avant de qualifier les autres membres. L'original reste intact. Le Markdown inclut la carte des sources, le socle, les portes, la section du chantier et l'index. Compléter les limites dans missing et joindre les mandats externes utiles. Le champ limit règle la taille des parties en octets, par défaut 2 000 000. Les JSONL et données fractionnées sont fournis en texte UTF-8 concaténable sans perte. Les métadonnées JSON restent entières.

La vérification locale laisse INPUTS_UNVERIFIED. Après ouverture individuelle réelle, fournir à `verify-inputs DOSSIER --opened reçu.json` une attestation externe avec session, manifest_sha256 et opened, objet associant chaque attachment_name à son SHA-256. READY_FOR_RESEARCH dépend de cette déclaration, sans contrôle distant de la session.

`python -B lh.py import-report export.md origine.json DOSSIER` attend le titre v2 en première ligne utile et une provenance telle que

```json
{"job":"P05-A","version":"v1","producer":"Recherche approfondie","source":"identifiant vérifiable de session"}
```

Ajouter subject et sha256 si connus. Le nom de téléchargement natif reste libre. Le titre exact du README v2 détermine le nom canonique. Le reçu import.json et les deux copies exactes restent dans LOT/vN. Un doublon identique est idempotent. Sur ambiguïté ou conflit, vérifier la provenance et utiliser un autre dossier de run pour un original distinct. Les anciens rapports sans titre v2 restent à leur chemin Git immuable.

## Exécuter uniquement sur autorisation explicite

Pour une commande existante et relue, préparer hors du dossier de preuves une recette JSON de cette forme, avec des SHA complets et des chemins existants.

```json
{"job":"P05-A","commit":"SHA du script","directory":"dossier du code","script":"test.py","args":["../inputs/base"],"timeout":60,"inputs":{"base":{"commit":"SHA des données","directory":"dossier des données"}}}
```

`python -B lh.py run recette.json SHA256_APPROUVÉ DOSSIER` compare le SHA-256 des octets de la recette à celui approuvé. Le champ inputs est facultatif. Un répertoire d'entrée vide désigne la racine du commit. Le programme Python ou Nim tourne dans work avec arguments littéraux et délai maximal de 3600 secondes. Revoir aussi les dépendances et droits des scripts, car le processus utilise les droits locaux et ne constitue pas un bac à sable. Le verrou décrit l'état initial. Consulter run.log, gate_receipt.json et les sorties finales même en cas d'échec. Le succès du processus ne certifie aucune conclusion scientifique.

## Publier les preuves

Pour des preuves déjà collectées hors run, `handoff DOSSIER LOT STATUT` crée la note, le relais et le manifeste. `seal DOSSIER LOT` crée seulement le manifeste si la note et le relais sont déjà écrits. Un transfert prepare a son propre manifeste.

```sh
python -B lh.py review DOSSIER
python -B lh.py publish DOSSIER audit/lh-run-ID EMPREINTE_APPROUVÉE reçu.json
python -B lh.py verify-publication reçu.json
```

Examiner contenu, droits et empreinte de review avant publication, y compris les éventuels fichiers de compilation. Seule une nouvelle branche audit/lh-run-ID est admise, créée depuis le bootstrap avec une condition Git de non-existence. Le chemin est audit/evidence/lh-run-ID ou audit/transfer/LOT/ID_DU_DOSSIER. Le reçu extérieur au paquet désigne le commit relu dans une copie indépendante. Conserver ce reçu avec les preuves. Les droits et limites de taille GitHub s'appliquent. Aucun envoi Notion automatique.
