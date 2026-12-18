# Persistance d’un monde Lost Humanity — P08 v1

Version des instructions 0.0.6. Contrat compatible avec les décisions G1R dans leur portée. Le harnais SQLite est un profil technique mono-hôte. Les types et identités du harnais restent internes à ses bancs.

## Engagement

La proposition lit un état versionné. Le résolveur vérifie les versions, l’autorité, les droits, la phase, les dates, les unités et les bilans selon le contrat du mécanisme. L’écriture durable réunit fait engagé, paquet d’état ou delta, occurrence, échéances et file de notifications. Un refus ne consomme ni état, ni aléa, ni échéance. Toute tentative d’une occurrence déjà engagée avec le même contenu est idempotente. Une occurrence recyclée pour un autre contenu est une erreur. La notification attend le commit.

L’autorité couvre une clé et une période. Le transfert doit emporter atomiquement toutes les clés requises, leurs versions, ancres, résidus et obligations. Une échéance conserve son identité, sa date, son statut et ses parents. Un risque intégré conserve seuil, consommation, résidu, âge actif et adresse. Une correction après engagement est un nouveau fait daté ou une branche explicite. Le monde relu garde l’ancien fait.

## Enveloppe et reprise

Le manifeste fixe la filiation, le code, les lois, les paramètres, données et entrées, les politiques et révisions des mécanismes, le calendrier, le temps physique, le micro-pas, les phases, les profils numériques, RNG et distributions, ainsi que l’encodage et le stockage. Le profil de référence G1R emploie les entiers d’échange prescrits. Les horloges, codecs et RNG historiques gardent leurs versions et leurs vecteurs.

Le checkpoint lie état canonique, instant, identité du monde et préfixe du livre d’entrées et des faits engagés. Un événement pending conserve son identité, sa version, sa date et son propriétaire. Les états ou index réductibles peuvent être reconstruits à politique et manifeste identiques. Le store expérimental enveloppe les états historiques dans un JSON technique borné. Les octets historiques BASE et les codecs G1R sont des profils séparés. Le banc P05-J conserve les flottants finis de son profil d’exercice. Ceci ne tranche aucune norme de format de production.

La reprise vérifie l’empreinte du checkpoint et son lien au journal, puis rejoue le suffixe durable dans l’ordre logique. Le journal complet reste vérifiable séparément. La corruption détectée met en échec l’ouverture ou l’audit correspondant. La publication d’une nouvelle génération de checkpoint conserve la référence de la précédente jusqu’au commit. Le harnais compacte les anciens checkpoints et le WAL, tout en gardant les faits et les deltas. Une politique de découpe ou suppression d’archive exige une preuve propre de conservation des références et de rappel froid.

## Histoire et accès

Un fait d’auteur, une observation, sa réception et une croyance ont des portées distinctes. Avant réception, une lecture d’acteur ne livre pas le contenu. Une copie de même provenance ne compte pas comme un second témoignage. La vue exposée consomme un snapshot versionné. Un acte d’enquête avec droit, capacité et coût appartient à la causalité du monde. Une simple lecture ne change ni l’état ni le calendrier, les tirages, la résolution ou les futures possibilités d’action.

L’index relationnel testé associe une audience de fixture et une date de réception à un fait. Le point d’accès décide quels champs projeter. Les mandats et audiences de production restent gouvernés par leurs mécanismes. Le récepteur de test est stocké dans SQLite. Le retry après un arrêt brutal entre réception simulée et ACK prouve la déduplication locale. Une garantie avec un service externe exige un contrat de récepteur et un essai séparés.

## Concurrence et limites

Dans le harnais, une transaction SQLite WAL avec synchronous FULL sérialise les écritures. L’empreinte avant écriture est comparée à la tête courante sous verrou. Deux invocations du même engagement convergent par idempotence. Une proposition concurrente issue d’une lecture obsolète est refusée. Le choix de priorité métier demeure dans le résolveur d’instance. Les preuves crash portent sur SIGKILL d’un processus, en conditions d’I/O de cet hôte. Une panne système, une coupure d’alimentation, une panne d’un autre hôte, un disque réseau et un backend distribué demandent des essais dédiés.

Pour distribuer, établir dans chaque domaine une fenêtre sûre de messages et délais. Toute spéculation reste en deçà de l’engagement durable et visible. Une vraie frontière physique couplée garde sa validation conjointe, le transfert partagé en unités déclarées et sa règle de sélection contrôlée. D1, D2 et D3 restent suivis séparément de R0, R1 et R2. Les preuves de R1 héritées de P04/P05-J gardent leurs frontières de projection et classes d’interventions réelles.
