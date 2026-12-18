# Composition civile P05-X et P05-H

La recette applique l’observateur de service P05-X au corridor orienté `a → b → c` de la trace synthétique P05-H. Elle lit la disponibilité et la durée de deux liens. La durée d’accès est exprimée en ticks de la fixture H. La capacité de service reste exprimée dans l’unité fictive P05-X par période. La projection traite ce seul sens de circulation sur un corridor sans alternative.

| Trace H | Tick observé | Capacité de service X | Distance statique X en ticks H | Temps restant de l’envoi H | Tick de livraison H |
| --- | ---: | ---: | ---: | ---: | ---: |
| Corridor ouvert | 2 | 5 | 3 | 1 | 3 |
| Corridor coupé | 1 | 5 | Inaccessible | 2 | 4 |
| Corridor rouvert | 2 | 5 | 3 | 2 | 4 |

Au tick 2, les deux traces ont les mêmes liens ouverts et produisent la même vue P05-X. Leurs obligations de transport diffèrent parce que la coupure a suspendu l’avancement de l’envoi. La vue statique ne suffit donc pas à déterminer son échéance dans cette fixture. Le temps restant provient de la trace P05-H. Ce témoin justifie une projection en lecture seule et la conservation de l’obligation lors d’un raccord futur.

Quatre contrôles passent sur les deux exécutions. Ils couvrent la coupure, la divergence des échéances, l’ordre des entrées avec absence de mutation et le rejet d’une inversion du corridor. Les deux traces P05-X sont identiques octet pour octet. La recette historique P05-X repasse ses sept tests et son résultat est également identique au résultat publié. Les 135 tests worldfit et les 18 tests de l’orchestrateur sont documentés dans la passe 2 d’origine.

La preuve porte sur des interventions synthétiques dans des traces déjà publiées. Elle ne fournit ni modèle de débit, ni conversion physique entre les unités X et H, ni effet causal externe. Le témoin de jeu d’origine couvre 12 enchaînements symboliques. La jouabilité humaine, les mesures empiriques, les ports d’instance et les budgets de représentation restent ouverts.
