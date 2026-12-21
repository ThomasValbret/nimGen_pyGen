# Relais EXP-05

L’arc retenu relie `p02:1296b188d9b5e2a1`, le port candidat de traçage et d’automatisation, à `p02:07bfcd3e39a9b432`, la logistique conteneurisée intermodale. G5 l’identifie par `g2:edge:15a0f8ddf85761ce647b448d` et rattache le port à `P06:32`. Les cinq UID de la tâche restent identiques. [Contrats et sources verrouillées](contracts.json)

## Portée de la preuve

Dans le profil synthétique préenregistré de P06, l’atelier disponible à N l’année précédente accélère la recherche terminale financée par le facteur du banc. Le rejeu exact retrouve 32 paires de trajectoires, 64 observations par horizon et 5 973 intervalles d’activité. En stagnation à 200 ans, les années des premiers candidats passent de 123 à 100 et de 191 à 155 pour les graines 24009 et 24015. Le compte des candidats et corroborations reste identique entre les bras et le gain de service agrégé est de 59 années-service pour chacun des sites N et S. Le scénario de référence ne comporte aucun intervalle exposé et ses bras coïncident. Le témoin rationnel franchit le même seuil en 9/10 sous 5/4 et conserve un résidu de 1/8 à l’échéance unité sous 1. [Mesures brutes](evidence/raw_results.json)

Le port documentaire porte sur la fraction traçable et la durée d’une obligation engagée et de ses transferts. Les interfaces F/H d’ENGINE-01 apportent des reçus et des autorités versionnés dans leur profil. Aucun de ses dix contrats d’instance ne lie `P06:32` et son UID. La disponibilité, l’absence, le substitut, la perte et la révocation restent à exercer dans une instance commune avec source et substitut autorisés, droits effectifs, transitions horodatées et seuil de service fixé avant mesure. [Reçu d’acceptation](acceptance_receipt.json)

## Consommateur du DAG

`P11-ENGINE-05` peut utiliser les témoins synthétiques pour la comparaison de profils à 100 et 200 ans, en conservant les dénominateurs et l’exposition. Le reçu transmet un rôle et une liaison d’instance ouverts pour l’arc G2. La branche conditionnelle `KEEP_UNPROVEN_ARC_DOCUMENTARY` s’applique. Le contraste propriétaire doit être relié à un contrat versionné et transmis à P10 pour qualifier ce seul arc dans le profil attesté. Le seuil 2/3 et les refus G4-D02 restent propres à la deuxième pratique dans le circuit P09. [Relais machine](handoff.json)

## Reproduction

Depuis la racine du dépôt, disposer de Python et des dépendances de `pyproject.toml`. Avec un clone limité à la branche, récupérer les révisions externes de preuve avant de lancer les commandes.

```sh
git fetch origin \
  fa588817f949f78b1bb0461a5248350ce5be6c07 \
  13af7527701d9631759e9b4001c3ad802fedf6ab \
  81b95cdca2a53bf78a5e12c87621cfccbac3c9d5 \
  edfc153789c692d519543bba7b70b190cb751e46 \
  75a0973679ec9789924a6cc7ff92864a76557953
sha256sum -c audit/implementation/capability_ports/manifest.sha256
python -B -m unittest discover -s audit/implementation/capability_ports -v
python -B -m unittest discover -s tests -v
python -B audit/implementation/capability_ports/discriminators.py --out ../exp05-readback.json
cmp ../exp05-readback.json audit/implementation/capability_ports/evidence/raw_results.json
```
