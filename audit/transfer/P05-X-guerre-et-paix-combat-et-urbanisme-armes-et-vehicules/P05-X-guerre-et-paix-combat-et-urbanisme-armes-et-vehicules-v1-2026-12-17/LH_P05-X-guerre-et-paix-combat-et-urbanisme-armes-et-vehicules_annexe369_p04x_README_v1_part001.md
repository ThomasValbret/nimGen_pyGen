# P04x — reprise G1R / livraison de reconstruction
Statut **PARTIAL**. Le rapport original P04x a été retrouvé ; l'archive brute originale annoncée par la recherche approfondie n'était pas disponible dans les pièces accessibles. Une nouvelle campagne X01r–X15r a donc été préenregistrée et exécutée deux fois. Elle ne constitue pas un replay exact de l'ancienne campagne. Aucune fusion avec P04 ni modification des registres.
 
Archive livrée dans ChatGPT : `Lost_Humanity_P04x_G1R_reconstruction_2026-12-15.zip`, 33 fichiers, 9 812 118 octets. SHA-256 `6690eb4e81c3b85cfbb9e4fb3de36df2068aa488e2b069fe95cac897462d60f6`. Les huit livrables, scripts, traces, manifeste et interfaces P05/P06/P07/P08 sont dans cette archive. Ce dossier Git contient le reçu documentaire, **pas** le ZIP ni les fichiers volumineux. Consulter `delivery_receipt.json`.

## Entrées
- G2 v2 : 94fd654febe73f0c54c094fbd17e37aec80f8662.
- G1R / P03-R : 6cffe91b1e6be3c90b781eb8dfc9b99eb4f2f8fa.
- P03-b : 080ee489282d1237e1f4dea136e9004da2dd7564.
- [Mandat](https://app.notion.com/p/43670f92670b81f4a216ea47dc3511c3).

## Résultats nouveaux
119/119 checks, 15 expériences, 14/14 sections déterministes égales au rejeu hors X14 (mesures de coût).
3 632 UID candidats, 234 contrats, 12 587 arêtes, 158 fiches protégées : inventaire et correspondance structurelle, pas fermeture causale d'instance.
Vecteur de référence RNG P03R.rng.sha256-framed.v1 conforme pour octets, digest, mot, borne et uniforme ouvert. Partition disjointe de 512 UID avec 64 promotions, conservation des références et obligations. Hazard repris à 20 s contre 22 s après reset.
Initialisation sur données synthétiques hors oracle : TV moyenne (ascendant/descendant/mixte) indépendant 0,02908/0,00488/0,01730 ; positif 0,02702/0,30164/0,01240 ; négatif 0,02123/0,30032/0,00856 ; décalé 0,59915/0,30164/0,59786. Le mixte n'est pas universellement supérieur.
À 100 et 200 ans, TV joint/micro 0,00528 et 0,00856 ; marginal/micro 0,25920 et 0,26166 (chaîne synthétique, cinq graines, 10 000 agents, bruit Monte-Carlo inclus).
Recommandation R : choisir la représentation par suffisance du mécanisme, sous invariants G1R. Aucune architecture globale D nouvelle. C6/C7 et certains hybrides sont seulement des prototypes de stockage et contrats ; R2/D3, vraie initialisation empirique et monde complet restent ouverts.
 
## Dépôt
Rejouer depuis le ZIP : `python -m pip install -r requirements.txt` puis `python scripts/run_campaign.py --sources sources/inputs`. Le ZIP conserve le rapport d'origine et le premier script qui échouait sur un chemin d'entrée. Pour le contrôle P00 ajouter son archive source de 45 Mo. Ne pas traiter les anciens liens sandbox comme des liens GitHub.
