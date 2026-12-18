# Lost Humanity — P04x, nouvelle archive de reconstruction G1R

Ce paquet n'est pas le ZIP original de recherche approfondie. Il contient le rapport original inchangé et une **nouvelle** campagne X01r–X15r avec preuves brutes, préenregistrement, script, huit livrables et interfaces.

## Rejouer

Python 3.13.5, NumPy 2.3.5, NetworkX 3.6.1 (versions mesurées).

```bash
python -m pip install -r requirements.txt
python scripts/run_campaign.py --sources sources/inputs
```

Les archives indispensables G2/P03 et P02 sont jointes dans `sources/inputs`. L'archive P00 de 45 Mo n'est pas dupliquée ; pour réexécuter aussi son contrôle SHA/CRC, ajouter le fichier P00 original dans `sources/inputs/`. Son absence n'empêche pas la campagne. Les métriques temporelles peuvent varier. Relire le reçu de rejeu pour la portée de l'égalité. Le script régénère les sorties locales, donc conserver le ZIP de preuve intact avant un rejeu.

`run_manifest.json` contient les empreintes des fichiers sauf le manifeste lui-même. Voir `research_P04x.md`, `decision_P04x.md` et `evidence/execution_receipt.json`. Les références sandbox présentes dans le rapport original ne désignent pas les nouvelles pièces. Aucun claim de reproduction à l'identique de l'expérience originale, de conformité de production G1R ou de R2/D3 général.
