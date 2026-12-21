# Relais META-02 vers EXP-03

La branche `audit/lh-impl-P11-META-02-v1` part de `247f159925ceb5580f72d96f09c116f49b7ad8a7`, tête publiée d’ENGINE-00. Le port `p02:08a96af393fe8de0` conserve le type « relation infraction-sanction-procédure ». Le registre de référence atteste la compétence de `fixture:registry` sur l’affaire du banc dans `fixture:jurisdiction-A`. [Contrat](contracts.json)

Importer `InitialFact`, `Relation` et `CivilJurisdiction` depuis `worldfit.civil_jurisdiction`. Fournir le fait avec sa provenance, la juridiction, l’acte, l’autorité versionnée, la règle de compétence et le snapshot de mandats et de droits reconnus. `qualify` vérifie la compétence au tick demandé en lecture passive. `commit` vérifie la compétence à la date de l’écriture et journalise la relation sous son occurrence. Conserver le reçu et `source_anchor` pour la réouverture et le rejeu. Une occurrence déjà engagée retrouve le reçu original même après révocation. Une nouvelle occurrence exige un droit et un mandat effectifs au moment de l’écriture. [Témoins bruts](witnesses.jsonl)

Lors de la jonction EXP-03, prendre aussi les branches publiées d’ENGINE-01, ENGINE-02 et META-01 conformément au DAG. Raccorder le registre d’affaires de META-01, le propriétaire producteur G et les ports Xp/G/C/D. L’inscription de la relation relève de META-02. L’application de l’effet, la réception d’un avis et le second acte exigent leurs propres preuves. Une juridiction de production doit fournir la règle de compétence avec provenance, le périmètre et les dates du mandat et du droit reconnus, la règle d’effet de la révocation, ainsi qu’un port propriétaire assurant leur lecture à l’engagement. Relier ensuite mandat, consentement et autorité du second acte dans l’état commun. [Reçu](acceptance_receipt.json)

## Reproduction

Depuis la racine d’un clone propre de la branche, récupérer les révisions G2, P05-J, P09 et G4 épinglées. `P11_CIVIL_EVIDENCE` désigne un fichier neuf destiné au journal brut du test.

```sh
git fetch --no-tags origin 94fd654febe73f0c54c094fbd17e37aec80f8662 68cf4aef937da1a4d7f13e7b90efea4dc548ba6d edfc153789c692d519543bba7b70b190cb751e46 61d00c0d6e946a4047dae414fa35951419aeda2a
python -B -m audit.implementation.civil_jurisdiction.verify_reference
python -B audit/evidence/lh-run-P11-v1-2026-12-21/scripts/verify_g5.py --package audit/evidence/lh-run-P11-v1-2026-12-21
P11_CIVIL_EVIDENCE=/chemin/fichier-neuf.jsonl python -B -m unittest discover -s tests -v
sha256sum -c audit/implementation/civil_jurisdiction/manifest.sha256
```
