# P04 v2 — note de dépôt (delta, non remplacement de la passe 1)

Le rapport exact original de 49 047 octets est préservé localement sous analysis_pass1.md (SHA-256 274411bd342c632522c170233896892fd66cbb73a3bf50016239ecc6fef7e043). Le dossier local complet est remis directement à Quentin ; l'export exact n'est pas publié ici faute de pont fichier et d'accès DNS à api.notion.com. Ne pas confondre cette note avec le rapport original.

## Contrôles
G2/P04/G1R : 3632 routes, 234 mécanismes, 1363 occurrences de ports, 158 fiches protégées, 116 familles/693 schémas, zéro incompatibilité structurelle détectée. 2939 sans famille restent null. 27 décisions G1R KEEP. Les 25 UID cités dans le rapport existent. Corriger sans réécriture : p02:82ebeee0068e4859 est état canonique candidat et écriture proposée M10, p02:90ec362101dcb42f est vue. p02:e2ac73cc1a8e96a4, p02:46286c80ded5d04c et p02:40dea0adb9bb4887 sont vues, pas secondes autorités. D3 = portabilité, distinct de validation empirique.

## Expérimentation
Préenregistrement gelé (preregistration.json). Pilote v1 106/106 contrôles internes, mais null de fin d'intervalle invalide au regard du schéma G1R (blob 14deb4ff5b5648cd1b17f7ed370c05ba99f6c974). V2 : borne finie explicite exclusive, conservation de borne, rejet de null/expiration. 109/109 contrôles. Code et liste de contrôles relus. R0/R1 fixture seulement. 24 permutations passives sans changement de futur du prototype, préservation hazard/occurrence, sans migration RNG. DTMC rationnelle exacte à 1/5/20/100 pas pour loi de base, action ciblant A0 rompt lumpability ; R2 global OPEN. Pas de crash distribué ni moteur réel.

Initialisation réelle limitée : trois tableaux INSEE RP2023 POP T4, 18 fits. TV moyenne proxy source 0,065394, indépendant 0,029271, IPF 0,013004. IPF meilleur dans 6/6 transferts, pas universel ; source proxy non microdonnées. Sommes cellules Lyon3 +1 homme et Paris −1 femme par rapport aux totaux imprimés, signalées. Aucun arrondi corrigé en silence. Effet de 10% de la cellule femmes 80+ fictif ; aucune validation causale. Temps CPU de 14 cellules, pas d'agents ni de budget Nim. Schéma candidat testé 3/3.

## Statuts
P04-V2-D01/D02 : admission par classe d'intervention et rejet/réconciliation explicite des contraintes incompatibles. Pas de choix universel C8/C9, C6/C7, IPF. R2, D3, budgets, autorités d'instance, initialisation multi-attributs/spatiale, jouabilité humaine restent ouverts. Les archives brutes P04 et P04x ne sont pas disponibles ; ne pas prétendre avoir rejoué leur preuve historique.
