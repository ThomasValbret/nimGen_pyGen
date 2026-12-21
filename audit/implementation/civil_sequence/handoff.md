# Relais META-01 vers EXP-03

Le format de référence de `commun.affaires_en_instance` conserve le port `p02:3f39616a4b90fca7` et les ancres de M18 et M26. Le contrat versionné s’applique à une séquence ordonnée d’affaires. La position et le contenu de chaque entrée sont conservés à l’écriture et à la lecture. Les champs du registre voyagent avec leur affaire. Le format de la séquence ne comporte aucune dimension physique. [Contrat](contracts.json)

Le témoin utilise `G.process` dans le banc P05-J et le journal repris de P08 dans ENGINE-00. Le registre G applique son tri de service de référence aux deux affaires de même date d’arrivée. La séquence conserve leur ordre d’entrée après traitement, écriture et réouverture SQLite. Les champs `arrival` et `remaining` relèvent du banc G. La lecture passive préserve la tête du journal. Les refus de doublon, d’unité physique sur l’enveloppe et d’écriture périmée la préservent également. [Témoins](witnesses.json)

EXP-03 peut utiliser `encode_cases` et `decode_cases` pour faire transiter le snapshot du registre entre les ports de son instance, en conservant l’identité de chaque affaire et la distinction entre décision, effet, information et action. L’activation exige encore un propriétaire habilité dans la juridiction, ses droits sur l’intervalle et le raccordement des écritures M18/M26. Le propriétaire doit adopter le format, fournir la preuve du greffe durable et organiser le mandat, le consentement et l’autorité du second acte dans l’état commun. [Reçu d’acceptation](acceptance_receipt.json)

## Reproduction

Depuis la racine d’un checkout de la branche, récupérer les trois entrées Git épinglées qui alimentent le contrôle source. Le banc écrit une base SQLite temporaire et émet ses observations en JSON.

```sh
git fetch --no-tags origin 94fd654febe73f0c54c094fbd17e37aec80f8662 68cf4aef937da1a4d7f13e7b90efea4dc548ba6d 61d00c0d6e946a4047dae414fa35951419aeda2a
python -B -m audit.implementation.civil_sequence.verify_reference
python -B audit/evidence/lh-run-P11-v1-2026-12-21/scripts/verify_g5.py --package audit/evidence/lh-run-P11-v1-2026-12-21
python -B -m unittest discover -s tests -v
sha256sum -c audit/implementation/civil_sequence/manifest.sha256
```
