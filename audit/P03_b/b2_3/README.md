# P03-b2.3 — cycles, co-simulation et portabilité
Parent b2.2 cbf08505247c83d2c929e470ed91247a998d8d9d ; G2 94fd654febe73f0c54c094fbd17e37aec80f8662. Aucun résultat P03 initial/P04–P11 utilisé.
## Rejeu
Depuis racine : 
```sh
node audit/P03_b/b2_3/scc_audit.mjs audit/P02/v2 > scc_replay.json
node audit/P03_b/b2_3/solver_coupling.mjs > solver_replay.json
node audit/P03_b/b2_3/guard_probe.mjs > guard_replay.json
node audit/P03_b/b2_3/cosim_iterative.mjs > cosim_replay.json
python -B audit/P03_b/b2_3/verify_nim.py
```
Le dernier nécessite Nim, GCC et Clang. Compilation Nim non vérifiée. Workflow spécifique à la branche, permissions lecture, a échoué sans logs; voir nim_ci_receipt.json.
## Résultats
- G2 : 3632 nœuds, 12587 arêtes. Graphe des 377 projections explicites acyclique; 439 lignes après ajout des compilées non résolues hors conflits temporels aussi acyclique; graphe union 712 reproduit 4 SCC (2,3,4,26) et 32 auto-boucles. 209 couples compilés/prior, 62 compilés sans qualification explicite : file R/A de 271 lignes. Ne pas supprimer ni retarder automatiquement les arêtes. Les SCC documentaires ne prouvent pas de boucle algébrique.
- C01 : sept systèmes linéaires, solution exacte rationnelle, 42 essais itératifs; convergence variable selon méthode, singularité compatible à résidu nul non unique; M39 simplifié pressions 6/2 et flux 4/4/4, rupture -> 10/0. C02 Newton deux racines ou aucune; pas de choix arbitraire.
- C03 : co-sim 2 réservoirs, même loi; intégrations indépendantes dérivent jusqu'à 11.397% au pas .5h, flux partagé conserve en binary64 sur fixture; seuil temporel distinct. C07 véritable itération sur transfert partagé, 8 configurations; localisation à 3.75min donne erreur 1.393s; 4h diverge et est refusé, pas de mutation.
- C04/C06 : 20 permutations x 200 événements, trace identique à oracle conservateur; 8994–10741 réexécutions. C04 témoin de refus tardif était seulement booléen; C06 l'a remplacé par appel réel, refus tardif/doublon/incomplet sans mutation. Mono-hôte lot scellé, pas Time Warp distribué. C05 propose/refuse sur garde de rang, résidu, convergence, domaine, version. Métadonnées de solveur synthétiques, pas preuve de production.
- 15+11+5 contrôles conformes, soit 31 assertions sur C01–C07 (C04 tardif faible remplacé par C06, donc ne pas additionner comme preuves indépendantes). Mesures d'itérations/erreurs, pas de CPU/RSS nouvelle.
- Archive b2.2 rejouée : 12/12 fichiers manifestés SHA256 et 2 dépendances historiques hors manifeste vérifiées blobs Git. Reçus besoins et RNG entièrement identiques.
- Nim : port candidat et runner fournis, local bloqué DNS/absence compilateur, CI failure sans détail. D3 ouverte, preuve brute Python/C précédente conservée.
- Interfaces : coupling_solver_contract.json étend les six b2.1 sans les remplacer. R/A, aucun D. Seuils numériques des fixtures uniquement. Pas de qualification des lois réelles, R2 ou monde complet.
## Sources externes vérifiées
FMI 3.0.2 https://fmi-standard.org/docs/3.0.2/ §4.1.3, §4.2.1 : retour anticipé et reprise de pas via état mémorisé; standard ne sélectionne pas le solveur/coordinateur. Sadjina et al. https://arxiv.org/abs/1602.06434 : résidus d'énergie aux interfaces pour analyse d'erreur; notre fixture porte sur masse, pas une implémentation ECCO. Aucun choix de standard ratifié.
