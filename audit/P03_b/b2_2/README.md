# P03-b2.2 — complément indépendant
Parent b2.1 f2be9f30f7fb2c5d73eaf759927670c8194169f6. Aucun ancien P03/P04 utilisé. Rejeu de l'archive b2 : 9/9 SHA256 et champs déterministes identiques; b1 brut absent. Candidat besoins rationnel : 147 agents, 6723 transitions, 1180/1180 contrôles (première passe 1179, ajout du témoin nonprogress). Ce candidat ne modifie pas les sources historiques; politique de priorité proposée, pas ratifiée. Stocks dimensionnels normalisés, non matière physique. RNG : 6 KAT Random123, 10006 cas par compilation C, quatre compilations GCC/Clang O0/O3, 0 divergence avec Python. D3 limitée aux mots bruts sur un hôte. G2: 40 profils directs, 170 spécialisations avec liens candidats, 24 sans famille; aucune autorité déduite. Tous les résultats restent R/C/A dans le périmètre des fixtures.
Rejeu depuis audit/P03_b/b2_2 :
- python -B needs_exact.py ../historical
- python -B portable_rng.py
- python -B verify_replay.py /chemin/P03_b2_preuves_Python_et_rapport_b1.zip
Le dernier nécessite NumPy. Le reçu original de rejeu intégral et le manifeste SHA256 local sont dans l'archive complémentaire P03_b2_2_preuves.zip, SHA256 a9bb4d06502a420f30b32fd0e87ada58ef7ad7854d1fdff74657e6fbf3943002. Le code/les reçus compacts publiés ici sont vérifiés par blob Git.
Le préenregistrement a été écrit localement avant la campagne, pas commité à cet instant. Aucun test de production six couches, Nim ou R2 complet. Gate PARTIAL.
