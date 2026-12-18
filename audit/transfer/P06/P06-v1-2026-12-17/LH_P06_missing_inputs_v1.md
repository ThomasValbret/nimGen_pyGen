# P06 — Manques et limites de la préparation v1

Date de reprise : 18 décembre 2026 ; identifiant de destination conservé : P06-v1-2026-12-17.

## État de remise
PREPARED (transfert documentaire par le connecteur GitHub, vérification des identités Git) / INPUTS_UNVERIFIED (ouverture effective en Recherche non encore attestée). READY_FOR_RESEARCH interdit avant cette ouverture. Aucun résultat métier P06.

## Lacunes circonscrites
- **Orchestrateur natif** : le shell a effectivement échoué sur `git ls-remote --heads` (code 128, Could not resolve host: github.com). Les commandes lh.py discover, plan, prepare, verify-inputs n'ont donc pas été exécutées dans leur environnement Git authentifié. La préparation est effectuée à la place par copie exacte de blobs du dépôt privé, inventaire et relecture d'arbre ; la compatibilité structurelle du jeu plat est préparée mais ne constitue pas un reçu d'exécution de lh.py.
- **Empreintes** : 1339 fichiers sources de transfert comparés par OID Git et taille ; 922 ont un SHA-256 disponible avec provenance producteur (certaines valeurs héritées, non recalculées). Les 417 autres ont l'identité Git vérifiée mais pas de SHA-256 indépendant calculé ici. Les 52 annexes plates ont toutes une empreinte SHA-256 et une identité Git ; ne pas présenter toutes ces empreintes comme des recalculs locaux. Échantillon de 4 annexes critiques recalculé et concordant.
- **P04/P04x** : les archives historiques présentes ont été contrôlées (CRC et identité Git), et les textes déjà extraits dans la remise P05-I v2 sont repris. Les originaux et récupérations textuels des derniers commits sont également copiés. Aucun ZIP supplémentaire X01–X15 à demander : cette archive annoncée n'a jamais existé selon la clarification du programme. R2/D3 et qualifications scientifiques restent celles des producteurs.
- **P05-A** : les deux fichiers XZ manquants ont été restaurés avec comparaison à leurs OID Git historiques ; les résultats et le registre de reçus sont présents. Les fragments binaires ne sont pas transmis.
- **P05-E** : livraison récupérée au commit ef2068da… ; archive locale contrôlée, SHA-256 conforme à celui du mandat. L'original de transport est exclu des fichiers joints ; les textes extraits sont transférés.
- **P05-F/G/H/I/J** : versions actuelles repérées et copiées. Les reçus des producteurs restent autoritaires sur leurs limites. P05-J a un handoff P06 non exécuté dans P05-J ; ses 1 443 lignes de ports ouverts et 175 entrées d'adaptateur ouvertes ne deviennent pas des fonctions calibrées. Les variantes F et I ne sont pas fusionnées automatiquement. Consulter les décisions et domaines de validité par lot. Les sous-périmètres dépendant d'un port ouvert restent conditionnels.
- **P05-B/C/D** : seulement les registres et interfaces nécessaires ou référencés par P05-J ; aucune reprise exhaustive de ces lots. Les lots non requis ne sont pas un blocage global.
- **Transport** : archives ZIP et XZ, bundles Git, morceaux de transport et formats binaires non lisibles directement exclus du paquet ; inventaire des exclusions fourni. La partie d'un corpus qui n'est disponible que sous forme de binaire n'est pas réputée ouverte. Les preuves textuelles, modèles et scripts disponibles restent dans sources/. Les trois fragments base64 de transport G2 ne sont pas annexés ; les registres G2 demandés et les sources textuelles récupérées sont présents. Les logs stderr vides exclus n'affectent pas le corpus.
- **Ouverture native** : l'agent de recherche doit réellement ouvrir les pièces critiques, déclarer tout échec, et produire l'attestation exacte de session selon verify-inputs --opened. Ne pas préremplir ce reçu. Les anciennes annexes Markdown peuvent dépasser 2 Mo (4,5 Mo max) ; elles sont conservées exactement, sans prétendre les avoir importées dans la Recherche. Le registre P05-J de 2,94 Mo est transmis en TXT lisible, identique au JSONL original.

## Sources de contrôle
- [Inventaire sources et empreintes](source_inventory_verified_hashes.json)
- [Reçu documentaire MCP](LH_P06_preparation_receipt_v1.json)
- [Index des téléchargements](LH_P06_download_index_v1.md)
