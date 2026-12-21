# Relais P11-ENGINE-02

La branche `audit/lh-impl-P11-ENGINE-02-v1` part du reçu final ENGINE-01. Le [reçu de rejeu](replay_receipt.json) renvoie aux [entrées](inputs-verified.json) et au [journal des cas](witnesses.jsonl). Les manifestes antérieurs se vérifient sur leurs propres révisions. Le fichier partagé `world_ports.py` étend la transaction P08 aux écritures conjointes et conserve le profil ENGINE-01.

## Contrat du banc

Créer `WorldCircuits` avec les ports et autorités fournis par la racine de composition. Voir `setup_world` dans les tests pour une instance complète. Le profil de stockage est distinct pour empêcher une ouverture accidentelle avec des transitions incompatibles. Les commandes héritées et les quatre actions supplémentaires utilisent le même journal, les mêmes versions et le même protocole `propose → resolve → engage`. Le planificateur de confiance fournit les identités, les dates et le constat d’exécution. Les dates 1 à 9 sont les ticks réduits du banc. Le rejeu P09 conserve séparément les dates originales en microsecondes.

* Après `reserve_order`, présenter `ship` à F avec la commande, la clé H et la route. Le lot porte l’identité de la commande. H déclare le livre F et les sites du vendeur et de l’acheteur. La garde H localise le stock comptabilisé par F. Les additionner doublerait le bilan. L’engagement lie la version H, le mandat et l’échéance minimale au départ. Après `advance`, passer à `settle` l’occurrence d’arrivée du lot. Le contrat P05-J maintient la dette déjà engagée lors d’une révocation tardive. Un transport avec perte exige une règle de partage du risque encore absente.
* `enroll` réserve une place D et fixe la version de compétence B. L’activité `practice` exige le reçu correspondant, la présence E, l’instrument, l’exécution constatée et l’autorisation G à la date d’effet. Le port B conserve la consommation du siège avec l’occurrence. La première pratique applique le feedback P05-J. La deuxième utilise P06 comme dans P09. Le profil s’arrête à cette deuxième pratique. Le score rationnel du banc ne qualifie ni une échelle empirique ni l’adoption d’un service.
* En cas de conflit, relire les versions. Un rejeu identique retrouve le reçu. Une commande différente sous le même identifiant échoue. Pour une reprise, conserver `source_anchor`. Le journal de témoins distingue les mondes indépendants par le nom du test.

| Consommateur | Relais et condition restante |
| --- | --- |
| P11-ENGINE-03 | Lire le stock livré et les activités engagées. Établir la disponibilité réelle du service et la vue du foyer. |
| EXP-02 | Reprendre les reçus F/H et les bilans par unité. Vérifier la boucle propriétaire sur ses cas. |
| EXP-03 | Contrôler le mandat G à l’effet et l’occurrence. Fournir réception civile et consentement. |
| EXP-08 | Utiliser la coupure, la reprise et les refus atomiques. Qualifier la frontière D3 sur son périmètre. |
| EXP-09A | Relier la place D et la présence E aux faits de loisir du monde joué. |
| IMP-01 | Comparer les têtes P09 et la reprise locale. Déclarer backend et objectifs de reprise. |
| IMP-02 | Partir des contrastes vérifiés et mesurer le coût sur la couverture visée. |

## Reproduction

Dans un clone disposant des branches historiques du [relevé](remote-refs-before.tsv), exécuter depuis la racine avec une destination de témoins neuve.

```sh
a=audit/implementation/P11-ENGINE-02
g=audit/evidence/lh-run-P11-v1-2026-12-21
sha256sum -c "$a/manifest.sha256"
PYTHONPATH=. python -B "$a/verify_inputs.py" > inputs.check
cmp inputs.check "$a/inputs-verified.json"
python -B "$g/scripts/verify_g5.py" --package "$g" > g5.check
cmp g5.check "$a/g5-verify.json"
P11_CIRCUIT_EVIDENCE=witnesses.check python -B -m unittest discover -s tests -v
cmp witnesses.check "$a/witnesses.jsonl"
```

Le vérificateur rejoue les neuf commandes P09 dans les deux modes du Store. Il contrôle les contrastes archivés de l’ordonnanceur et de la formation. Les tests exercent les nouveaux circuits. Le transfert d’époque P09 reste une preuve historique sur son propre flux.
