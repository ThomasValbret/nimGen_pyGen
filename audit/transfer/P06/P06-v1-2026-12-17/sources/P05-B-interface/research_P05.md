# P05-B v1 — Actualisation monétaire hors simulation

Le dossier [P05-B v1 au commit dce7aadc](https://github.com/ThomasValbret/nimGen_pyGen/tree/dce7aadc10dc89043c592c9ca29936463a0a53eb/audit/P05/P05-B/v1) porte le périmètre, le registre des fonctions, les décisions, 26 ajustements synthétiques et leurs traces. Ce complément étudie un observable associé à `individu.actualisation_percue[delai,beneficiaire]`, UID `p02:ecd2f825472c48ee`. Il estime la probabilité expérimentale de déclarer préférer 20 GBP plus tard à une somme moindre immédiatement, dans le bras contrôle monétaire. Le délai proposé est mesuré en jours. La valorisation subjective latente, l'effet du bénéficiaire et le transfert hors protocole restent ouverts.

## Données et ajustement

Les auteurs rendent publics leurs essais de choix adaptatifs. L'étude publiée et le projet OSF indiquent leur provenance. Le dépôt Git public connecté à OSF fournit le snapshot épinglé, le schéma des essais et le code qui interprète la réponse 1 comme la sélection de B. Seuls les choix monétaires en condition contrôle entrent dans le fit. Les comparaisons entre conditions de jeûne et de contrôle et les récompenses non monétaires sont hors de cette analyse. Les archives privées de Lost Humanity restent sur le dépôt GitHub privé. [Article de Skrynka et Vincent](https://doi.org/10.3758/s13423-019-01655-0) · [Dépôt public des auteurs](https://osf.io/a37wy/) · [Données Git épinglées](https://github.com/drbenvincent/skrynka-vincent/tree/b20c581febce5631b6d67edc4caa99c5a5442e83/data/discounting) · [Empreintes et droits](data/source.json)

Le contrôle d'intégrité a arrêté le premier run avant l'optimisation. Deux fichiers de session avaient des octets identiques sous deux identifiants de fichier. La préinscription amendée exclut les deux sessions, soit 72 lignes. Le solde est de 48 sujets et 1 728 choix, répartis en 28 sujets pour l'ajustement, 10 pour la validation et 10 pour le test, soit 1 008, 360 et 360 essais respectivement. Chaque sujet reste dans une seule partition et porte un poids égal dans le score. Les fichiers sources sont référencés par leurs empreintes. Les sorties publiées contiennent des résultats agrégés et des prédictions de fixture. [Préinscription](recipes/preregistration.json) · [Arrêt du premier run](logs/initial_data_guard_failure.txt)

Trois familles composent des bases exponentielles, hyperboliques ou hyperboloïdes à demi-vies fixées avec une fonction de choix logistique. Chaque famille utilise trois régularisations strictement positives. La perte de Brier pondérée est minimisée sur le simplexe des coefficients, sortie par sortie, les autres relations restant gelées. Une référence prédit la fréquence moyenne observée à l'entraînement. La validation sélectionne la régularisation dans chaque famille puis le meilleur candidat. Le test réservé est consulté après cette sélection. [Méthode 35h §12.14 et §15.3](https://app.notion.com/p/43570f92670b81b89a2cc27ec2afc020) · [Script](scripts/discount_validation.py)

| Famille | Brier validation | Brier test | Log-loss test |
|---|---:|---:|---:|
| Probabilité constante, sélectionnée en validation | 0,22975 | 0,23827 | 0,66950 |
| Exponentielle | 0,25424 | 0,23495 | 0,66069 |
| Hyperbolique | 0,25300 | 0,23430 | 0,65812 |
| Hyperboloïde | 0,25471 | 0,23257 | 0,65214 |

L'hyperboloïde obtient le Brier le plus faible sur le test. La différence appariée de Brier entre la référence et l'hyperboloïde vaut +0,00570, avec un intervalle bootstrap par sujet de [−0,03941 à +0,03735]. Les trois intervalles incluent zéro. La sélection faite en validation est conservée et l'arbitrage P05B-A01 reste ouvert. L'effectif réservé et l'échantillonnage adaptatif limitent la portée à la prédiction sur ce protocole. Les trois familles ne représentent qu'un sous-ensemble des formes, avec un lien de choix commun et des bases finies. L'ajustement mélange des réponses de sujets et ne sépare pas taux individuel latent, échelle d'utilité et bruit de choix. [Résultats et neuf ajustements](results/fit_results.json) · [Observations agrégées par délai](results/test_by_delay.csv)

## Qualification

- **Intégrité.** L'export joint de 39 185 octets correspond aux deux formes conservées dans v1. Le manifeste v1 passe 96/96 vérifications. Le complément antérieur et son reçu passent une relecture distante indépendante. L'original et le ZIP P05-B sont référencés au commit de livraison complet.
- **Synthétique.** La campagne v1 reste KEEP (548 contrôles, puis 21 témoins complémentaires). Les 21 tests complémentaires ont été rejoués avec reçu identique. Pour le complément empirique, trois grilles de 133 prédictions vérifient les domaines, la monotonie et la normalisation. Le garde d'exécution de la fixture reste séparé.
- **Empirique.** Neuf ajustements ont réellement été exécutés sur un seul observable issu d'essais humains. Les trois fichiers de sortie ont été reproduits octet pour octet dans le même environnement. La validation se limite à des sujets réservés de cette étude.
- **Causal.** Les tests de monotonie et d'autorité portent sur la fixture. La comparaison de modèles n'isole aucun effet causal humain.
- **Jouabilité.** Les paramètres exportés servent à la reproduction de l'ajustement. L'intégration et l'incidence sur les décisions d'un joueur restent à vérifier, de même que les bindings G1R et R2/D3.

La porte P05-B reste **PARTIAL**. Les décisions mûres et les UID G2 sont KEEP. Les coefficients empiriques décrivent cette expérience et les coefficients historiques décrivent leurs fixtures. L'actualisation canonique du jeu reste ouverte.
