# P08 v2 — Décisions et qualification

Instructions 0.0.6. Domaine scientifique PARTIAL. KEEP des décisions P08-V1-D01 et D02, des contrats G1R et de G2 v2. Les preuves P04/P04x, P05-J, P06 et P07 gardent leur portée et leurs SHA. Aucun nouveau choix de simulateur distribué, de format d’échange global ou de loi de monde n’est nécessaire à la livraison.

## P08-V2-D01 — Admission d’un producteur de deltas de frontière

D / LOGICAL_DELEGATION, uniquement dans le profil testé sur les quatre circuits de référence P05-J. Un producteur qui dispose des écritures effectives du commit peut fournir ses opérations au même stockage si elles reconstruisent exactement l’état après et si la tête concurrente reste l’état avant. Le refus d’une mutation, d’un état périmé, d’une ancre omise ou d’une autre identité sous une occurrence acquise reste obligatoire. La validation concerne le domaine du contrat et inclut les écritures des transferts et des obligations. Elle est démontrée par les reprises, coupures et comparaisons de stratégies du dossier. Les producteurs dont les écritures ne sont pas déclarées restent sur snapshot ou diff. Ce résultat autorise le candidat dans ce périmètre, sans choix définitif de backend ni garantie de gain universel.

Pour la simulation, la correction garde les obligations, les chronologies et les versions. Pour le jeu, une action engagée et ses conséquences demeurent accessibles sous les mêmes droits après reprise. Une divergence d’état, de préfixe ou d’accès dans une charge appariée réfute la qualification de la variante.

## Constats et recommandations

- Sur le banc P05-J, la production du delta à partir des écritures de frontière réduit nettement le temps de préparation face à un diff de l’état complet. La validation, le coût de sérialisation et l’écriture restent visibles dans les mesures de bout en bout. Le diff plus fin peut produire un journal plus petit. Les snapshots complets restent un oracle pertinent et leur reprise exerce un suffixe nul.
- L’index rend les requêtes à audience sélective moins coûteuses dans les charges exercées. La compaction préserve l’histoire et les audiences. Les octets alloués après compaction dépendent des pages SQLite gardées.
- La vraie question P07 cite une réception ancienne, et le checkpoint retient la question en transit. La provenance créateur, émission et réception reste distincte. Le cas refuse une référence hors audience et une délégation révoquée. La garde réserve le coût relatif au bras au même tick. La vacance concurrente de P07 reste un contre-exemple D2, sans réduction par un tri ajouté.
- Le checkpoint conjoint transport–fonds P06 v2 conserve propriétaires, epochs, voyage et règlement. Les marges de compétence et de mandat restent identiques dans les deux profils du contre-exemple, avec un résultat d’admission différent. Cet essai garde P06-D06 dans son périmètre et maintient R2 ouvert.
- La trajectoire hybride P03 à deux sujets a été exécutée à 100 et 200 ans. Les résultats préservent les contreparties du circuit. Les débits mesurés sont des débits de charge restreinte.
- Les variantes Nim et Python concordent sur le paquet de frontière, et les témoins numériques P05-J sont rejoués nativement avec GCC en debug et release. Les mensurations de ce noyau ne qualifient pas un port du monde complet.
- A. Portage de l’ensemble du runtime, Clang et ARM et autres OS, distributions RNG et D3 général, multifôte, panne OS ou électrique, restauration froide, budgets humains, liaisons et autorités de production, horizon six couches et R2 par classe d’intervention.

## Complément de vérification du 19 décembre

KEEP des décisions précédentes dans leurs domaines. Les deux producteurs de deltas donnent le même état, la même vue et le même suffixe de reprise dans 96 paires. Le delta de frontière réduit le coût de préparation et le CPU total dans la charge mesurée. Son payload et son allocation peuvent être supérieurs au diff. Les deux variantes restent candidates. [Mesures](benchmark_P08.csv) · [Rapports et dispersion](evidence/raw/paired_inference.json)

Le témoin P05‑J confirme qu’une occurrence de réservation et son obligation survivent à la course locale et que le gagnant du stockage peut changer avec l’ordre des écrivains. Le résolveur de fixture à priorité déclarée donne le même résultat sous les deux permutations. La certification D2 générale reste ouverte avec le témoin distinct de la vacance P07. [Concurrence](evidence/raw/contention.json) · [Vacance P07](evidence/parent_replay/p07_counterexample.json)

Nim 2.2.6 passe huit builds Linux x86‑64, GCC 14.2 et Clang 19.1.7 en debug et release, sur le patch métier avec projection autorisée et le circuit entier P05‑J. Les mots bruts, codecs et distributions gardent les qualifications de leurs bancs propres. D3 général reste ouvert. [Matrice native](evidence/raw/native_runs.json)
