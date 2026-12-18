# P03-R — réconciliation v1

G1R applique E1–E12, Q1–Q15 et le socle du 15 décembre; chaque P01-A01…A20 ratifie seulement le principe nécessaire, avec résidu A. D01/D02 KEEP. 5 nouvelles décisions P03R bornées (référence temporelle, RNG, pluralité des ordonnanceurs, couplage et reprise). Aucun nouveau modèle empirique ni code de moteur remplacé.

## Comparaison

Voir evidence_crosswalk.csv: 15 lignes de correspondance et référence des 73 exécutions v2. P03 v2: circuit minute synthétique, 73 résultats sans erreur, hybride identique 9/9, lots retardent marque; b2.2 besoins historiques, raw RNG blocks et interface fixture; b2.3 couplage, solveurs et spéculation locale; b2.4 audit temporel et noyaux. Les charges, hypothèses, bibliothèques et unités divergent: pas de classement CPU inter-études. L'original b1 brut absent, P04 original non réexécuté. Une publication n'est pas une validation du monde.

## G2/P04

{"items":3632,"protected":158,"mechs":234,"M40":40,"other":194,"P04_exact_routes":234,"checked_port_occurrences":1363,"b_profiles_open":194,"adapter_targets":37,"adapter_inputs":175,"overlay_rows":335}. Résultat structurel: PASS_STRUCTURAL_ONLY. Le rapprochement utilise UID et source_id exacts, pas noms. Les 40 M possèdent la matrice v2 et profils b2.2; les 194 autres restent candidats de spécialisation, sans héritage automatique de ports. Les routes de P04 restent sous leur protocole source, et les ports déclarés correspondent aux UID G2 dans le périmètre contrôlé. Pas d'autorité d'instance inventée. L'overlay b2.4 n'enlève aucune arête; 335 lignes conservées; 377 projections qualifiées DAG ne prouvent pas absence de cycles physiques. 37 cibles et 175 entrées d'adaptation restent ouvertes. P04: KEEP routage, ADAPTER si format/phase/RNG change, RETEST ciblés, R2 OPEN. P05: lois de sortie, échantillonnage, unité, autorité; P08: mesure native, checkpoint et concurrence. P06/P07: conséquences datées et mandat; P09–P11: intégration, contre-expertise et compilation versionnée.

## G1R et choix techniques

La contrainte stricte de deux nouveaux facteurs pour tout événement est incompatible avec une échéance déjà engagée; l'arité minimale effective est déclarée par famille, cas monofactoriel justifié, alias jamais double facteur. Autorité logique unique par clé, droits de proposition multiples. Les faits engagés ne changent pas en lisant une vue; la prise ludique peut déclencher une action active déclarée. Temps canonique de référence int64 µs depuis origine, profil distinct du solveur. Encodage strict et référence SHA256 séparés des anciens vecteurs. D3 ouverte, seuils R2 non inventés. Le registre de décisions porte les conditions de révision et preuves. Les choix restants ne nécessitent pas tous un arbitrage humain: ils sont routés aux chantiers adéquats.

## Limites

P03-R structure et contrats seulement, fixtures de frontière séparées. Pas de nouvelle comparaison générale, pas de réentraînement, pas de sélection finale, pas d'écrasement de main. Le dépôt de preuves se réfère aux commits immuables parents; les archives locales non intégralement transférées sont signalées.
