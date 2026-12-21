# EXP-08 — Portabilité du rejeu F/H

La base `56495500d10a96e55eb1a3aec86676d25e330a04` descend des reçus publiés d’ENGINE-00 et d’ENGINE-01. ENGINE-02 fournit le circuit propriétaire Python et le journal P08. Le paquet historique EXP-08 avait fixé les critères d’admission et constaté zéro exécution. Le delta présent exerce le raccord entre le nouveau journal ENGINE-02 et le programme Nim de reprise P08, compilé depuis son blob publié. Le [contrat](contracts.json) et le [reçu](acceptance_receipt.json) fixent la portée des deux profils.

## Circuit et observations exercés

La racine du banc reprend les autorités D, E, F, G et H de la fixture ENGINE-01 et la forme de la liaison fret ENGINE-02. Le concours P08/P05-J oppose `order-b` et `order-c` pour une unité de `food`, prix 3 X. Le résolveur P05-J, hors mutation, sélectionne `order-b` selon la priorité déclarée. L’absence de priorité conserve l’égalité et l’oracle refuse l’engagement. Seul l’ordre retenu est soumis au commandement unitaire ENGINE-02. Le mandat de dispatch borne cet ordre, avec G/F/H et leurs lectures versionnées. Aucune règle d’instance de production n’est déduite de ce montage.

La fermeture de `bc` au tick 3 laisse le lot en transit à la coupure, au quatrième engagement. La date minimale après conversion dans l’horloge du banc est 4 µs. L’avance au tick 4 ne produit aucune arrivée. Le règlement devient admissible après le reçu `h5` au tick 5 et verse exactement 3 X pour une unité livrée. Rejouer le même règlement renvoie le reçu d’origine. Un autre payload sous cette occurrence est refusé. Python compare le chemin continu, le checkpoint P08 compacté puis rouvert avec l’ancre d’origine, et la permutation des propositions au résolveur. État, préfixe, suffixe, versions, quantités, têtes et projections coïncident à l’octet près dans le codec canonique P08. I1 lit le journal et l’état avec les ancrages d’origine. Les observations passives laissent la tête intacte.

Le binaire Nim P08 reçoit le snapshot initial, les deltas `set/del` et les faits portant l’audience. Il les applique et filtre les observations. Le harnais compare le préfixe au snapshot Python à la coupure. Un autre processus Nim applique le suffixe depuis le snapshot sorti par le premier. Les sorties continues et reprises coïncident sur l’état et les vues après décodage et réencodage canonique côté vérificateur. Les documents conservent les octets JSON émis par Nim, y compris leurs ordres de clés propres. Le lecteur `b` voit ses reçus aux instants autorisés et le lecteur `outside` a une vue vide. L’arrivée attendue en F/H et le filtre temporel des reçus sont observables ici. L’attente d’un message au port C exige encore sa propre émission et sa réception versionnée.

## Conditions d’admission D3 encore ouvertes

| Condition EXP-08 | Portée des résultats |
| --- | --- |
| Codec et journal | Le sous-ensemble JSON produit par le Store P08 est transféré. Python vérifie chaîne, états et ancre. Nim applique les deltas déjà calculés et refuse une suppression de racine. Il faut encore un codec natif d’admission et un journal issu de décisions et de commits natifs. |
| Conversions, distribution et tirages | Python exerce la conversion réduite H vers les ticks P03 et refuse un booléen et un dépassement int64. Nim préserve les valeurs du paquet. Le circuit déterministe n’a pas de distribution consommée. Il faut le même profil adressé et le même transformateur de distribution reliés à un mécanisme causal commun, avec les conversions exécutées dans les deux profils. |
| Échéance, contention et reprise | Le propriétaire Python exerce les gardes à l’effet et la reprise durable locale. Les paquets Nim portent leurs résultats et leur ordre causal. Il manque en Nim les règles déjà déclarées, exécutées depuis les commandes sémantiques avant l’engagement, et la validation d’un checkpoint contre son propre journal. |
| Vue et attente d’information | La projection respecte le lecteur et la date du fait journalisé. Pour le contraste d’admission il faut une instance C avec clés, mandats et audience, un état en transit et un effet refusé avant la réception. Le banc F/H ne déclare pas ce port. |
| Facteurs isolés | La permutation des propositions en Python est exercée seule. Il reste à comparer indépendamment le nombre de travailleurs, les noms de transport et une permutation des propositions dans le natif causal. |

Le test natif P08 est antérieur à ENGINE-02. Les témoins entiers P05-J en Nim constituent un autre périmètre de preuve. La vacance P07 reste un refus en l’absence de politique d’instance, selon G4-D04. Les profils et vecteurs historiques gardent leurs propres domaines de preuve. D3 intégré, R2, la calibration empirique, la jouabilité humaine et le déploiement restent ouverts.

## Reproduction

Utiliser un clone Git complet disposant des références historiques. Lancer depuis la racine. `EXP08_NIM` désigne le chemin absolu du compilateur Nim 2.2.6. La preuve a été produite sur Linux x86-64. La suite ordinaire sans `EXP08_NIM` exerce le bras Python et signale le test natif comme ignoré.

```sh
p=audit/implementation/portable_reference
g=audit/evidence/lh-run-P11-v1-2026-12-21
sha256sum -c "$p/manifest.sha256"
python -B "$p/verify_inputs.py" > inputs.check
cmp inputs.check "$p/evidence/inputs.json"
python -B "$g/scripts/verify_g5.py" --package "$g" > g5.check
cmp g5.check "$p/evidence/g5.json"
mkdir -p exp08-check
EXP08_EVIDENCE="$PWD/exp08-check" EXP08_NIM=/absolute/path/to/nim \
  python -B -m unittest discover -s tests -v
cmp exp08-check/python.json "$p/evidence/python.json"
```

Pour la comparaison Nim, les 19 exécutions enregistrent le SHA-256 du paquet, le statut et les deux flux bruts. Les 18 succès doivent être identiques. Pour le refus `root_deletion`, comparer le statut, l’absence de sortie standard, le digest d’entrée et le message d’erreur après remplacement du répertoire temporaire de `native.nim`. Le préfixe de ce chemin varie entre deux compilations. Les paquets se reconstruisent à partir de `python.json` et des préfixes natifs avec le harnais de test.
