# P08 v2 — Contrat de persistance

Instructions 0.0.6. P08-V1-D01 et D02, G1R et G2 v2 sont conservés dans leur portée. Le présent profil de preuve utilise SQLite WAL avec synchronous FULL sur un hôte Linux. Le propriétaire du mécanisme reste responsable de l’admission, de l’autorité, des vérifications d’unités, des droits et des phases.

## Frontière d’écriture et de restauration

Une proposition lit un état immuable et versionné. Au commit, vérifier lectures, droits, propriétaires, dates et versions. Engager le fait, le changement d’état, les écritures à contrepartie, l’occurrence, les échéances et la notification pending dans la même transaction. Une occurrence identique retentée est idempotente. Une occurrence avec contenu différent ou une lecture périmée est refusée. La notification attend l’engagement. Un transfert d’autorité emporte les clés complètes, owner, epoch, versions, ancres, résidus et obligations. Les échéances, risques intégrés et bilans ne changent que par la loi déjà applicable.

Le profil compare trois modes de production dans la même enveloppe lisible. Snapshot complet à chaque commit, diff depuis deux états, et delta issu des écritures de frontière P05-J. Le delta métier ne remplace ni le contrat ni la preuve d’admission. Avant écriture, son application doit reconstruire l’état après valide, et la tête avant doit encore correspondre au préfixe courant. Un delta incomplet est refusé avec préfixe intact. Un producteur sans déclaration fiable conserve la stratégie snapshot ou diff. Le delta épouse les clés réellement écrites, y compris les ajouts ou retraits pending, les occurrences, le temps et les intervalles des transferts.

Le checkpoint lie état, tête causale et préfixe du livre d’entrées. La reprise vérifie empreintes, référence de checkpoint et suffixe ordonné. La compaction de référence remplace atomiquement les anciens checkpoints par un checkpoint courant et garde le journal causal. Elle peut tronquer le WAL de stockage. La taille physique libérée dépend des pages SQLite et du fichier. La compaction n’autorise aucune suppression de fait, témoignage, obligation ou tombstone. L’index de réception est dérivé. Le contenu, la date et l’audience après compaction sont confrontés à la lecture par balayage et à la projection d’acteur du moteur. Une corruption ou perte de préfixe empêche de certifier la reprise.

## Joueur et histoire

Les vues sont passives. Le cas d’enquête appelle réellement social.ask par l’adaptateur P07. Le livre enregistre l’observation historique citée et son acteur. Le monde conserve la question et ses échéances, puis la déclaration de l’autre agent et la réception sous droits propres. La source auteur inaccessible à l’acteur est refusée comme connaissance d’admission. Un mandat révoqué est refusé. L’inaction sert de bras apparié. Les identifiants locaux sont des identifiants de fixture. Les sources amont conservent leurs UID, ports et preuves.

L’enveloppe de session du banc est versionnée à côté de l’état du monde. Une autorité d’instance P07 et la sûreté d’un service externe de réception restent à établir. Pour la contention, conserver le témoin P07 où le gagnant d’une vacance change avec l’identité de commande. L’optimisation de stockage n’apporte aucune règle métier de priorité nouvelle.

## Domaine

Les arrêts SIGKILL sont des interruptions de processus sur le système de fichiers de l’hôte. La panne du système, la coupure électrique, le multifôte et les effets externes attendent des essais propres. D1, D2 et D3 gardent des portes distinctes. R0 conserve le profil gelé. R1 de P05-J et P04 garde sa projection exacte. R2 exige une preuve par classe d’intervention ou des observables conjoints et seuils préenregistrés. L’ancre omise P05-J et le contre-exemple interventionnel P04 restent des rejets.

## Vérification complémentaire du 19 décembre

Les deux soumissions concurrentes consomment une même version du stock. Sur chaque essai local, une réservation devient durable et son unique échéance est conservée. Le concurrent devenu périmé est refusé. Le résultat d’un retry par le gagnant est idempotent et la réception est filtrée par date. L’oracle métier P05‑J, exercé sur les deux ordres du lot, refuse l’optimum non unique et donne le même gagnant avec la priorité explicite de la fixture. La sérialisation des écrivains ne qualifie pas cette règle d’arbitrage. [Témoin de concurrence](evidence/raw/contention.json)

Le rejeu indépendant de l’enquête P07 vérifie une pièce connue depuis 48 heures simulées, l’émission et la réception différenciées, l’interruption avec question pendante et l’identité de l’état repris. Le raccord de session/mandat est borné au harnais. Les parents froids distants, l’archivage segmenté et les branches d’enquête restent ouverts. [Enquête rejouée](evidence/parent_replay/p07_inquiry.json)
