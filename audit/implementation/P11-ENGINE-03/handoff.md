# Relais P11-ENGINE-03

Le [reçu](receipt.json) qualifie les vues et les actes directs du banc P07. La branche `audit/lh-impl-P11-ENGINE-03-v1` part du reçu ENGINE-02 `56495500d10a96e55eb1a3aec86676d25e330a04`, qui descend des livraisons ENGINE-00 et ENGINE-01. Les manifestes de ces trois livraisons se vérifient chacun à leur révision. Les [entrées vérifiées](inputs-verified.json) fixent les six UID, les ports, les décisions et les verrous G5.

## Interface de référence

`WorldActions` compose le propriétaire P07 avec les ports hérités de `WorldCircuits`, sur le même journal P08 et avec un identifiant de profil dédié. Le constructeur attend un `SocialWorld` P07 initial non scénarisé, une origine en microsecondes, un propriétaire P07 et un registre G de juridiction déclarée. L’hôte de confiance fournit les identités authentifiées, les droits et le calendrier. `compose` dans `tests/test_world_views_actions.py` donne un exemple complet. Chaque commande P07 traite une heure du même monde social. L’heure de soumission et d’engagement est `origin_tick + hour * HOUR_US`. Le planificateur soumet un seul choix pour cette heure selon le profil P07.

`view(key, actor, permission)` lit une version unique du journal et exige un droit et un mandat `household.view` pour le titulaire. La lecture retourne le domicile et la présence du titulaire, son horaire et sa présence au travail, son stock alimentaire, son dernier repas observé, son repos, sa garde et les effets de soin reçus à son niveau. Les avis utilisent la projection P07 des événements reçus. Une déclaration d’horaire identifie son émetteur. Le stock, les relations et les états privés des autres personnes demeurent dans les interfaces d’audit de l’hôte. `household_projection` prend un état déjà autorisé et l’interface joueur passe par `view`.

L’hôte utilise `propose`, `resolve`, `engage` et `notify` hérités. Les actions `social.ask`, `social.support`, `social.childcare`, `social.job_join`, `move` et `household.wait` vérifient le propriétaire, la version, le tick, la juridiction, le mandat et la cible selon le contexte de P07. Le reçu P11 porte l’identifiant d’entrée P07, les dates et les versions utilisées. Un reçu de commande identifie une entrée appliquée. Les avis et le journal du producteur attestent les effets métier, dont l’arrivée, l’admission à l’emploi, la réception du message et le transfert du soutien. Le déplacement au domicile et la candidature individuelle réutilisent les règles du banc P07. Les offres de logement, la disponibilité clinique et celle des réseaux exigent des ports et droits d’instance qualifiés.

Les quatre politiques du scénario P07 garde tardive partent de la même tête à h17. À h22, le soutien modifie les comptes de −20 et +20 jetons. La garde de quatre heures coûte 60 jetons au foyer et crédite l’institution de 60. Le déficit cumulé des enfants passe de six à deux heures. Le renoncement laisse le choix de loisir sans commande puis reprend la même routine que l’attente. Il produit le même état et le même journal. Les [témoins bruts](witnesses.jsonl) contiennent les reçus, événements, comptes, refus et bilans par unité.

## Prémisses aval

| Consommateur | Relais |
| --- | --- |
| EXP-09A | Le jalon reste ouvert. Apparier les identités P07 et D sous une seule autorité par personne et créneau, fournir le calendrier d’instance, la provenance du consentement, le droit d’annuler, les coûts par unité, la règle de concurrence travail ou garde, les égalités, l’option suivante et la réception. Rejouer les contrastes et publier le reçu sur la branche EXP-09A prévue. |
| EXP-09B | Le relais P07 → P11 lie le circuit confirmatoire à EXP-09A et ENGINE-03. Les traces techniques donnent effet, réception et provenance. La validation humaine dépend des sessions consenties et du protocole de contrebalancement. |
| Intégration V1 et IMP-02 | Le registre G et la frontière commune sont réutilisables. Le raccord des réservations de loisir, du stock F livré et des places E à la personne suivie doit être établi par des propriétaires et preuves d’instance. Les témoins historique d’agenda et SocialWorld gardent leurs domaines propres. |

Le banc D et le foyer P07 peuvent écrire dans la même base. Le test vérifie l’unicité du journal et la coexistence des reçus. L’autorité d’une réservation D sur la routine réelle d’une personne est la prémisse encore ouverte. Le loisir reste candidat. Les mandats étendus, l’arbitrage d’une vacance contestée et les prises institutionnelles gardent leurs qualifications ouvertes.

## Reproduction

Depuis un clone HTTPS disposant des références historiques du [relevé des branches](remote-refs-before.tsv), exécuter depuis la racine avec une destination neuve pour les témoins.

```sh
a=audit/implementation/P11-ENGINE-03
g=audit/evidence/lh-run-P11-v1-2026-12-21
sha256sum -c "$a/manifest.sha256"
python -B "$a/verify_inputs.py" > /chemin/de/verification/inputs.json
cmp /chemin/de/verification/inputs.json "$a/inputs-verified.json"
python -B "$g/scripts/verify_g5.py" --package "$g" > /chemin/de/verification/g5.json
cmp /chemin/de/verification/g5.json "$a/g5-verify.json"
P11_HOUSEHOLD_EVIDENCE=/chemin/de/verification/witnesses.jsonl python -B -m unittest discover -s tests -v
cmp /chemin/de/verification/witnesses.jsonl "$a/witnesses.jsonl"
```
