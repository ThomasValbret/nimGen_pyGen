# Lost Humanity — P06 — Émergence technologique — v1

Le dossier contient la passe 2 et les preuves de référence pour le §9. Porte **PARTIAL**. Les deux copies du rapport natif du 18 décembre 2026 sont identiques à l’export joint de 43 788 octets. `import.json` enregistre le nom téléchargé et le SHA-256. Le programme et le guide ont été relus sur Notion, ainsi que le tableau 35i, puis les copies du transfert Git ont été vérifiées.

## Résultats

- **Intégrité documentaire.** Les 52 annexes et les 1 339 fichiers parents indexés ont été vérifiés en passe 2. Deux fichiers P05-A sont reproduits par XZ depuis leurs fragments Git. L’attestation d’ouverture de la passe 1 conserve sa valeur nulle.
- **Registre.** 113 lignes 35i conservent leurs identités G2, dont 16 technologies et 12 déclarations ARC. 41 arcs documentaires conservent leurs extrémités, dont 32 ports ouverts, 3 prérequis candidats et 6 accélérateurs. Les 158 fiches historiques sont couvertes par le contrôle parent. `g2_delta.jsonl` est intentionnellement vide.
- **Composition.** Les références P05-J font passer un acte autorisé par une chaîne formation–compétence–capacité. Les droits refusés ou périmés et les conflits de preuve ont des témoins séparés. Les huit technologies du banc sont des ancrages de provenance. Leurs paramètres, profils et effets opérationnels sont fictifs.
- **Campagne.** 768 trajectoires, 115 200 années de banc et 29 297 événements enregistrés. Les 24 784 vérifications passent après correction du raccord du résidu terminal, et 7 vecteurs Nim ainsi que 3 valeurs témoins passent. Les 13 tests de l’orchestrateur, Nim disponible, passent. Les 18 échecs initiaux de rejeu restent dans `evidence/failed-02/`.
- **Calibrations de banc.** Quatre sorties ajustées hors simulation sur 96 lignes d’entraînement et 32 lignes tenues à part par sortie. Les trois familles candidates, les observations synthétiques, les prédictions brutes et les résidus sont publiés. Cette construction teste la récupération d’une forme connue et la sensibilité d’échelle. Le choix du modèle de moteur et l’estimation empirique restent ouverts.

Les 16 graines appariées à 200 ans donnent en moyenne 6,875 validations en formation large, 4,875 en élite et 4,8125 au témoin. Le contraste d’accès inégal donne 9,5 unités d’usage distant contre 28,5 au témoin, avec 38 unités locales dans les deux cas. Les 16 trajectoires de stagnation atteignent 200 ans sans découverte. Le témoin sans garde et le témoin de parent unique sont réfutés par les cas minimaux d’ablation. Les paramètres du banc sont lisibles dans `tech_campaign_specs/preregistration.json`. Les coefficients ajustés hors simulation ne sont pas injectés dans ces trajectoires.

## Reproduire et lire

Les reçus d’exécution, les temps de processus, les versions Python/Nim/GCC et les recettes exactes figurent dans `evidence/`. Les commits de recette désignent des arbres de préparation locaux. Le code distribué dans ce dossier correspond aux octets testés dans les verrous des recettes finales. Le dépôt privé doit être accessible pour récupérer les opérateurs P05-J et les références amont.

Depuis la racine du dossier et dans un répertoire neuf `rejeu`, avec Python, NumPy et SciPy selon `evidence/environment.json`, utiliser le dépôt local authentifié `REPO` contenant le commit P05-J.

```sh
J=45e3160ad9150a6cc13e38a496fcdda0c208414d
J_REF=audit/evidence/lh-run-P05-J-integration-v1-2026-12-18/data/reference
mkdir -p rejeu/refs
git -C "$REPO" archive "$J" "$J_REF" | tar -xf - -C rejeu/refs
python -B scripts/experiment.py --reference "rejeu/refs/$J_REF" \
  --spec tech_campaign_specs/preregistration.json \
  --identities data/fixture_identities.json --output rejeu/raw
nim c -r --nimcache:rejeu/nimcache --out:rejeu/hazard scripts/hazard_vectors.nim
diff -rq evidence/python rejeu/raw
```

Le dernier `diff` affiche les journaux et verrous supplémentaires du dépôt. Les sept fichiers présents dans `rejeu/raw` sont comparables octet pour octet dans le même environnement. Le rejeu par `lh.py run` peut aussi pointer le commit de livraison et son dossier effectif, avec une recette nouvelle dont l’empreinte est recalculée après revue. Les comparaisons déterministes couvrent le profil local et des partitions de taux constants par intervalle. Les vecteurs Nim constituent un contrôle indépendant de la frontière temporelle à échelle entière.

Pour régénérer les registres, extraire le transfert `fc1e901889164c54b04ed9b49a5c5d4893b579f:audit/transfer/P06/P06-v1-2026-12-17` sans renommer son contenu. Dans une copie de travail du dossier de livraison, lancer `python -B scripts/reconcile.py REPO TRANSFERT COPIE` puis `python -B scripts/contracts.py COPIE`. Les chemins parents sont relatifs à la racine Git. Les tableaux G2 sont lus intacts. Le contrôle de publication est décrit dans `publication_receipt.json`.

## Portée de la preuve

Les trajectoires et les interventions appariées identifient les conséquences des choix **dans la fixture**. Les résultats documentaires et la vérification des octets établissent la provenance. Les études référencées dans le rapport original documentent des effets empiriques ou causaux dans leurs domaines, dont les subventions américaines étudiées par Howell. Les coefficients, délais et effets propres à Lost Humanity restent à caractériser. Les interventions incarnées constituent des témoins d’affordance. Le test traité porte sur les entrées, la permission et les effets observables; des sessions humaines restent à mener. Les horizons sont des années fictives et ne constituent aucune prévision.

P05-J signale l’ouverture de M12 et des autorités locales. P04 qualifie M40 en route structurale, avec autorité d’instance ouverte. Les preuves P05-F/G/H/A/E gardent leur portée locale; les registres exacts sont disponibles via les SHA de `input_lock.json` et `evidence/transfer_verification.json`. Aucun lot P05 n’a été réexécuté dans son ensemble.
