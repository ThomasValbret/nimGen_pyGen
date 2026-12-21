# Relais EXP-07

`P11-ENGINE-05` demande EXP-07 lorsqu’une compaction influe sur une intervention. Pour cette jonction et pour les propriétaires P04/P04x, le reçu maintient le détail dans le profil cible. Le contre-exemple borné concerne le départ individuel `dispatch` sous le droit G et le mandat du banc ENGINE-01. Une vue qui conserve seulement les comptes de droits par sujet et par cible perd l’appariement nécessaire à la décision. Les deux états ont les mêmes marges, et leurs effets sur le départ, le transit et la présence à destination sont respectivement `(1, 1, 1)` et `(0, 0, 0)`. Les empreintes et le journal détaillés servent à la vérification et à la reprise. Ils ne font pas partie de cette vue de marges. [Contrats](contracts.json) · [Reçu](acceptance_receipt.json) · [Sorties](witnesses.json)

Le banc réutilise la garde H, les versions et mandats G, et l’inscription E sur reçu d’ENGINE-01. Le checkpoint P08 préserve cet état détaillé à la reprise locale. Le transfert G1R d’autorité, la promotion et le retour sont rejoués dans leurs propres fixtures P04, y compris les refus sur clé manquante, version périmée, phase invalide et propriétaires incompatibles. Les reçus EXP-04, EXP-05 et ENGINE-02/03 ont été consultés pour rechercher une liaison cible. Leurs profils de référence n’apportent pas la classe et le contrat de changement d’échelle demandés par EXP-07. [Sources](sources.json) · [Vérification](inputs-verified.json)

Pour rouvrir l’activation conditionnelle, P04/P04x et le propriétaire du mécanisme doivent livrer un verrou d’instance. Il doit fixer la classe nécessaire, le profil compact candidat, la loi et l’oracle en vigueur, les versions et intervalles d’autorité, les transitions autorisées, la reprise et les observables joints. Les marges des seuls écarts admissibles ou la preuve de commutation exacte doivent être établies avant les mesures. Le contraste local retire une projection précise du champ de l’équivalence exacte. Le budget d’approximation du profil cible reste ouvert. [Préenregistrement](preregistration.json)

## Reproduction

Depuis la racine d’un clone, disposer des révisions verrouillées dans `sources.json` et des deux preuves du DAG. Utiliser un dossier de sortie neuf.

```sh
a=audit/implementation/resolution
g=audit/evidence/lh-run-P11-v1-2026-12-21
sha256sum -c "$a/manifest.sha256"
python -B "$a/verify_inputs.py" > /chemin/de/verification/inputs.json
cmp /chemin/de/verification/inputs.json "$a/inputs-verified.json"
python -B "$g/scripts/verify_g5.py" --package "$g" > /chemin/de/verification/g5.json
cmp /chemin/de/verification/g5.json "$a/g5.json"
P11_RESOLUTION_EVIDENCE=/chemin/de/verification/witnesses.json \
  python -B -m unittest discover -s tests -v
cmp /chemin/de/verification/witnesses.json "$a/witnesses.json"
```
