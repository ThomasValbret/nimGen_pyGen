"""Human-readable receipt assembled from executed artifacts."""
from __future__ import annotations

from pathlib import Path


def render_delivery_report(summary,audit,receipt,output):
    out=Path(output);m=summary['manifest'];counts=audit['catalogue_counts']
    labels={
        'EXECUTABLE_CONTRACT':'Contrat exécuté à partir de ports définis',
        'ARCHIVE_READ_ONLY':'Lecture d’une valeur historique/immuable fournie',
        'AUDIT_ONLY':'Instrument logiciel',
        'MODEL_TEMPLATE_BLOCKED':'Gabarit de modèle, cible ou paramètres non déterminés',
        'PARTIAL_OPERATOR_BLOCKED':'Sous-opérateur disponible, contrat complet non terminé',
        'BLOCKED_SEMANTICS':'Relation constitutive ou sémantique encore à définir',
    }
    lines=[
        '# Atelier de relations — livraison exécutée',
        '',
        'Date de livraison : 13 décembre 2026. Mandat : construire la machine d’automatisation et l’exécuter, sortie par sortie.',
        '',
        '## Résultat',
        '',
        f"Le paquet contient un atelier Python fonctionnel, ses données, ses recettes, ses modèles et ses contrôles. Le lot empirique a produit **{m['model_count']} modèles** : **{m['fitted_output_count']} sorties statistiques ajustées séparément**, **{m['published_equations_executed']} équations publiées exécutées** et **{m['conditional_tables_compiled']} tables conditionnelles compilées.",
        '',
        f"Le catalogue préserve **{audit['catalogue_item_count']} items**. Il mobilise **{audit['executable_kernel_count']} opérateurs partagés**, contrôlés par **{audit['kernel_fixture_count']} cas synthétiques**. La suite logicielle a exécuté **{receipt['unit_tests_run']} tests**, statut **{receipt['status']}**.",
        '',
        'Ces comptes mesurent des objets différents. Les additionner ne donne pas un nombre de variables causalement validées. Les formules FAO, les cibles INSEE/PATH et les contrats de registre ne résolvent pas, ensemble, tous les mécanismes individuels.',
        '',
        '## Ce que la machine automatise',
        '',
        '1. Lire une fiche de sortie, ses entrées, son domaine, ses sources et ses contraintes.',
        '2. Séparer les groupes d’apprentissage, de sélection et de test ; refuser les fuites détectables.',
        '3. Ajuster les familles explicites autorisées, une sortie à la fois, sous contraintes.',
        '4. Choisir la famille et la régularisation sur la validation ; mesurer ensuite le test.',
        '5. Recontrôler le domaine et les témoins locaux après export des coefficients.',
        '6. Exporter une évaluation rationnelle exacte avec provenance, unités et limites d’usage.',
        '7. Vérifier les dépendances, conserver les autres modèles lors d’un fit isolé et marquer ses descendants à revérifier.',
        '8. Exécuter un item depuis son identifiant et sa liaison d’opérateur ; produire la file des relations non résolues.',
        '',
        'Les données ne sont pas inventées par le générateur. L’acquisition des sources et le choix des sémantiques de ce lot ont été réalisés pendant le travail ; le programme local ne prétend pas découvrir seul n’importe quelle loi scientifique sur Internet.',
        '',
        '### Optimum retenu',
        '',
        'Dans une famille de bases fixée, l’ajustement minimise une erreur quadratique et une pénalisation quadratique strictement positive, sous contraintes linéaires. Cela définit un optimum unique de coefficients dans ce problème fixé, lorsqu’il est faisable. Le solveur fournit un certificat numérique avec ses tolérances ; ce n’est ni une preuve exacte du solveur ni une identification causale. Le choix de famille reste une comparaison sur validation.',
        '',
        '## État réel des items',
        '',
        '| Statut | Nombre |',
        '| --- | ---: |',
    ]
    for key in ['EXECUTABLE_CONTRACT','ARCHIVE_READ_ONLY','AUDIT_ONLY','MODEL_TEMPLATE_BLOCKED','PARTIAL_OPERATOR_BLOCKED','BLOCKED_SEMANTICS']:
        lines.append(f"| {labels[key]} | {counts.get(key,0)} |")
    lines += [
        '',
        '« Exécutable sur ports fournis » signifie que l’opération et ses entrées sont définies. Cela n’implique pas que le moteur ait produit ces entrées ni que leur génération causale soit établie. Une projection de créances ne crée pas une économie, et un réducteur de changement de nom ne décide pas à la place de l’institution qui l’autorise.',
        '',
        f"Les cas synthétiques passent par les liaisons propres de **{audit['item_binding_fixture_count']} fiches**. Les **{len(audit['executable_items_without_individual_fixture'])} autres fiches exécutables sans cas individuel** sont explicitement listées dans le rapport de compilation ; le partage d’un opérateur testé ne leur attribue pas une validation individuelle fictive.",
        '',
        f"La file `results/work_queue.json` conserve les **{audit['unresolved_full_item_contracts']} contrats complets non résolus**, leurs parents et leurs raisons de blocage. Son ordre utilise la portée documentaire vers les autres items, sans prétendre mesurer une importance empirique ou ludique.",
        '',
        '## Fonctions effectivement ajustées',
        '',
        'Les deux tableaux INSEE ont chacun une moyenne et sept quantiles de rang de revenu enfant conditionnels au rang parental. Les tableaux ne sont pas deux validations indépendantes : leur population se recouvre. Le test retient des contextes de rang hors ajustement dans la même source ; il ne valide pas les trajectoires individuelles, une causalité ou une extrapolation à 2030/2255.',
        '',
        '| Sortie | Forme choisie | MAE de test, rang | RMSE de test, rang | Contextes test |',
        '| --- | --- | ---: | ---: | ---: |',
    ]
    for f in summary['fits']:
        t=f['test'];lines.append(f"| {f['id']} | {f['selected_family']['kind']} | {t['mae']:.6g} | {t['rmse']:.6g} | {t['n_contexts']} |")
    b=summary['bmr_comparison']
    lines += [
        '',
        '## Équations et tables sources',
        '',
        f"**Métabolisme basal.** Six équations FAO/OMS/UNU ont été compilées puis comparées à {b['measurement_groups']} moyennes mesurées publiées : MAE {b['mae_MJ_day']:.6g} MJ/j, RMSE {b['rmse_MJ_day']:.6g} MJ/j. Le recouvrement des sujets avec les données d’ajustement historique n’est pas établi. Il ne s’agit pas d’une validation clinique individuelle indépendante. La composante basale ne remplace ni l’effort, ni la thermorégulation, ni la croissance ou la maladie. La conversion 1 MJ/j = 625/54 W est exacte.",
        '',
        '**Mobilité des revenus.** Une table de quintiles et une table régionale sont compilées. La colonne parentale Q4 publiée totalise 99,6 %. Les données brutes sont conservées et la projection proportionnelle vers une distribution de somme un est explicite. La Corse reste absente de la table régionale ; aucune probabilité n’est fabriquée.',
        '',
        '**Tabac.** PATH fournit 27 contextes à quatre états d’usage à l’entretien suivant, ainsi que 18 contextes de rechute avec intervalles publiés. Les poids d’enquête restent ceux de la source ; les effectifs bruts ne sont pas détournés en dénominateurs binomiaux. Ce ne sont ni des hazards continus ni des effets causaux du prix. Les marges séparées d’âge, de sexe ou de revenu ne sont pas multipliées pour fabriquer une distribution jointe.',
        '',
        'Les liaisons précises aux variables et interfaces se trouvent dans `data/evidence_bindings.json` ; dates, populations, licences vérifiées et restrictions dans `data/SOURCES.md`.',
        '',
        '## Contrôles et limites',
        '',
        '- Les quantiles exportés ne se croisent pas sur leur domaine déclaré. Une interpolation entre quantiles reste un choix de génération et ne détermine pas une distribution empirique unique.',
        '- La cohérence entre la moyenne de cette interpolation et la moyenne ajustée séparément est rapportée dans `results/checks/quantile_order.json`. Un écart est signalé, sans réentraînement caché.',
        '- Les tests négatifs couvrent notamment contraintes incompatibles, faux succès du solveur, fuite de partition, arité artificielle, influence effacée par arrondi, mauvais typage de base et tables de probabilités mal formées.',
        '- L’évaluation des coefficients gelés emploie des rationnels exacts. La réoptimisation utilise NumPy/SciPy : sa portabilité byte-exact entre machines n’est pas certifiée.',
        '- Les tirages sont adressés par graine, identités immuables de l’entité et du phénomène, et occurrence. Les noms d’affichage ne sont pas utilisés.',
        '- Le journal de l’atelier ajoute des événements de calcul ; il ne remplace pas le livre des entrées d’un monde jouable.',
        '- Le raccord de jeu individuel et ses témoins sont rapportés séparément dans results/game. Conservation mondiale, latences entre les six couches et commutation fin/grossier ne sont pas déclarées validées.',
        '',
        '## Rejouer',
        '',
        'Depuis le dossier décompressé, après installation des dépendances indiquées dans le README :',
        '',
        '```bash',
        'python verify_delivery.py',
        'python -m worldfit evaluate results/models/bmr_F_18_30.json --values \'{"body_mass_kg":"55"}\'',
        'python -m worldfit fit recipes/empirical/insee1990_mean.json --data data --output results_replay',
        '```',
        '',
        '`verify_delivery.py` reconstruit le lot et enregistre la vérification. Pour préserver les modèles livrés et produire un second lot : `python -m worldfit run --data data --output results_replay`. Les commandes `kernel`, `item` et `audit` sont documentées dans le README.',
        '',
        '## Sources primaires',
        '',
        '- [INSEE, mobilité intergénérationnelle, 2022](https://www.insee.fr/fr/statistiques/6441712) — [classeur officiel](https://www.insee.fr/fr/statistiques/fichier/6441712/ia73.xlsx).',
        '- [FAO/OMS/UNU, Human energy requirements, 2004](https://www.fao.org/4/y5686e/y5686e00.pdf), tableaux 5.2 et 5.10.',
        '- [Kasza et al., 2018, PATH W1–W2](https://pmc.ncbi.nlm.nih.gov/articles/PMC6266124/), tableau 2, DOI 10.3390/ijerph15112556.',
        '- [Edwards et al., 2020, PATH W1–W3](https://pmc.ncbi.nlm.nih.gov/articles/PMC7517708/), tableau 3, DOI 10.1136/tobaccocontrol-2020-055660.',
        '',
        'Les résultats numériques d’ajustement et de vérification ci-dessus sont produits par le logiciel livré. Les coefficients synthétiques des exemples servent seulement aux tests.',
    ]
    target=out/'rapport_livraison.md';target.write_text('\n'.join(lines)+'\n',encoding='utf-8')
    return target
