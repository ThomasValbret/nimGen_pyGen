# Modèles exportés v1

Le fichier `export_v1.json` contient les formes retenues localement avec leurs coefficients. L’implémentation et les formes rejetées restent dans `scripts/calibration.py`, les cibles et variantes dans `fixtures/campaign.json`, et les diagnostics dans `results/calibration.json`.

| Forme | Interprétation et domaine |
| --- | --- |
| Croissance limitée par minimum | Le stock multiplié par sa marge logistique est réduit par le facteur minimal parmi eau, nutriments et température. Le coefficient s’applique aux profils synthétiques sur un tick de fixture. |
| Survie Weibull | (S(t)=\exp(-(t/\lambda)^k)), où (t) et (lambda) sont des âges en ticks de fixture. La courbe donne une probabilité sur un lot de composants synthétiques. Le témoin d’indisponibilité d’un actif utilise un état d’usure discret et une réparation différée. |
| Modèle thermique explicite | La surface reçoit le forçage, la rétroaction et l’échange avec la couche profonde. La couche profonde reçoit l’échange avec le signe opposé. Le pas est d’un an et les paramètres sont chacun gelés entre ajustements. Les trois temps de réponse carbone et la conversion de masse en forçage sont des hypothèses synthétiques de `fixtures/campaign.json`. |
| Saison de station | L’année complète définit la phase, calculée avec 365 ou 366 jours selon l’année, par pas journalier. Les coefficients sont l’ordonnée à l’origine et les paires sinus/cosinus de chaque harmonique, en °C. La sortie est le proxy demi-somme des extrêmes. |
| Référence AC et réduction DC | Référence AC sans pertes à deux nœuds, modules de tension égaux à 1 p.u. Le DC est testé avec les seuils de l’angle, de l’erreur de puissance active et du besoin réactif fixés dans la fixture. La branche résistive fournit séparément le courant signé et la puissance dissipée. |
