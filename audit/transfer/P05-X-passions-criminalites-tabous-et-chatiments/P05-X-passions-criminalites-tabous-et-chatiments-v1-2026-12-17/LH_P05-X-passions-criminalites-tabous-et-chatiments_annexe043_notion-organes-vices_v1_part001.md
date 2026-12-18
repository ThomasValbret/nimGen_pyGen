# Organes, vices et détresse — habiter les corps

Source : https://app.notion.com/p/43370f92670b81e49a56e0ab03f0d7d3
Révision : 2026-12-11T18:32:08.548Z

## Le modèle

La chaîne part de la base, comme demandé : constitution tirée à la naissance, métier du parent, milieu social, éducation, gènes d'intelligence et de charisme, niveau d'étude (le diplôme supérieur existe, la médecine l'exige), métier, taux horaire, niveau de vie, alimentation (la nourriture saine coûte 40 % de plus). Dix métiers dont sept de service : médecin (cabinet hors de l'îlot), débitant de spiritueux, tabagiste, maraîcher, gérant de salle de sport, gérant de boîte de nuit (fenêtre nocturne), dealer (l'entrepôt de la rue la plus proche : la zone délinquante).

Le corps est une liste d'organes avec des tailles relatives : peau 33 %, os 31 %, sang 15 %, foie 5 %, estomac 4 %, cerveau 4 %, poumons 4 %, reins 1 %, cœur 1 %. La probabilité quotidienne d'une maladie y est proportionnelle à la taille de l'organe ET à l'exposition cumulée du canal : le tabac expose les poumons (0,02 par jour fumé), l'alcool le foie (0,0025 par verre), l'âge expose os, peau, cœur, cerveau, la sédentarité le cœur. Personne n'écrit que le fumeur a un cancer : l'exposition monte chaque jour, le taux avec elle. L'immunité (constitution, nuit complète, sport, nourriture saine, moins les toxiques) freine le développement ; la rémission exige une maladie jeune dominée ; la gravité 1,0 d'un organe vital tue ; les maladies non vitales plafonnent à 0,9.

L'accès aux soins a deux barrières : l'argent (la séance coûte 0,25, on peut renoncer faute de moyens, une fois par maladie, au journal) et les heures (le cabinet ouvre l'après-midi, la boîte de nuit la nuit ; on marche hors de l'îlot jusqu'au praticien le plus proche). Chaque serveur de lieu tient une permanence quotidienne qui couvre la fin de sa fenêtre horaire, prioritaire sur le sommeil (on tient la boutique, on dort à la fermeture) ; la garde reste en secours, par sprint court de deux heures : un shift complet de garde armerait la règle des seize heures et tiendrait le lieu fermé le lendemain, c'est la boucle qui tenait le débit fermé pendant la mise au point.

Vices et vertus tirés du niveau de vie : tabac (paquet de cinq jours chez le tabagiste, cinq cigarettes par jour espacées), alcool (verres au débit, à la boîte après 21 h), jeu (paris dans la zone, mise 0,08, gain ×3,5), lecture (gratuite), sport à la salle, nourriture saine. Chaque pratique paie un vendeur : l'argent des vices va aux vendeurs, celui des vertus au gérant de salle. La détresse est un stock lent à trois causes (argent : caisse basse ; amour : liens faibles ou solitude ; santé : maladie grave) ; la crise déclenche une conséquence qui dépend de la cause dominante : la misère va tout miser à la zone, le chagrin va boire trois verres (ou pleure si la caisse est vide), l'angoisse de santé perd sa nuit. Le marché de l'emploi roule une fois par mois, pondéré par charisme, études et héritage parental. Les opposés s'attirent : bande initiale plus haute pour les sexes opposés, gain ×1,2 à chaque discussion.

Trois décisions contre l'esclavage de la couche précédente. La garde d'aptitude : on ne part pas affamé, assoiffé ni épuisé, pas deux shifts à moins de seize heures, dans la fenêtre du métier, l'alité ne part pas. Le plafond de caisse relevé de 1,0 à 3,0 : le plafond de la couche foyers (l'argent du lendemain n'existe pas) étranglait les foyers de trois, deux virgule quatre de dépenses par jour pour une réserve d'un ; une société se juge à son plafond d'épargne. Le plateau de familiarité : la cohabitation ne fait pas l'amour, elle fait la familiarité (gain plafonné à 0,55) ; seules les discussions rapprochent au-delà, sinon un an de vie commune sature toute paire et tout le quartier finit amant de tout le monde.

Refus : contagion, traumatismes, naissances, sexe sans effet mécanique. Les maladies sont nommées parce que chaque nom a son canal d'exposition mécanique. Limite assumée : la latence (des décennies réelles) est compressée dans l'année d'observation, un fumeur y développe son cancer en mois ; le rendu le dit et l'analyse le critique.

## Le code

```py
# corps.py — organes, vices, clinique et détresse : la santé profonde de l'îlot
# Composition des couches déjà construites : l'adressage (sous-graines), la
# ville (urbain), les besoins (stocks), les foyers (caisse, travail, toit).
# Mêmes 48 personnes, mêmes noms, mêmes maisonnées, même graine 1379 ; ce qui
# change part de la base :
#   CHAÎNE SOCIALE : constitution tirée -> métier des parents -> milieu social
#   -> éducation % gène % charisme -> niveau d'étude (le diplôme supérieur
#   existe maintenant et ouvre la médecine) -> métier -> taux horaire ->
#   niveau de vie -> alimentation (la nourriture saine coûte plus cher).
#   L'esclavage de la couche précédente est démonté : on ne part pas travailler
#   affamé ni épuisé (garde d'aptitude), pas deux shifts rapprochés (16 h),
#   chaque métier a sa fenêtre horaire (la boîte de nuit ouvre la nuit, le
#   cabinet le jour).
#   CORPS À LA DWARDFORTRESS : le corps est une liste d'ORGANES avec des
#   tailles relatives ; la probabilité d'une maladie y est proportionnelle à
#   la taille de l'organe ET au type d'atteinte : l'exposition s'accumule par
#   canal (tabac -> poumons, alcool -> foie, âge -> coeur, os, peau, cerveau,
#   sédentarité -> coeur). Un fumeur finit presque certainement avec un cancer
#   du poumon : ce n'est pas écrit, c'est l'exposition qui monte chaque jour.
#   L'IMMUNITÉ (constitution, nuit >= 7 h, sport, nourriture saine, moins les
#   toxiques) freine le DÉVELOPPEMENT : gravité qui pousse, rémission quand
#   l'immunité domine une maladie jeune. La gravité 1.0 d'un organe vital tue :
#   la mort existe enfin, elle sort des organes, personne ne l'écrit.
#   ACCÈS AUX SOINS : financier (la séance coûte, on peut renoncer) et
#   géographique (le cabinet est dans le quartier voisin, on y marche). Chaque
#   serveur de lieu tient une PERMANENCE quotidienne qui couvre la fin de sa
#   fenêtre horaire (le cabinet ouvre l'après-midi, la boîte de nuit la nuit) ;
#   prioritaire sur le sommeil — on tient la boutique, on dort à la fermeture.
#   La GARDE reste en secours : un client devant un lieu fermé appelle le
#   serveur libre, pour un sprint court (2 h), pas un shift — un shift complet
#   armerait la règle des 16 h et tiendrait le lieu fermé le lendemain.
#   UNE SOCIÉTÉ QUI ÉPARGNE : le plafond de caisse de la couche foyers (1.0,
#   l'argent du lendemain n'existe pas) étranglait les foyers de trois (~2.4
#   de dépenses par jour, une nuit sans fenêtre de travail brûlait 0.8) : il
#   est relevé à 3.0, trois jours de vie en réserve. C'est la frontière entre
#   la société esclave et la société qui dort tranquille.
#   VICES ET VERTUS tirés du niveau de vie : tabac (acheté chez le tabagiste,
#   stock de jours), alcool (verres au débit, la boîte de nuit après 21 h),
#   jeu d'argent (paris clandestins dans la zone, l'entrepôt de la rue étroite
#   où règne le dealer) ; lecture, sport à la salle du gérant, nourriture saine
#   plus chère, nuit de sommeil complète. Chaque pratique paie quelqu'un :
#   l'argent des vices va aux vendeurs, celui des vertus au gérant de salle.
#   DÉTRESSE PSYCHIQUE : un stock par personne, alimenté par trois causes
#   distinctes (argent : caisse basse ; amour : liens faibles ou solitude ;
#   santé : maladies graves). Le seuil de crise déclenche une conséquence
#   DÉPENDANT DE LA CAUSE dominante : la misère va tout miser à la zone, le
#   chagrin va boire trois verres, l'angoisse de santé perd sa nuit (l'immunité
#   trinque). Les conséquences ne sont pas interchangeables.
#   MARCHÉ DE L'EMPLOI : lent mais constant, un tirage mensuel pondéré par le
#   charisme et les études, avec héritage (le métier du parent pèse).
#   ATTRACTION : les opposés s'attirent — les paires de sexes opposés partent
#   avec une sympathie initiale plus haute et gagnent plus à chaque discussion.
#   La COHABITATION NE FAIT PAS L'AMOUR, elle fait la familiarité : son gain
#   plafonne à 0.55 ; seules les discussions partagées rapprochent au-delà.
#   Sans ce plateau, un an de vie commune sature toute paire et tout le
#   quartier finit amant de tout le monde.
# Refus assumés (toujours) : contagion infectieuse, traumatismes,
# naissances, sexe sans effet mécanique. Les maladies sont nommées ici parce
# que chaque nom a son canal d'exposition mécanique ; la géographie des soins
# reste faible à l'échelle d'un quartier (des minutes de marche) : les vraies
# barrières sont l'argent et les heures d'ouverture.
# Moteur inchangé : pas de 10 min, pas de préemption ; les couches lentes
# (organes, immunité, marché) vivent au pas du jour, la détresse au tick.

from adressage import enfant, tirage
from besoins import BESOINS, VERBES, PARAM, heure
from urbain import plan_ville, etage, nom_de_code, G_VILLE
from foyers import (foyers, TICK, COUT, BAS_ARGENT, PLAFOND, SHIFT, V_MARCHE,
                    ART, V_CONJ, BESOIN_DU_VERBE, ev, draine, duree_transaction,
                    debut, centre)
import math

DUREE_P = 24.0 * 365.0                     # un an d'observation
ETUDES = ["aucune", "primaire", "apprentissage", "secondaire", "supérieure"]

# ------------------------------------------------------------------ [RECETTE]
# Métiers : lieu (type), niveau d'étude minimum, taux horaire, fenêtre de
# départ (h0, h1), libellé. Le niveau de vie est le taux rapporté au médecin.
METIERS = {
    "medecin":         {"type": "cabinet", "requis": 4, "taux": 0.30,
                        "fenetre": (5.0, 21.0), "lib": "cabinet médical"},
    "gerant de salle": {"type": "salle", "requis": 2, "taux": 0.18,
                        "fenetre": (7.0, 22.0), "lib": "salle de sport"},
    "commercant":      {"type": "commerce", "requis": 1, "taux": 0.16,
                        "fenetre": (5.0, 21.0), "lib": "commerce"},
    "artisan":         {"type": "atelier", "requis": 2, "taux": 0.16,
                        "fenetre": (6.0, 20.0), "lib": "atelier"},
    "debitant":        {"type": "debit", "requis": 1, "taux": 0.16,
                        "fenetre": (11.0, 23.0), "lib": "débit de spiritueux"},
    "gerant de boite": {"type": "boite", "requis": 2, "taux": 0.17,
                        "fenetre": (21.0, 5.0), "lib": "boîte de nuit"},
    "tabagiste":       {"type": "tabac", "requis": 1, "taux": 0.15,
                        "fenetre": (7.0, 20.0), "lib": "tabac"},
    "maraicher":       {"type": "etal", "requis": 1, "taux": 0.14,
                        "fenetre": (5.0, 19.0), "lib": "étal du marché"},
    "magasinier":      {"type": "entrepot", "requis": 0, "taux": 0.15,
                        "fenetre": (5.0, 21.0), "lib": "entrepôt"},
    "dealer":          {"type": "zone", "requis": 0, "taux": 0.20,
                        "fenetre": (20.0, 6.0), "lib": "zone"},
}
# qui sert quel lieu (le client exige un employé en poste)
VENUE_SERVEURS = {"cabinet": ("medecin",), "debit": ("debitant",),
                  "boite": ("gerant de boite",), "tabac": ("tabagiste",),
                  "salle": ("gerant de salle",), "etal": ("maraicher",),
                  "zone": ("dealer",)}
SERVEURS = {m for ms in VENUE_SERVEURS.values() for m in ms}
# distribution des métiers de la génération des parents (sur 90)
PARENTS_POND = {"artisan": 20, "magasinier": 20, "commercant": 15,
               "maraicher": 10, "debitant": 6, "tabagiste": 5, "medecin": 5,
               "gerant de salle": 3, "gerant de boite": 3, "dealer": 3}

# Organes : (nom, taille relative de masse, maladie, vital, résistance à
# l'immunité). Vital : la gravité 1.0 tue. Résistance : 0.25 = l'immunité
# aide peu (cancer), 1.0 = elle guérit (ulcère).
ORGANES = [
    ("peau",     0.150, "carcinome cutané",     False, 0.50),
    ("sang",     0.070, "anémie chronique",     False, 0.90),
    ("os",       0.140, "arthrose",             False, 0.80),
    ("foie",     0.025, "cirrhose",             True,  0.60),
    ("estomac",  0.020, "ulcère",               False, 1.00),
    ("cerveau",  0.020, "démence",              True,  0.15),
    ("poumons",  0.020, "cancer du poumon",     True,  0.25),
    ("reins",    0.005, "insuffisance rénale",  True,  0.50),
    ("coeur",    0.005, "insuffisance cardiaque", True, 0.30),
]
SOMME_TAILLES = sum(o[1] for o in ORGANES)

# santé : probabilité d'apparition par jour, exposition, développement
FOND        = 0.00045   # base quotidienne de maladie, pondérée par la taille
K_EXPO      = 0.05      # poids de l'exposition cumulée dans le taux
TABAC_EXPO  = 0.020     # exposition des poumons par jour de tabac fumé
ALCOOL_EXPO = 0.0025    # exposition du foie par verre
SAN_POUSSE  = 0.0035    # gravité gagnée par jour, hors modulateurs
SAN_EXPO_PO = 0.0025    # gravité supplémentaire par unité d'exposition
SEUIL_SOUFFRE = 0.50    # au-delà, on souffre (journal, une fois)
SEUIL_ALITE   = 0.75   # au-delà, alité : plus d'astreinte
SEUIL_CONSULT = 0.35   # au-delà, on veut consulter
DELAI_CONSULT = 168.0  # au plus une consultation par semaine
TARIF_SOIN  = 0.25      # le prix de la séance

# vices et vertus (prix, durées)
PRIX = {"boire": 0.10, "parier": 0.08, "gros pari": 0.20, "sport": 0.08,
        "tabac": 0.12}
DUREE_PLACE = {"consulter": 2.0, "boire": 0.75, "parier": 0.75, "sport": 1.25,
               "tabac": 0.5}
GAIN_PARI = 3.5         # un pari gagné rapporte 3.5 fois la mise
P_GAIN    = 0.28        # probabilité de gagner (marge de la maison)
TABAC_JOURS = 5         # un paquet dure cinq jours
P_SAIN = 1.4            # la nourriture saine coûte 40 % de plus

# détresse psychique
DET_DECAY = 0.0002      # dégonflement par heure
DET_ARGENT = 0.0012      # caisse sous le seuil
DET_AMOUR = 0.0006       # liens faibles (pairs qui se supportent)
DET_SOLITUDE = 0.0003    # vivre seul
DET_SANTE = 0.0015       # maladie grave (gravité > 0.5)
SEUIL_CRISE = 0.75
FIN_CRISE = 0.40
SEUIL_FAMILIER = 0.55   # plafond de la sympathie de cohabitation

# marché de l'emploi
M_ARRET = 30             # un tirage par mois
SALAIRES_SERVICE = ("commercant", "debitant", "tabagiste")

# la déseclavagisation : l'astreinte est ANTICIPÉE (on part bien avant que
# la caisse ne soit vide, donc en état de partir), et il reste un départ de
# détresse : si la caisse ne nourrit plus, on part le ventre creux.
SEUIL_ASTREINTE = 0.75
# Le plafond de caisse de la couche foyers (1.0, l'argent du lendemain n'exis
# te pas) étranglait les foyers de trois : ~2.4 de dépenses par jour pour un
# plafond de 1.0, et une nuit sans fenêtre horaire de travail brûlait 0.8.
# Décision assumée, documentée : cette couche relève le plafond. Une caisse
# qui peut épargner trois jours de vie, c'est exactement la frontière entre
# la société esclave et la société qui dort tranquille. Le niveau de vie et
# les sujets de conversation gardent l'ancienne échelle (saturés à 1.0).
CAISSE_MAX = 3.0
# la garde : le serveur libre part servir le client qui attend, pour un
# sprint court, pas un shift complet (sinon la règle des 16 h verrouille
# l'ouverture du lendemain, et le lieu ne vit que d'appels nocturnes)
GARDE_H = 2.0

# ------------------------------------------------------------- lieux nouveaux
def new_lieux(il, lieux):
    """Les lieux de service de la nouvelle économie : cabinet (le plus proche
    commerce HORS de l'îlot, la médecine est dans le quartier voisin), débit,
    tabac, salle, boîte et étal (les cinq commerces les plus proches, distincts
    du cabinet), zone (l'entrepôt de la rue la plus proche : ruelle étroite,
    la délinquance y règne, recette assumée)."""
    x0, y0, l, h = il["rect"]
    c = (x0 + l / 2.0, y0 + h / 2.0)
    def d2(L):
        return (L["centre"][0] - c[0]) ** 2 + (L["centre"][1] - c[1]) ** 2
    coms = sorted(lieux["commerce"], key=lambda L: (d2(L), L["adresse"]))
    dehors = [L for L in coms if L["bat"] not in il["bats"]]
    cabinet = dehors[0] if dehors else coms[0]
    cinq = [L for L in coms if L is not cabinet]
    cinq = [cinq[k % len(cinq)] for k in range(5)]
    ents = sorted(lieux["entrepot"], key=lambda L: (d2(L), L["adresse"]))
    rues_ = [L for L in ents if L["adresse"].split(" ")[0] == "rue"]
    zone = (rues_ or ents)[0]
    out = {"cabinet": cabinet, "debit": cinq[0], "tabac": cinq[1],
           "salle": cinq[2], "boite": cinq[3], "etal": cinq[4], "zone": zone}
    for k, L in out.items():
        L["type"] = k
        L["lib"] = METIERS[[m for m, v in METIERS.items()
                            if v["type"] == k][0]]["lib"]
    return out

# ------------------------------------------------------------- chaîne sociale
def nv_de(metier):
    """Le niveau de vie d'un métier : son taux rapporté au médecin."""
    return METIERS[metier]["taux"] / 0.30

def tirer_parent(g_p):
    """Le métier du parent, tiré de la distribution sociale de la ville."""
    tot = sum(PARENTS_POND.values())
    r = tirage(g_p, ["parent", "metier"]) * tot
    for m in sorted(PARENTS_POND):
        if r < PARENTS_POND[m]:
            return m
        r -= PARENTS_POND[m]
    return sorted(PARENTS_POND)[-1]

def lieu_de(metier, f, lieux, venues):
    """Adresse et trajet du lieu de travail : le lieu du métier, le plus proche
    du foyer (à vol d'oiseau, 4 km/h), départage par adresse."""
    typ = METIERS[metier]["type"]
    cx, cy = f["centre"]
    if typ in venues:
        L = venues[typ]
        return L["adresse"], math.sqrt((L["centre"][0] - cx) ** 2
                                        + (L["centre"][1] - cy) ** 2) / V_MARCHE
    d2, _, L = min(((L["centre"][0] - cx) ** 2 + (L["centre"][1] - cy) ** 2,
                    L["adresse"], L) for L in lieux[typ])
    return L["adresse"], math.sqrt(d2) / V_MARCHE

def habiller(fs, il, lieux, venues):
    """Habille les 48 personnes de la chaîne complète : parents, milieu,
    éducation, études, métier (les postes de service pourvus par aptitude),
    constitution, composés (intelligence, charisme, physique), pratiques
    (vices et vertus, probabilités conditionnées au niveau de vie), organes,
    détresse, paires (les opposés s'attirent). Identité continue : âge, sexe,
    narcissisme, jalousie, gènes tirés des MÊMES sous-graines que la couche
    précédente ; seuls métier, études et habits changent de cause."""
    pers, k = [], 0
    for f in fs:
        g_f = enfant(G_VILLE, ["cercle", "foyer", f["i"]])
        f["centre"] = centre(f["bat"])
        f["d_venues"] = {}
        for typ, L in venues.items():
            f["d_venues"][typ] = math.sqrt(
                (L["centre"][0] - f["centre"][0]) ** 2
                + (L["centre"][1] - f["centre"][1]) ** 2) / V_MARCHE
        for p in f["membres"]:
            p["k"] = k
            k += 1
            g_p = enfant(g_f, ["membre", p["i"]])
            p["g"] = g_p
            # identité (mêmes clés que la couche précédente)
            p["age"] = 18 + int(tirage(g_p, ["age"]) * 57)
            p["sexe"] = "F" if tirage(g_p, ["sexe"]) < 0.5 else "H"
            p["narcissisme"] = tirage(g_p, ["personnalite", "narcissisme"])
            p["jaloux0"] = tirage(g_p, ["caractere", "jalousie"])
            g_int = tirage(g_p, ["gene", "intel"])
            g_san = tirage(g_p, ["gene", "sante"])
            g_cha = tirage(g_p, ["gene", "charisme"])
            g_phy = tirage(g_p, ["gene", "physique"])
            p["education"] = tirage(g_p, ["education"])
            # chaîne sociale : parents -> milieu -> éducation -> études
            p["parent"] = tirer_parent(g_p)
            p["milieu"] = nv_de(p["parent"])
            chance = (0.35 * p["education"] + 0.30 * p["milieu"]
                      + 0.20 * g_int + 0.15 * g_cha)
            p["etudes"] = max(0, min(4, int(chance * 4.2)))
            p["constitution"] = tirage(g_p, ["constitution"])
            pers.append(p)
    # les postes de service : pourvus par aptitude (études, gènes, héritage)
    speciaux = [("medecin", 2), ("gerant de salle", 1), ("gerant de boite", 1),
                ("debitant", 1), ("tabagiste", 1), ("maraicher", 2),
                ("dealer", 2)]
    pris = {}
    for metier, nb in speciaux:
        fit = sorted(pers, key=lambda q: (
            -(q["etudes"] / 4.0 + tirage(q["g"], ["gene", "intel"])
              + tirage(q["g"], ["gene", "charisme"])
              + (0.8 if q["parent"] == metier else 0.0)), q["k"]))
        for q in fit:
            if nb <= 0:
                break
            if q["k"] in pris:
                continue
            pris[q["k"]] = metier
            nb -= 1
    for q in pers:
        if q["k"] in pris:
            q["metier"] = pris[q["k"]]
            requis = METIERS[q["metier"]]["requis"]
            if q["etudes"] < requis:          # la société forme ses soignants
                q["etudes"] = requis
            continue
        base = ["artisan", "commercant", "magasinier"]
        ws = []
        for m in base:
            w = 1.0
            if q["etudes"] < METIERS[m]["requis"]:
                w *= 0.15
            if m == "commercant":
                w *= 0.3 + 0.7 * tirage(q["g"], ["gene", "charisme"])
            if q["parent"] == m:
                w *= 1.8
            ws.append(w)
        r = tirage(q["g"], ["metier2"]) * sum(ws)
        q["metier"] = base[-1]
        for m, w in zip(base, ws):
            if r < w:
                q["metier"] = m
                break
            r -= w
    # composés, pratiques, organes, détresse, paires
    for f in fs:
        for p in f["membres"]:
            p["taux"] = METIERS[p["metier"]]["taux"]
            p["fenetre"] = METIERS[p["metier"]]["fenetre"]
            p["lieu"], p["t_traj"] = lieu_de(p["metier"], f, lieux, venues)
            p["nv"] = p["taux"] / 0.30
            p["g_int"] = tirage(p["g"], ["gene", "intel"])
            p["g_cha"] = tirage(p["g"], ["gene", "charisme"])
            g_phy = tirage(p["g"], ["gene", "physique"])
            age_n = (p["age"] - 18) / 57.0
            p["intelligence"] = (0.45 * p["g_int"] + 0.30 * p["milieu"]
                                  + 0.20 * (p["etudes"] / 4.0))
            p["physique"] = (0.60 * g_phy + 0.30 * (1.0 - age_n)
                             + 0.10 * p["milieu"])
            habits = tirage(p["g"], ["habits"]) * (0.5 + 0.5 * p["nv"])
            p["charisme"] = (0.40 * p["g_cha"] + 0.35 * p["physique"]
                             + 0.25 * habits)
            # pratiques : les vices et vertus suivent le niveau de vie
            nv = p["nv"]
            p["tabac"] = tirage(p["g"], ["pratique", "tabac"]) < 0.45 - 0.25 * nv
            p["alcool"] = tirage(p["g"], ["pratique", "alcool"]) < 0.30
            p["jeu"] = tirage(p["g"], ["pratique", "jeu"]) < 0.15
            p["lecture"] = tirage(p["g"], ["pratique", "lecture"]) < 0.10 + 0.35 * nv
            p["sport"] = tirage(p["g"], ["pratique", "sport"]) < 0.10 + 0.30 * nv
            p["saine"] = tirage(p["g"], ["pratique", "saine"]) < 0.15 + 0.45 * nv
            # organes et santé
            p["expo"] = {o[0]: 0.0 for o in ORGANES}
            p["maladies"] = []
            p["immunite"] = 0.5
            p["sante"] = 1.0
            p["alite"] = False
            p["alite_dit"] = False
            p["decede"] = False
            p["nmaladie"] = 0
            p["nconsult"] = 0
            p["nferme"] = 0
            p["nrenonce"] = 0
            p["t_dern_consult"] = -999.0
            # vices : stocks et compteurs
            p["tabac_jours"] = 3 if p["tabac"] else 0
            p["clopes_jour"] = 0
            p["t_dern_clope"] = -99.0
            p["verres"] = 0
            p["t_dern_entrain"] = -999.0
            p["binge"] = 0
            p["insomnie"] = False
            p["h_sommeil_jour"] = 0.0
            p["fin_dernier_shift"] = -999.0
            p["t_dern_perm"] = -999.0
            for v in ("visite", "fumer", "lire"):
                p["compteur"][v] = 0
            # détresse
            p["detresse"] = 0.10 + 0.20 * tirage(p["g"], ["detresse0"])
            p["causes"] = {"argent": 0.0, "amour": 0.0, "sante": 0.0}
            p["crise"] = False
            p["crise_argent"] = False
            p["crise_amour"] = False
            p["n_crises"] = 0
            p["paris_ruineux"] = 0
            p["cuites"] = 0
            p["insomnies"] = 0
            # social (mécanique de la couche précédente, copiée)
            p["jalousie"] = 0.15 * p["jaloux0"]
            p["nrumine"] = 0
            p["nrejet"] = 0
            p["mes_sujets"] = {}
            p["envies"] = {}
        # paires : les opposés s'attirent (bande initiale plus haute)
        f["paires"] = {}
        ms = f["membres"]
        for i in range(len(ms)):
            for j in range(i + 1, len(ms)):
                g_pair = enfant(enfant(G_VILLE, ["cercle", "foyer", f["i"]]),
                               ["paire", i, j])
                hetero = ms[i]["sexe"] != ms[j]["sexe"]
                base = 0.45 + 0.30 * tirage(g_pair, ["symp0"]) if hetero \
                    else 0.30 + 0.25 * tirage(g_pair, ["symp0"])
                f["paires"][(i, j)] = {"symp": base, "hetero": hetero}
    return pers

def foyers_de(fs):
    return {id(p): f for f in fs for p in f["membres"]}

SUJETS = ["parle de lui", "parle des voisins", "parle du métier",
          "parle de sa santé", "parle d'argent",
          "parle de la pluie et du temps"]
SUJET_MULT = {"parle de lui": 0.5, "parle des voisins": 1.1,
              "parle du métier": 1.0, "parle de sa santé": 0.8,
              "parle d'argent": 0.7, "parle de la pluie et du temps": 1.0}
E_TIQUETTES = [(0.70, "amants"), (0.50, "amis"), (0.30, "se supportent"),
               (0.00, "brouillés")]

def etiquette(s):
    for seuil, nom in E_TIQUETTES:
        if s >= seuil:
            return nom
    return E_TIQUETTES[-1][1]

def paire(f, p, q):
    i, j = sorted((p["i"], q["i"]))
    return f["paires"][(i, j)]

def symp(f, p, q):
    return paire(f, p, q)["symp"]

def compat(p, q):
    return max(0.0, 1.0 - 0.5 * abs(p["intelligence"] - q["intelligence"])
               - 0.3 * abs(p["etudes"] - q["etudes"]) / 4.0
               - 0.2 * abs(p["age"] - q["age"]) / 57.0)

def choisir_sujet(p, f):
    w = [0.5 + 1.5 * p["narcissisme"],
         0.5 + 1.2 * p["jaloux0"],
         0.5 + 1.4 * p["intelligence"],
         0.3 + 1.5 * (1.0 - p["sante"]),
         0.3 + 1.5 * (1.0 - min(f["argent"], PLAFOND) / PLAFOND),
         1.0]
    r = tirage(p["g"], ["sujet", p["compteur"]["discuter"]]) * sum(w)
    for s, x in zip(SUJETS, w):
        if r < x:
            return s
        r -= x
    return SUJETS[-1]

# ------------------------------------------------------- garde et astreintes
def dans_fenetre(fen, t):
    h0, h1 = fen
    h = t % 24.0
    if h0 <= h1:
        return h0 <= h < h1
    return h >= h0 or h < h1

def prix_repas(p):
    return COUT["manger"] * (P_SAIN if p["saine"] else 1.0)

def apte(p, t):
    """La déseclavagisation : on ne part pas travailler affamé, assoiffé ni
    épuisé ; pas deux shifts à moins de 16 h d'intervalle ; dans la fenêtre
    horaire du métier ; pas alité."""
    if p["alite"] or p["decede"]:
        return False
    if p["stocks"]["faim"] < 0.45 or p["stocks"]["soif"] < 0.30 \
            or p["stocks"]["sommeil"] < 0.45:
        return False
    if t - p["fin_dernier_shift"] < 16.0:
        return False
    return dans_fenetre(p["fenetre"], t)

def depart(q, f, t, cause):
    # la garde est un sprint court : servir le client qui frappe, rentrer.
    # Un shift complet armerait la règle des 16 h et empêcherait l'ouverture
    # du lendemain — c'est exactement la boucle qui tenait le débit fermé.
    d = GARDE_H if cause == "garde" else SHIFT
    debut(q, t, "travail", 2 * q["t_traj"] + d)
    q["action"]["shift_h"] = d
    if cause == "garde":
        ev(q, t, "appelé au poste : on frappe à la porte (%s, %.0f h)"
           % (METIERS[q["metier"]]["lib"], d))
    elif cause == "permanence":
        ev(q, t, "ouvre : %s du %s, la journée commence (%d h)"
           % (METIERS[q["metier"]]["lib"], q["lieu"], SHIFT))
    else:
        ev(q, t, "part travailler : %s du %s (%d m à pied, shift de %d h)"
           % (q["metier"], q["lieu"], round(q["t_traj"] * V_MARCHE), SHIFT))

# ------------------------------------------------------------- déclenchements
def declenche(p, f, b, t0):
    """Le besoin b passe sous son seuil : le membre agit. Le social choisit
    son partenaire, tire un sujet, paie la sympathie (les opposés gagnent
    plus), réveille la jalousie des tiers."""
    verbe = VERBES[b]
    p["famine"] = False
    if b == "social":
        libres = [q for q in f["membres"]
                  if q is not p and not q["decede"] and q["action"] is None]
        if libres:
            part = max(libres, key=lambda q: (symp(f, p, q), -q["i"]))
            su = choisir_sujet(p, f)
            p["mes_sujets"][su] = p["mes_sujets"].get(su, 0) + 1
            sej = f["sejour"]
            ev(p, t0, "discute avec %s : %s, dans %s (%.1f m2)"
               % (part["nom"], su, ART.get(sej["nom"], "la pièce principale"),
                  sej["aire"]))
            ev(part, t0, "discute avec %s : écoute %s, dans %s (%.1f m2)"
               % (p["nom"], su, ART.get(sej["nom"], "la pièce principale"),
                  sej["aire"]))
            debut(part, t0, "discuter", duree_transaction(part, "social"))
            p["npartage"] += 1
            part["npartage"] += 1
            mult = SUJET_MULT[su] * (0.7 + 0.6 * (p["charisme"]
                                                  + part["charisme"]) / 2.0)
            pa = paire(f, p, part)
            gain = SYMP_GAIN * compat(p, part) * mult
            if pa["hetero"]:
                gain *= 1.2          # les opposés s'attirent
            pa["symp"] = min(1.0, pa["symp"] + gain)
            for q in f["membres"]:
                if q is p or q is part or q["decede"]:
                    continue
                if q["action"] is None:
                    q["jalousie"] += JAL_REJET * q["jaloux0"]
                    q["nrejet"] += 1
                    ev(q, t0, "écarté de la discussion, sur le pas de la "
                       "porte (%s a préféré %s) ; jalousie %.2f"
                       % (p["nom"], part["nom"], q["jalousie"]))
                elif q["action"]["verbe"] != "dort" and \
                        q["action"]["verbe"] != "dormir":
                    q["jalousie"] += JAL_RUMINE * q["jaloux0"]
                    q["nrumine"] += 1
                    vq = q["action"]["verbe"]
                    conj = {"travail": "travaille",
                            "discuter": "discute"}.get(vq, V_CONJ.get(vq, vq))
                    ev(q, t0, "%s pendant que %s et %s discutent ; "
                       "jalousie %.2f" % (conj, p["nom"], part["nom"],
                                          q["jalousie"]))
        else:
            ev(p, t0, "discute seul, sur le pas de la porte")
            p["nsolo"] += 1
    elif b == "sommeil":
        ch = p["chambre"]
        ev(p, t0, "dort, dans %s (%.1f m2)"
           % (ART.get(ch["nom"], "la pièce principale"), ch["aire"]))
    else:
        cu = f["cuisine"]
        ev(p, t0, V_CONJ[verbe] + ", dans %s (%.1f m2)"
           % (ART.get(cu["nom"], "la pièce principale"), cu["aire"]))
    debut(p, t0, verbe, duree_transaction(p, b))

def envies(p, f, t0):
    """En veille, aucun besoin pressant : les vices et vertus du jour se
    déclenchent selon leurs fenêtres horaires et leurs conditions d'argent."""
    e = p["envies"]
    h = t0 % 24.0
    # la santé commande : consulter avant tout vice
    for m in p["maladies"]:
        if m["gravite"] >= SEUIL_CONSULT and t0 - p["t_dern_consult"] \
                >= DELAI_CONSULT and not m["renonce"]:
            if f["argent"] >= TARIF_SOIN - 1e-12:
                debut_visite(p, f, t0, "consulter", "cabinet")
                p["t_dern_consult"] = t0
                return
            m["renonce"] = True
            p["nrenonce"] += 1
            p["detresse"] = min(1.0, p["detresse"] + 0.03)
            ev(p, t0, "renonce à consulter : la séance coûte %.2f, la caisse "
               "n'a pas de quoi" % TARIF_SOIN)
            return
    # crise différée : la misère va tout miser
    if p["crise_argent"] and 10.0 <= h < 23.0 and f["argent"] >= PRIX["gros pari"]:
        p["crise_argent"] = False
        p["paris_ruineux"] += 1
        p["detresse"] = max(0.0, p["detresse"] - 0.12)
        ev(p, t0, "crise d'argent : part tout miser à la zone")
        debut_visite(p, f, t0, "parier", "zone", gros=True)
        return
    # crise différée : le chagrin va boire trois verres
    if p["crise_amour"] and 12.0 <= h < 24.0:
        p["crise_amour"] = False
        if f["argent"] >= 3 * PRIX["boire"]:
            p["cuites"] += 1
            p["binge"] = 3
            p["detresse"] = max(0.0, p["detresse"] - 0.15)
            ev(p, t0, "crise de chagrin : va boire trois verres")
            debut_visite(p, f, t0, "boire", "debit" if h < 21.0 else "boite")
            return
        p["detresse"] = max(0.0, p["detresse"] - 0.05)
        ev(p, t0, "crise de chagrin : pas de quoi boire, pleure dans sa "
           "chambre")
        return
    # la cigarette : la plus fréquente, à la maison
    if p["tabac"] and e["clopes"] > 0 and p["tabac_jours"] > 0 \
            and t0 - p["t_dern_clope"] >= 1.5:
        debut(p, t0, "fumer", 0.15)
        p["compteur"]["fumer"] += 1
        ev(p, t0, "fume une cigarette, à la fenêtre")
        return
    # la journée des autres pratiques
    if p["tabac"] and p["tabac_jours"] <= 0 and e["achat"] and 12.0 <= h < 19.0:
        if f["argent"] >= PRIX["tabac"] - 1e-12:
            e["achat"] = False
            debut_visite(p, f, t0, "tabac", "tabac")
            return
    if e["verre"] and 18.0 <= h < 23.5 and f["argent"] >= PRIX["boire"] - 1e-12:
        e["verre"] = 0
        debut_visite(p, f, t0, "boire", "debit" if h < 21.0 else "boite")
        return
    if e["sport"] and 14.0 <= h < 19.5 and f["argent"] >= PRIX["sport"] - 1e-12:
        e["sport"] = 0
        debut_visite(p, f, t0, "sport", "salle")
        return
    if e["pari"] and 20.0 <= h < 23.0 and f["argent"] >= PRIX["parier"] - 1e-12:
        e["pari"] = 0
        debut_visite(p, f, t0, "parier", "zone")
        return
    if e["lecture"] and 18.5 <= h < 23.0:
        e["lecture"] = 0
        debut(p, t0, "lire", 1.0)
        p["compteur"]["lire"] += 1
        ev(p, t0, "lit, dans sa chambre")
        return

def debut_visite(p, f, t0, quoi, vtype, gros=False):
    """Le membre part à un lieu de service : aller, temps sur place (attente
    puis transaction), retour. Le temps sur place est plus long chez le
    médecin (salle d'attente)."""
    tt = f["d_venues"][vtype]
    a = {"verbe": "visite", "quoi": quoi, "vtype": vtype, "gros": gros,
         "t0": t0, "duree": 2 * tt + DUREE_PLACE[quoi], "heures": 0.0,
         "servi": False, "serveur": None}
    p["action"] = a
    p["compteur"]["visite"] += 1
    L = VENUES[vtype]
    ev(p, t0, "va au %s du %s (%d m à pied)"
       % (METIERS_LIB[vtype], L["adresse"], round(tt * V_MARCHE)))

# ------------------------------------------------------------- passes du tick
def apte_perm(p, t):
    """L'aptitude de permanence : comme l'astreinte, mais la somnolence ne
    bloque pas — le serveur tient son ouverture, il dormira à la fermeture.
    Un commerçant résiste à la sieste pendant les heures d'affluence."""
    if p["alite"] or p["decede"]:
        return False
    if p["stocks"]["faim"] < 0.35 or p["stocks"]["soif"] < 0.25:
        return False
    if t - p["fin_dernier_shift"] < 16.0:
        return False
    return dans_fenetre(p["fenetre"], t)

def pas_veille(p, f, dt, t0):
    # la permanence d'abord : un serveur de lieu ouvre une fois par jour,
    # l'ouverture couvre la fin de sa fenêtre horaire (la demande du
    # quartier vient le soir). Priorité sur le sommeil : on tient la
    # boutique, la nuit viendra à la fermeture.
    if p["metier"] in SERVEURS and t0 - p["t_dern_perm"] >= 24.0:
        h0, h1 = p["fenetre"]
        h1 = h1 if h1 > h0 else h1 + 24.0
        debut_h = max(h0, h1 - SHIFT) % 24.0
        h = t0 % 24.0
        if (h >= debut_h or h < h0 - 1e-9) and apte_perm(p, t0):
            p["t_dern_perm"] = t0
            depart(p, f, t0, "permanence")
            return
    draine(p, dt, t0 + dt)
    for b in p["prio"]:
        if p["stocks"][b] > PARAM[b]["bas"]:
            continue
        verbe = VERBES[b]
        if b in ("faim", "soif"):
            prix = prix_repas(p) if b == "faim" else COUT["boire"]
            if f["argent"] < prix - 1e-12:
                if not p["famine"]:
                    p["famine"] = True
                    p["nfamine"] += 1
                    ev(p, t0, "famine : plus d'argent pour " + verbe)
                continue
        declenche(p, f, b, t0)
        return
    envies(p, f, t0)

def pas_simple(p, f, dt, t0):
    """Fumer et lire : des actions à la maison, sans stock de besoin, dont
    l'effet tombe à la fin (la cigarette apaise, la lecture aussi)."""
    a = p["action"]
    restant = a["duree"] - (t0 - a["t0"])
    occupe = min(dt, restant)
    draine(p, occupe, t0 + occupe)
    if restant <= dt + 1e-12:
        p["action"] = None
        if a["verbe"] == "fumer":
            p["t_dern_clope"] = t0 + occupe
            p["envies"]["clopes"] -= 1
            p["clopes_jour"] += 1
            p["detresse"] = max(0.0, p["detresse"] - 0.005)
        else:
            p["detresse"] = max(0.0, p["detresse"] - 0.02)
        draine(p, dt - occupe, t0 + dt)

def serveur_present(pers, a):
    for w in pers:
        if w is None or w["decede"] or w["metier"] not in \
                VENUE_SERVEURS[a["vtype"]]:
            continue
        if w["action"] is not None and w["action"]["verbe"] == "travail" \
                and w["lieu"] == VENUES[a["vtype"]]["adresse"]:
            return w
    return None

def pas_visite(p, f, dt, t0, pers):
    """Aller, être servi (ou attendre), revenir. Le paiement et l'effet
    tombent à la fin, seulement si un employé était en poste."""
    a = p["action"]
    tt = f["d_venues"][a["vtype"]]
    place_d = a["duree"] - 2 * tt
    e0, e1 = t0 - a["t0"], t0 - a["t0"] + dt
    def seg(x0, x1):
        return max(0.0, min(x1, e1) - max(x0, e0))
    d_aller = seg(0.0, tt)
    d_place = seg(tt, tt + place_d)
    d_retour = seg(tt + place_d, a["duree"])
    if d_aller > 0.0:
        draine(p, d_aller, t0 + dt)
    if d_place > 0.0 and not a["servi"]:
        w = serveur_present(pers, a)
        if w is not None:
            a["servi"] = True
            a["serveur"] = w
            if a["quoi"] == "consulter":
                ev(p, t0 + dt, "est reçu par le docteur %s" % w["nom"])
            elif a["quoi"] == "boire":
                ev(p, t0 + dt, "boit un verre servi par %s" % w["nom"])
            elif a["quoi"] == "parier":
                ev(p, t0 + dt, "parie avec %s" % w["nom"])
            elif a["quoi"] == "sport":
                ev(p, t0 + dt, "s'entraîne, %s surveille la salle" % w["nom"])
            else:
                ev(p, t0 + dt, "achète du tabac auprès de %s" % w["nom"])
    if d_place > 0.0:
        draine(p, d_place, t0 + dt)
    if d_retour > 0.0:
        draine(p, d_retour, t0 + dt)
    if e1 >= a["duree"] - 1e-12:
        p["action"] = None
        if a["servi"]:
            transaction(p, f, a, t0 + dt)
        else:
            p["nferme"] += 1
            p["detresse"] = min(1.0, p["detresse"] + 0.01)
            ev(p, t0 + dt, "repart : %s fermé, personne en poste"
               % VENUES_LIB[a["vtype"]])
        draine(p, max(0.0, e1 - a["duree"]), t0 + dt)

def transaction(p, f, a, t):
    """Le paiement et l'effet d'une visite servie : l'argent va du client au
    vendeur (sa caisse, plafonnée comme toutes les caisses)."""
    quoi = a["quoi"]
    w = a["serveur"]
    fw = FOYERS_DE[id(w)]
    if quoi == "consulter":
        f["argent"] = max(0.0, f["argent"] - TARIF_SOIN)
        fw["argent"] = min(CAISSE_MAX, fw["argent"] + TARIF_SOIN)
        p["nconsult"] += 1
        m = max(p["maladies"], key=lambda m: m["gravite"])
        m["soin_jusqu"] = t + 14.0 * 24.0
        if m["gravite"] < 0.30:
            m["gravite"] = 0.0
            ev(p, t, "suit le traitement : la maladie de %s régresse"
               % m["organe"])
        else:
            m["gravite"] *= 0.85
            ev(p, t, "suit le traitement pour %s" % m["nom"].lower())
        p["detresse"] = max(0.0, p["detresse"] - 0.04)
    elif quoi == "boire":
        n = p["binge"] if p["binge"] else 1
        p["binge"] = 0
        f["argent"] = max(0.0, f["argent"] - PRIX["boire"] * n)
        fw["argent"] = min(CAISSE_MAX, fw["argent"] + PRIX["boire"] * n)
        p["verres"] += n
        p["expo"]["foie"] += ALCOOL_EXPO * n
        p["detresse"] = max(0.0, p["detresse"] - 0.03 * n)
        ev(p, t, "boit %d verre(s) au comptoir, repart plus léger" % n)
    elif quoi == "parier":
        mise = PRIX["gros pari"] if a["gros"] else PRIX["parier"]
        f["argent"] = max(0.0, f["argent"] - mise)
        fw["argent"] = max(0.0, fw["argent"] + mise)
        if tirage(p["g"], ["pari", int(t * 10)]) < P_GAIN:
            gain = mise * GAIN_PARI
            fw["argent"] = max(0.0, fw["argent"] - gain)
            f["argent"] = min(CAISSE_MAX, f["argent"] + gain)
            p["detresse"] = max(0.0, p["detresse"] - 0.04)
            ev(p, t, "gagne son pari : %.2f dans la poche" % gain)
        else:
            p["detresse"] = min(1.0, p["detresse"] + 0.008)
            ev(p, t, "perd sa mise de %.2f" % mise)
    elif quoi == "sport":
        f["argent"] = max(0.0, f["argent"] - PRIX["sport"])
        fw["argent"] = min(CAISSE_MAX, fw["argent"] + PRIX["sport"])
        p["t_dern_entrain"] = t
        p["physique"] = min(1.0, p["physique"] + 0.01)
        p["detresse"] = max(0.0, p["detresse"] - 0.02)
        ev(p, t, "termine sa séance, la tête claire")
    else:                                   # tabac
        f["argent"] = max(0.0, f["argent"] - PRIX["tabac"])
        fw["argent"] = min(CAISSE_MAX, fw["argent"] + PRIX["tabac"])
        p["tabac_jours"] = TABAC_JOURS
        ev(p, t, "achète un paquet, rentrée rassurée")

def pas_travail(p, f, dt, t0):
    """Copie de la couche foyers, deux changements : le taux horaire est celu
    du métier, et le retour fixe la fin de dernier shift (garde des 16 h)."""
    a = p["action"]
    e0, e1 = t0 - a["t0"], t0 - a["t0"] + dt
    d_shift_h = a.get("shift_h", SHIFT)
    tt, fin_shift, total = p["t_traj"], p["t_traj"] + d_shift_h, \
        2 * p["t_traj"] + d_shift_h
    def seg(x0, x1):
        return max(0.0, min(x1, e1) - max(x0, e0))
    d_aller = seg(0.0, tt)
    d_shift = seg(tt, fin_shift)
    d_retour = seg(fin_shift, total)
    if d_aller > 0.0:
        draine(p, d_aller, t0 + dt)
    if d_shift > 0.0:
        for b in BESOINS:
            if b == "faim":
                continue
            s = p["stocks"][b]
            v = s - PARAM[b]["drain"] * d_shift
            if b == "soif":
                p["stocks"][b] = max(PARAM[b]["bas"], v)
            else:
                if v <= 0.0 < s:
                    ev(p, t0 + dt, "épuisement : " + b)
                p["stocks"][b] = max(0.0, v)
        s = p["stocks"]["faim"]
        v = s - PARAM["faim"]["drain"] * d_shift
        if v > PARAM["faim"]["bas"]:
            p["stocks"]["faim"] = v
        elif not a.get("dejeuner") and f["argent"] >= COUT["manger"] - 1e-12:
            a["dejeuner"] = True
            f["argent"] -= COUT["manger"]
            p["stocks"]["faim"] = PARAM["faim"]["bas"]
            ev(p, t0 + dt, "déjeune sur place, au travail")
        elif a.get("dejeuner"):
            p["stocks"]["faim"] = PARAM["faim"]["bas"]
        else:
            if not a.get("famine_travail"):
                a["famine_travail"] = True
                p["nfamine"] += 1
                ev(p, t0 + dt,
                   "famine au travail : plus d'argent pour déjeuner")
            if v <= 0.0 < s:
                ev(p, t0 + dt, "épuisement : faim")
            p["stocks"]["faim"] = max(0.0, v)
        f["argent"] = min(CAISSE_MAX, f["argent"] + p["taux"] * d_shift)
        p["heures"] += d_shift
        a["heures"] += d_shift
    if d_retour > 0.0:
        draine(p, d_retour, t0 + dt)
    if e1 >= total - 1e-12:
        ev(p, t0 + dt, "rentre du travail (%.1f h de shift) ; boit un grand "
           "verre d'eau" % a["heures"])
        p["stocks"]["soif"] = PARAM["soif"]["haut"]
        p["action"] = None
        p["fin_dernier_shift"] = t0 + dt
        if e1 > total + 1e-12:
            draine(p, e1 - total, t0 + dt)

def draine_sommeil(p, dt):
    """Pendant le sommeil, le métabolisme ralentit : faim et soif drainent
    à moitié vitesse, avec un plancher. On ne s'effondre pas endormi, on
    se réveille la gorge sèche (le réveil déclenchera le premier verre)."""
    for b in ("faim", "soif"):
        p["stocks"][b] = max(0.05, p["stocks"][b]
                             - PARAM[b]["drain"] * dt * 0.5)

def pas_action(p, f, dt, t0, pers):
    a = p["action"]
    if a["verbe"] == "travail":
        pas_travail(p, f, dt, t0)
        return
    if a["verbe"] in ("fumer", "lire"):
        pas_simple(p, f, dt, t0)
        return
    if a["verbe"] == "visite":
        pas_visite(p, f, dt, t0, pers)
        return
    b = BESOIN_DU_VERBE[a["verbe"]]
    restant = a["duree"] - (t0 - a["t0"])
    occupe = min(dt, restant)
    net = PARAM[b]["refill"] - PARAM[b]["drain"]
    if b == "sommeil" and p["insomnie"]:
        net *= 0.5                      # l'angoisse abîme la nuit
    p["stocks"][b] = min(PARAM[b]["haut"], p["stocks"][b] + net * occupe)
    if b == "sommeil":
        p["h_sommeil_jour"] += occupe
    if a["verbe"] == "dormir":
        draine_sommeil(p, occupe)
    else:
        draine(p, occupe, t0 + occupe, sauf=b)
    if restant <= dt + 1e-12:
        if a["verbe"] == "manger":
            f["argent"] = max(0.0, f["argent"] - prix_repas(p))
        elif a["verbe"] == "boire":
            f["argent"] = max(0.0, f["argent"] - COUT["boire"])
        elif a["verbe"] == "dormir":
            p["insomnie"] = False        # la nuit concernée est passée
        ev(p, t0 + occupe, "termine de " + a["verbe"])
        p["action"] = None
        draine(p, dt - occupe, t0 + dt)

# ------------------------------------------------------------- détresse
def pas_detresse(p, f, dt, t0):
    """La détresse est un stock lent à trois causes ; la crise (une par
    épisode) déclenche une conséquence dépendant de la cause dominante."""
    d = -DET_DECAY
    if f["argent"] < BAS_ARGENT:
        d += DET_ARGENT
        p["causes"]["argent"] += DET_ARGENT * dt
    coloc = [q for q in f["membres"] if q is not p and not q["decede"]]
    if coloc:
        s = sum(symp(f, p, q) for q in coloc) / len(coloc)
        if s < 0.45:
            d += DET_AMOUR
            p["causes"]["amour"] += DET_AMOUR * dt
    else:
        d += DET_SOLITUDE
        p["causes"]["amour"] += DET_SOLITUDE * dt
    gm = max([m["gravite"] for m in p["maladies"]] or [0.0])
    if gm > SEUIL_SOUFFRE:
        d += DET_SANTE
        p["causes"]["sante"] += DET_SANTE * dt
    p["detresse"] = min(1.0, max(0.0, p["detresse"] + d * dt))
    if p["detresse"] >= SEUIL_CRISE and not p["crise"]:
        p["crise"] = True
        p["n_crises"] += 1
        cause = sorted(p["causes"], key=lambda c: -p["causes"][c])[0]
        p["causes"] = {"argent": 0.0, "amour": 0.0, "sante": 0.0}
        if cause == "sante":
            p["insomnie"] = True
            p["insomnies"] += 1
            p["detresse"] = max(0.0, p["detresse"] - 0.10)
            ev(p, t0, "crise de détresse (santé) : angoisse, la nuit sera "
               "courte")
        elif cause == "argent":
            p["crise_argent"] = True
            ev(p, t0, "crise de détresse (argent) : la misère tord le "
               "poignet")
        else:
            p["crise_amour"] = True
            ev(p, t0, "crise de détresse (amour) : le chagrin déborde")
    if p["crise"] and p["detresse"] < FIN_CRISE:
        p["crise"] = False

# ------------------------------------------------------------- pas du jour
def journee(p, f, t0, jour, lieux, venues):
    """Une fois par jour : la couche lente. Sommeil d'hier -> immunité ;
    expositions qui s'accumulent ; tirage des maladies par organe ; puis
    développement, rémission, mort ; états (alité) ; envies du jour ; le
    marché de l'emploi une fois par mois."""
    nuit = p["h_sommeil_jour"]
    p["h_sommeil_jour"] = 0.0
    hier = p["clopes_jour"]
    p["clopes_jour"] = 0
    sportif = p["t_dern_entrain"] >= t0 - 7.0 * 24.0
    # immunité : la constitution, la nuit, les vertus, moins les toxiques
    p["immunite"] = min(1.0, max(0.0, 0.35 + 0.30 * p["constitution"]
                                  + (0.10 if nuit >= 7.0 else 0.0)
                                  + (0.08 if p["saine"] else 0.0)
                                  + (0.08 if sportif else 0.0)
                                  - (0.06 if p["tabac"] else 0.0)
                                  - (0.05 if p["alcool"] else 0.0)))
    # expositions : chaque canal d'atteinte accumule
    if p["tabac"]:
        p["tabac_jours"] = max(0, p["tabac_jours"] - 1)
        if hier >= 1:
            p["expo"]["poumons"] += TABAC_EXPO
    if p["age"] > 50:
        p["expo"]["os"] += 0.0008
        p["expo"]["peau"] += 0.0007
    if p["age"] > 60:
        p["expo"]["coeur"] += 0.0012 + (0.0002 if sportif else 0.0005)
    elif not sportif:
        p["expo"]["coeur"] += 0.0005
    if p["age"] > 65:
        p["expo"]["cerveau"] += 0.0006
    # apparitions : probabilité = taille de l'organe x (fond + exposition)
    frag = 1.35 - 0.70 * p["constitution"]
    for (o, taille, nom, vital, resist) in ORGANES:
        if any(m["organe"] == o for m in p["maladies"]):
            continue
        rate = (taille / SOMME_TAILLES) * (FOND + p["expo"][o] * K_EXPO) \
            * frag
        if tirage(p["g"], ["maladie", o, jour]) < rate:
            p["maladies"].append({"organe": o, "nom": nom, "vital": vital,
                                  "resist": resist, "gravite": 0.10,
                                  "t0": t0, "soin_jusqu": -1.0,
                                  "renonce": False, "souffre_dit": False})
            p["nmaladie"] += 1
            p["detresse"] = min(1.0, p["detresse"] + 0.10)
            ev(p, t0, "apprend sa maladie : %s (%s)" % (nom.lower(), o))
    # développement : la gravité pousse, l'immunité combat, la mort frappe
    for m in list(p["maladies"]):
        soin = 0.35 if t0 < m["soin_jusqu"] else 1.0
        pousse = ((SAN_POUSSE + SAN_EXPO_PO * p["expo"][m["organe"]])
                  * (1.25 - 0.70 * m["resist"] * p["immunite"]) * soin)
        g = m["gravite"] + pousse
        if p["immunite"] > m["gravite"] and m["gravite"] < 0.50:
            g -= 0.004 * p["immunite"] * m["resist"]
        m["gravite"] = max(0.0, min(0.9 if not m["vital"] else 1.0, g))
        if m["gravite"] <= 1e-4:
            p["maladies"].remove(m)
            ev(p, t0, "guérit de %s" % m["nom"].lower())
            continue
        if m["gravite"] >= 1.0 and m["vital"]:
            p["decede"] = True
            p["action"] = None
            p["sante"] = 0.0
            ev(p, t0, "meurt de %s (%s en échec)" % (m["nom"].lower(),
                                                     m["organe"]))
            return
        if m["gravite"] > SEUIL_SOUFFRE and not m["souffre_dit"]:
            m["souffre_dit"] = True
            ev(p, t0, "souffre de %s" % m["nom"].lower())
    gm = max([m["gravite"] for m in p["maladies"]] or [0.0])
    p["sante"] = 1.0 - gm
    p["alite"] = gm > SEUIL_ALITE
    if p["alite"] and not p["alite_dit"]:
        p["alite_dit"] = True
        ev(p, t0, "s'alite : plus la force de partir travailler")
    if not p["alite"]:
        p["alite_dit"] = False
    # envies du jour
    g = p["g"]
    p["envies"] = {
        "clopes": 5 if p["tabac"] else 0,
        "verre": 1 if p["alcool"] else 0,
        "pari": 1 if p["jeu"] and tirage(g, ["envie", "pari", jour]) < 0.5
            else 0,
        "sport": 1 if p["sport"] and tirage(g, ["envie", "sport", jour]) < 0.45
            else 0,
        "lecture": 1 if p["lecture"]
            and tirage(g, ["envie", "lecture", jour]) < 0.7 else 0,
        "achat": 1 if p["tabac"] else 0,
    }
    # marché de l'emploi : lent mais constant, un tirage par mois
    if jour > 0 and jour % M_ARRET == 0:
        marche(p, t0, jour, lieux, venues)

def marche(p, t0, jour, lieux, venues):
    """Le marché de l'emploi : chacun peut rouler une fois par mois, plus
    s'il est charmant et diplômé ; le métier du parent pèse ; le médecin
    exige le supérieur, la zone n'ouvre qu'aux peu diplômés."""
    pr = 0.012 + 0.02 * p["charisme"] + 0.015 * (p["etudes"] / 4.0)
    if tirage(p["g"], ["marche", jour]) >= pr:
        return
    cands = [m for m in sorted(METIERS) if m != p["metier"]
             and p["etudes"] >= METIERS[m]["requis"]
             and (m != "medecin" or p["etudes"] >= 4)
             and (m != "dealer" or p["etudes"] <= 1)]
    if not cands:
        return
    ws = []
    for m in cands:
        w = METIERS[m]["taux"]
        if p["parent"] == m:
            w *= 1.8
        if m in SALAIRES_SERVICE:
            w *= 1.0 + 0.5 * p["g_cha"]
        ws.append(w)
    r = tirage(p["g"], ["marche", jour, "choix"]) * sum(ws)
    nouveau = cands[-1]
    for m, w in zip(cands, ws):
        if r < w:
            nouveau = m
            break
        r -= w
    ancien = p["metier"]
    p["metier"] = nouveau
    p["taux"] = METIERS[nouveau]["taux"]
    p["fenetre"] = METIERS[nouveau]["fenetre"]
    p["lieu"], p["t_traj"] = lieu_de(nouveau, FOYERS_DE[id(p)], lieux, venues)
    p["nv"] = p["taux"] / 0.30
    ev(p, t0, "roule : quitte le métier de %s, devient %s" % (ancien, nouveau))

# ------------------------------------------------------------- passe du foyer
def pas_paires(f, dt):
    """La sympathie des paires. La cohabitation ne fait pas l'amour, elle
    fait la familiarité : son gain plafonne à SEUIL_FAMILIER. Seules les
    discussions partagées (le canal actif, avec ses sujets et sa
    compatibilité) rapprochent au-delà. Sans ce plateau, un an de
    cohabitation sature n'importe quelle paire à 1.0 et tout le quartier
    finit amant de tout le monde."""
    for (i, j), pa in f["paires"].items():
        ms = f["membres"]
        if ms[i]["decede"] or ms[j]["decede"]:
            continue
        if ms[i]["action"] is None and ms[j]["action"] is None:
            if pa["symp"] < SEUIL_FAMILIER:
                pa["symp"] = min(SEUIL_FAMILIER,
                                 pa["symp"] + SYMP_COHAB * dt)
        else:
            pa["symp"] = max(0.0, pa["symp"] - SYMP_ABSENCE * dt)
    for p in f["membres"]:
        if not p["decede"]:
            p["jalousie"] = max(0.0, p["jalousie"] - JAL_DECAY * dt)

def pas_foyer(f, dt, t0, pers):
    for p in f["membres"]:
        if p["decede"]:
            continue
        if p["action"] is not None:
            pas_action(p, f, dt, t0, pers)
        else:
            pas_veille(p, f, dt, t0)
    for p in f["membres"]:
        if not p["decede"]:
            pas_detresse(p, f, dt, t0)
    # astreinte de la caisse : partir, mais seulement en état. Le seuil
    # monte avec la bouche à nourrir : un foyer de trois brûle ~2.4 par jour,
    # il doit reconstituer sa réserve bien avant le solo.
    vivants = sum(1 for q in f["membres"] if not q["decede"])
    seuil = min(CAISSE_MAX - 0.6, SEUIL_ASTREINTE + 0.55 * (vivants - 1))
    if f["argent"] <= seuil:
        cands = [q for q in f["membres"]
                 if not q["decede"] and q["action"] is None and apte(q, t0)]
        if cands:
            q = max(cands, key=lambda q: (q["stocks"]["sommeil"], -q["i"]))
            depart(q, f, t0, "caisse")
        elif f["argent"] < COUT["manger"] - 1e-12 and any(
                not q["decede"] and q["stocks"]["faim"] < PARAM["faim"]["bas"]
                for q in f["membres"]):
            # la caisse ne nourrit plus : le membre libre le plus reposé part
            # quand même, le ventre creux — l'alternative est la famine
            # collective, ce n'est pas un monde d'esclaves mais un monde qui
            # a faim
            cands2 = [q for q in f["membres"]
                      if not q["decede"] and q["action"] is None
                      and not q["alite"] and t0 - q["fin_dernier_shift"] >= 16.0
                      and dans_fenetre(q["fenetre"], t0)]
            if cands2:
                q = max(cands2,
                        key=lambda q: (q["stocks"]["sommeil"], -q["i"]))
                debut(q, t0, "travail", 2 * q["t_traj"] + SHIFT)
                ev(q, t0, "part travailler le ventre creux : la caisse est "
                   "vide, il faut bien manger (%s, %d m à pied)"
                   % (q["metier"], round(q["t_traj"] * V_MARCHE)))
            elif f.get("dit_caisse") != int(t0 // 24):
                f["dit_caisse"] = int(t0 // 24)
                q0 = next(q for q in f["membres"] if not q["decede"])
                ev(q0, t0, "caisse basse : personne ne peut partir "
                   "travailler (fenêtre horaire, sommeil ou maladie)")
        elif f.get("dit_caisse") != int(t0 // 24) and any(
                not q["decede"] for q in f["membres"]):
            f["dit_caisse"] = int(t0 // 24)
            q0 = next(q for q in f["membres"] if not q["decede"])
            ev(q0, t0, "caisse basse : personne n'est pas en état de partir "
               "travailler (il faut manger et dormir d'abord)")
    pas_paires(f, dt)

# ------------------------------------------------------------- simulation
def simulation(fs, duree, pers, lieux, venues):
    """Un an : tick de 10 min pour les corps et les caisses, un pas par jour
    pour les organes, les immunités et le marché. Ordre fixe : rejouable."""
    global VENUES, FOYERS_DE
    VENUES = venues
    FOYERS_DE = foyers_de(fs)
    for i in range(int(round(duree / TICK))):
        t0 = i * TICK
        if i % 144 == 0:
            jour = i // 144
            for f in fs:
                for p in f["membres"]:
                    if not p["decede"]:
                        journee(p, f, t0, jour, lieux, venues)
        # qui attend devant un lieu fermé ?
        attente = {}
        for p in pers:
            if p["decede"] or p["action"] is None:
                continue
            a = p["action"]
            if a["verbe"] != "visite" or a["servi"]:
                continue
            tt = FOYERS_DE[id(p)]["d_venues"][a["vtype"]]
            if a["t0"] + tt <= t0 + 1e-9 < a["t0"] + a["duree"] - tt:
                attente.setdefault(a["vtype"], []).append(p)
        for f in fs:
            pas_foyer(f, TICK, t0, pers)
        # la garde : un client attend, le serveur libre part en poste
        for vtype, vip in attente.items():
            for w in pers:
                if w["decede"] or w["metier"] not in VENUE_SERVEURS[vtype] \
                        or w["action"] is not None or w["alite"] \
                        or w["lieu"] != VENUES[vtype]["adresse"] \
                        or not dans_fenetre(w["fenetre"], t0):
                    continue
                if any(v is w for v in vip):
                    continue          # le dealer ne se sert pas lui-même
                fw = FOYERS_DE[id(w)]
                depart(w, fw, t0, "garde")

# ------------------------------------------------------------- constantes copiées
SYMP_COHAB = 0.0040
SYMP_ABSENCE = 0.0015
SYMP_GAIN = 0.12
JAL_RUMINE = 0.05
JAL_REJET = 0.06
JAL_DECAY = 0.0002
METIERS_LIB = {v["type"]: v["lib"] for v in METIERS.values()}
VENUES_LIB = {v["type"]: v["lib"] for v in METIERS.values()}

# --------------------------------------------------------------------- main
if __name__ == "__main__":
    il, rues, fs, lieux = foyers()
    VENUES = new_lieux(il, lieux)
    pers = habiller(fs, il, lieux, VENUES)
    FOYERS_DE = foyers_de(fs)
    simulation(fs, DUREE_P, pers, lieux, VENUES)
    vivants = [p for p in pers if not p["decede"]]
    morts = [p for p in pers if p["decede"]]

    # --- 1. le quartier, sa chaîne sociale --------------------------------
    print("Îlot (%d,%d) — %d foyers, %d personnes, un an d'observation."
          % (il["i"], il["j"], len(fs), len(pers)))
    print("  métiers :", ", ".join("%s %d" % mv for mv in sorted(
        [(m, sum(1 for p in pers if p["metier"] == m)) for m in METIERS],
        key=lambda z: (-z[1], z[0]))))
    ec = {}
    for p in pers:
        ec[ETUDES[p["etudes"]]] = ec.get(ETUDES[p["etudes"]], 0) + 1
    print("  niveaux d'étude :", ", ".join("%s %d" % kv
                                          for kv in sorted(ec.items())))
    print("  reproduction sociale : %d personnes sur %d ont le métier de "
          "leur parent" % (sum(1 for p in pers if p["parent"] == p["metier"]),
                           len(pers)))
    pairesm = {}
    for p in pers:
        pairesm[(p["parent"], p["metier"])] = \
            pairesm.get((p["parent"], p["metier"]), 0) + 1
    print("  chaîne (métier du parent -> métier de l'enfant), paires "
          "fréquentes :")
    for (a, b), n in sorted(pairesm.items(), key=lambda z: (-z[1], z[0]))[:8]:
        print("    %-18s -> %-18s %d" % (a, b, n))
    print("  lieux de service :")
    for typ, L in VENUES.items():
        print("    %-8s %s (%d m de l'îlot)"
              % (typ, L["adresse"], round(math.sqrt(
                  (L["centre"][0] - fs[0]["centre"][0]) ** 2
                  + (L["centre"][1] - fs[0]["centre"][1]) ** 2))))

    # --- 2. fiches ---------------------------------------------------------
    print("\nFiches du quartier (48 personnes) :")
    for f in fs:
        for p in f["membres"]:
            pr = [x for x in ("tabac", "alcool", "jeu", "lecture", "sport",
                              "saine") if p[x]]
            prs = ",".join(pr) if pr else "aucune"
            print("  %-18s ét. %d : %-13s %s %2d ans parent %-18s %-18s "
                  "études %-12s nv %.2f cst %.2f int %.2f cha %.2f | %s"
                  % (f["adresse"], f["n"], p["nom"], p["sexe"], p["age"],
                     p["parent"], p["metier"], ETUDES[p["etudes"]], p["nv"],
                     p["constitution"], p["intelligence"], p["charisme"],
                     prs))

    # --- 3. un soir dans le quartier (jour 40, 17 h - minuit) --------------
    jv = 40
    t0v, t1v = (jv - 1) * 24.0 + 17.0, jv * 24.0
    mots = ("fume", "verre", "parie", "lit,", "s'entraîne", "cigarette",
            "va au")
    scores = []
    for f in fs:
        n = sum(1 for p in f["membres"] for (t, h, q) in p["log"]
                if t0v <= t < t1v and any(m in q for m in mots))
        scores.append((n, f))
    fj = max(scores, key=lambda z: (z[0], -z[1]["i"]))[1]
    print("\nUn soir dans le quartier (jour %d, 17 h à minuit) — %s, le "
          "foyer le plus porté sur les sorties :" % (jv, fj["adresse"]))
    entrees = []
    for p in fj["membres"]:
        for t, h, q in p["log"]:
            if t0v <= t < t1v:
                entrees.append((t, p["i"], p["nom"], h, q))
    for t, i, nom, h, q in sorted(entrees):
        print("  %-8s %-13s %s" % (h, nom, q))

    # --- 4. la santé de l'année --------------------------------------------
    print("\nLa santé de l'année (organes, tailles, maladies, morts) :")
    for (o, taille, nom, vital, resist) in ORGANES:
        nm = sum(1 for p in vivants for m in p["maladies"]
                 if m["organe"] == o) + sum(
            1 for p in morts for m in p["maladies"] if m["organe"] == o)
        nmort = sum(1 for p in morts for m in p["maladies"]
                    if m["organe"] == o and m["gravite"] >= 1.0)
        print("  %-9s %3d%% de la masse ; maladies déclarées %d, dont "
              "mortelles %d%s" % (o, round(100 * taille / SOMME_TAILLES),
                                  nm, nmort,
                                  " (organe vital)" if vital else ""))
    fm = [p for p in pers if p["tabac"]]
    nm = [p for p in pers if not p["tabac"]]
    def expo_moy(g, o):
        xs = [p["expo"][o] for p in g]
        return sum(xs) / len(xs) if xs else 0.0
    print("  poumons : exposition finale moyenne %.2f chez les %d fumeurs, "
          "%.2f chez les %d autres ; cancers du poumon déclarés : %d"
          % (expo_moy(fm, "poumons"), len(fm), expo_moy(nm, "poumons"),
             len(nm), sum(1 for p in vivants for m in p["maladies"]
                          if m["nom"] == "cancer du poumon")
             + sum(1 for p in morts for m in p["maladies"]
                   if m["nom"] == "cancer du poumon")))
    ba = [p for p in pers if p["alcool"]]
    print("  foie : exposition finale moyenne %.2f chez les %d buveurs ; "
          "cirrhoses déclarées : %d"
          % (expo_moy(ba, "foie"), len(ba),
             sum(1 for p in vivants for m in p["maladies"]
                 if m["nom"] == "cirrhose")
             + sum(1 for p in morts for m in p["maladies"]
                   if m["nom"] == "cirrhose")))
    nmald = sum(p["nmaladie"] for p in pers)
    print("  maladies déclarées : %d ; guérisons : %d ; consultations "
          "payées : %d ; renoncements faute d'argent : %d ; portes fermées : "
          "%d" % (nmald, sum(1 for p in pers for (t, h, q) in p["log"]
                             if q.startswith("guérit")),
                  sum(p["nconsult"] for p in pers),
                  sum(p["nrenonce"] for p in pers),
                  sum(p["nferme"] for p in pers)))
    print("  décès sur l'année : %d" % len(morts))
    for p in morts:
        j, hm = heure(p["log"][-1][0])
        m = max(p["maladies"], key=lambda m: m["gravite"])
        print("    jour %d : %s, %d ans, %s (%s)"
              % (j, p["nom"], p["age"], m["nom"].lower(), m["organe"]))
    finaux = [(max(m["gravite"] for m in p["maladies"]), p)
              for p in vivants if p["maladies"]]
    print("  malades en fin d'année : %d" % len(finaux))
    for g, p in sorted(finaux, key=lambda z: -z[0])[:5]:
        m = max(p["maladies"], key=lambda m: m["gravite"])
        print("    %-13s %-24s gravité %.2f%s" % (p["nom"], m["nom"].lower(),
                                                 g,
                                                 ", alité" if p["alite"]
                                                 else ""))

    # --- 5. une histoire que personne n'a écrite ---------------------------
    print("\nUne histoire que personne n'a écrite :")
    cands = [p for p in pers + morts for m in p["maladies"]
             if m["nom"] == "cancer du poumon"]
    if cands:
        p = cands[0]
        m = next(m for m in p["maladies"] if m["nom"] == "cancer du poumon")
        print("  %s, %d ans, %s, fumeur, au %s :"
              % (p["nom"], p["age"], p["metier"],
                 next(f["adresse"] for f in fs if p in f["membres"])))
        for t, h, q in p["log"]:
            if any(q.startswith(x) for x in ("apprend", "renonce", "consult",
                                            "suit", "souffre", "meurt",
                                            "guérit", "s'alite")):
                print("  %-8s %-13s %s" % (h, p["nom"], q))

    # --- 6. la détresse -----------------------------------------------------
    print("\nLa détresse psychique (un an) :")
    crises = {"argent": 0, "amour": 0, "sante": 0}
    for p in pers:
        for (t, h, q) in p["log"]:
            if "(argent)" in q:
                crises["argent"] += 1
            if "(amour)" in q:
                crises["amour"] += 1
            if "(santé)" in q:
                crises["sante"] += 1
    print("  crises : %d (argent %d, amour %d, santé %d)"
          % (sum(crises.values()), crises["argent"], crises["amour"],
             crises["sante"]))
    print("  conséquences : paris ruineux %d, cuites de chagrin %d, "
          "insomnies d'angoisse %d"
          % (sum(p["paris_ruineux"] for p in pers),
             sum(p["cuites"] for p in pers),
             sum(p["insomnies"] for p in pers)))
    ds = [p["detresse"] for p in vivants]
    pd = max(vivants, key=lambda p: p["detresse"])
    print("  détresse finale : %.2f en moyenne (%.2f à %.2f) ; maximum : %s "
          "(%.2f)" % (sum(ds) / len(ds), min(ds), max(ds), pd["nom"],
                      pd["detresse"]))

    # --- 7. le marché de l'emploi -------------------------------------------
    roulements = [(t, p, q) for p in pers for (t, h, q) in p["log"]
                  if q.startswith("roule :")]
    print("\nLe marché de l'emploi (roulements mensuels) : %d changement(s)"
          % len(roulements))
    for t, p, q in sorted(roulements, key=lambda r: r[0]):
        j, hm = heure(t)
        print("    jour %-4d %-13s %s" % (j, p["nom"],
                                          q[len("roule : "):]))

    # --- 8. les relations ----------------------------------------------------
    print("\nRelations au bout de l'année (par foyer) :")
    noms = {"amants": 0, "amis": 0, "se supportent": 0, "brouillés": 0}
    heteros = 0
    for f in fs:
        ms = f["membres"]
        for (i, j), pa in sorted(f["paires"].items()):
            if ms[i]["decede"] or ms[j]["decede"]:
                continue
            etiq = etiquette(pa["symp"])
            noms[etiq] = noms.get(etiq, 0) + 1
            if etiq == "amants":
                if pa["hetero"]:
                    heteros += 1
                print("    amants : %s (%s) – %s (%s) : sympathie %.2f"
                      % (ms[i]["nom"], ms[i]["sexe"], ms[j]["nom"],
                         ms[j]["sexe"], pa["symp"]))
    print("  étiquettes : %s" % ", ".join("%s %d" % kv
                                         for kv in sorted(noms.items())))
    print("  paires d'amants : %d, dont de sexes opposés : %d"
          % (noms["amants"], heteros))

    # --- 9. l'année économique ----------------------------------------------
    print("\nL'année en chiffres (48 personnes, 365 jours) :")
    pj = len(pers) * 365.0
    nsh = sum(p["compteur"]["travail"] for p in pers)
    neh = sum(p["heures"] for p in pers)
    nep = sum(1 for p in pers for (t, h, q) in p["log"]
              if q.startswith("épuisement"))
    nfa = sum(p["nfamine"] for p in pers)
    print("  shifts %d (%.3f par personne et par jour), %.0f h de shift, "
          "épuisements %d (%.3f/p/j), famines %d (%.3f/p/j)"
          % (nsh, nsh / pj, neh, nep, nep / pj, nfa, nfa / pj))
    print("  l'ancien monde (couche précédente, 9 jours) : 430 shifts "
          "(0.992/p/j), 156 épuisements (0.361/p/j), 3 famines (0.0069/p/j)")
    print("  caisses finales : %.2f en moyenne"
          % (sum(f["argent"] for f in fs) / len(fs)))
    print("  consultations : %d payées, %d renoncées faute d'argent"
          % (sum(p["nconsult"] for p in pers),
             sum(p["nrenonce"] for p in pers)))

    # --- 10. reproductibilité ------------------------------------------------
    il2, rues2, fs2, lieux2 = foyers()
    VENUES2 = new_lieux(il2, lieux2)
    pers2 = habiller(fs2, il2, lieux2, VENUES2)
    FOYERS_DE2 = foyers_de(fs2)
    simulation(fs2, DUREE_P, pers2, lieux2, VENUES2)
    ok = (il == il2 and rues == rues2 and fs == fs2 and lieux == lieux2
          and VENUES == VENUES2)
    print("\nReproductibilité (recalcul complet du monde et de l'année) :",
          ok)
```

## L'exécution (sortie réelle, non tronquée)

```txt
Îlot (5,1) — 27 foyers, 48 personnes, un an d'observation.
  métiers : magasinier 17, commercant 10, artisan 6, tabagiste 4, gerant de salle 3, dealer 2, debitant 2, maraicher 2, gerant de boite 1, medecin 1
  niveaux d'étude : apprentissage 22, primaire 22, secondaire 2, supérieure 2
  reproduction sociale : 16 personnes sur 48 ont le métier de leur parent
  chaîne (métier du parent -> métier de l'enfant), paires fréquentes :
    magasinier         -> magasinier         6
    commercant         -> commercant         4
    commercant         -> magasinier         4
    magasinier         -> commercant         3
    maraicher          -> magasinier         3
    artisan            -> artisan            2
    artisan            -> tabagiste          2
    dealer             -> commercant         2
  lieux de service :
    cabinet  5 rue Bangeut (16 m de l'îlot)
    debit    4 avenue Vaizans (20 m de l'îlot)
    tabac    2 avenue Vaizans (16 m de l'îlot)
    salle    4 avenue Vaizans (27 m de l'îlot)
    boite    1 avenue Vaizans (72 m de l'îlot)
    etal     3 avenue Vaizans (45 m de l'îlot)
    zone     5 avenue Vaizans (47 m de l'îlot)

Fiches du quartier (48 personnes) :
  1 rue Bangeut      ét. 1 : Mouncaijanl   F 73 ans parent magasinier         dealer             études primaire     nv 0.67 cst 0.30 int 0.39 cha 0.19 | sport,saine
  1 rue Bangeut      ét. 2 : Cumenc        F 22 ans parent artisan            tabagiste          études primaire     nv 0.50 cst 0.15 int 0.28 cha 0.63 | jeu,lecture
  3 rue Bangeut      ét. 1 : Traisjairuc   F 65 ans parent commercant         commercant         études apprentissage nv 0.53 cst 0.46 int 0.34 cha 0.51 | lecture,saine
  3 rue Bangeut      ét. 2 : Mostif        H 50 ans parent magasinier         artisan            études secondaire   nv 0.53 cst 0.82 int 0.52 cha 0.73 | lecture,saine
  3 rue Bangeut      ét. 3 : Preuscal      F 21 ans parent tabagiste          tabagiste          études apprentissage nv 0.50 cst 0.89 int 0.43 cha 0.57 | alcool,saine
  3 rue Bangeut      ét. 3 : Nordrorgail   F 50 ans parent artisan            tabagiste          études primaire     nv 0.50 cst 0.45 int 0.40 cha 0.43 | tabac,sport,saine
  3 rue Bangeut      ét. 4 : Sesfousgros   H 74 ans parent debitant           gerant de salle    études apprentissage nv 0.60 cst 0.64 int 0.55 cha 0.38 | tabac,sport
  3 rue Bangeut      ét. 4 : Bourzensbenx  H 61 ans parent gerant de boite    gerant de boite    études apprentissage nv 0.57 cst 0.09 int 0.67 cha 0.26 | tabac,saine
  5 rue Bangeut      ét. 1 : Feuzuf        F 63 ans parent commercant         commercant         études apprentissage nv 0.53 cst 0.52 int 0.58 cha 0.35 | alcool,lecture
  5 rue Bangeut      ét. 2 : Raiveuc       F 20 ans parent commercant         medecin            études supérieure   nv 1.00 cst 0.06 int 0.79 cha 0.75 | saine
  7 rue Bangeut      ét. 1 : Fergen        F 60 ans parent commercant         magasinier         études primaire     nv 0.50 cst 0.93 int 0.64 cha 0.18 | jeu
  7 rue Bangeut      ét. 2 : Muldrolvous   H 23 ans parent artisan            dealer             études apprentissage nv 0.67 cst 0.79 int 0.59 cha 0.57 | alcool,lecture
  7 rue Bangeut      ét. 2 : Logrour       F 29 ans parent magasinier         tabagiste          études primaire     nv 0.50 cst 0.70 int 0.61 cha 0.59 | lecture,saine
  9 rue Bangeut      ét. 1 : Sailpinzour   F 56 ans parent debitant           artisan            études apprentissage nv 0.53 cst 0.44 int 0.61 cha 0.47 | tabac,sport,saine
  9 rue Bangeut      ét. 1 : Nailzelfo     F 74 ans parent gerant de boite    commercant         études apprentissage nv 0.53 cst 0.29 int 0.45 cha 0.37 | alcool,jeu,saine
  9 rue Bangeut      ét. 1 : Proultrail    H 44 ans parent commercant         commercant         études apprentissage nv 0.53 cst 0.73 int 0.52 cha 0.71 | lecture
  9 rue Bangeut      ét. 2 : Baiszanjent   F 49 ans parent magasinier         magasinier         études primaire     nv 0.50 cst 0.27 int 0.33 cha 0.54 | tabac,saine
  2 avenue Vaizans   ét. 1 : Renrklaisbon  F 55 ans parent medecin            magasinier         études primaire     nv 0.50 cst 0.32 int 0.37 cha 0.70 | jeu,lecture
  2 avenue Vaizans   ét. 2 : Neujatreuf    H 57 ans parent maraicher          magasinier         études primaire     nv 0.50 cst 0.76 int 0.20 cha 0.48 | tabac,alcool,lecture,saine
  2 avenue Vaizans   ét. 3 : Mangrouf      F 59 ans parent magasinier         commercant         études primaire     nv 0.53 cst 0.22 int 0.23 cha 0.58 | tabac,alcool,lecture
  2 avenue Vaizans   ét. 3 : Nantri        H 48 ans parent medecin            magasinier         études primaire     nv 0.50 cst 0.08 int 0.45 cha 0.34 | alcool,saine
  2 avenue Vaizans   ét. 3 : Seveux        H 68 ans parent commercant         commercant         études primaire     nv 0.53 cst 0.40 int 0.30 cha 0.33 | tabac,saine
  2 avenue Vaizans   ét. 4 : Zordessif     H 29 ans parent dealer             commercant         études primaire     nv 0.53 cst 0.94 int 0.47 cha 0.51 | tabac,alcool,jeu,lecture,saine
  2 avenue Vaizans   ét. 4 : Laipol        H 69 ans parent magasinier         gerant de salle    études apprentissage nv 0.60 cst 0.39 int 0.64 cha 0.46 | saine
  2 avenue Vaizans   ét. 4 : Zannann       F 25 ans parent magasinier         magasinier         études primaire     nv 0.50 cst 0.79 int 0.29 cha 0.61 | tabac
  4 avenue Vaizans   ét. 1 : Danjenncair   H 65 ans parent magasinier         magasinier         études apprentissage nv 0.50 cst 0.34 int 0.57 cha 0.31 | tabac
  4 avenue Vaizans   ét. 2 : Treussas      F 73 ans parent commercant         debitant           études primaire     nv 0.53 cst 0.95 int 0.25 cha 0.30 | lecture,sport
  4 avenue Vaizans   ét. 2 : Jeulninveul   H 41 ans parent maraicher          magasinier         études apprentissage nv 0.50 cst 0.29 int 0.26 cha 0.47 | sport,saine
  4 avenue Vaizans   ét. 3 : Cizit         H 36 ans parent commercant         magasinier         études apprentissage nv 0.50 cst 0.45 int 0.60 cha 0.47 | tabac,alcool,jeu,lecture,sport
  4 avenue Vaizans   ét. 3 : Greunsanlroun F 55 ans parent magasinier         magasinier         études apprentissage nv 0.50 cst 0.31 int 0.67 cha 0.52 | saine
  4 avenue Vaizans   ét. 3 : Bilgrux       F 73 ans parent magasinier         commercant         études primaire     nv 0.53 cst 0.37 int 0.42 cha 0.40 | saine
  4 avenue Vaizans   ét. 4 : Peugot        H 27 ans parent debitant           artisan            études apprentissage nv 0.53 cst 0.13 int 0.27 cha 0.25 | alcool,lecture,sport,saine
  4 avenue Vaizans   ét. 5 : Lenzo         H 71 ans parent tabagiste          artisan            études apprentissage nv 0.53 cst 0.74 int 0.54 cha 0.56 | sport
  4 avenue Vaizans   ét. 5 : Grousaize     H 48 ans parent magasinier         commercant         études primaire     nv 0.53 cst 0.86 int 0.37 cha 0.75 | alcool,jeu
  4 avenue Vaizans   ét. 5 : Denrgat       F 55 ans parent artisan            artisan            études apprentissage nv 0.53 cst 0.06 int 0.57 cha 0.61 | tabac,jeu
  6 avenue Vaizans   ét. 1 : Kluspain      F 26 ans parent magasinier         magasinier         études primaire     nv 0.50 cst 0.09 int 0.26 cha 0.41 | lecture,sport
  6 avenue Vaizans   ét. 2 : Klailol       H 22 ans parent commercant         magasinier         études apprentissage nv 0.50 cst 0.48 int 0.51 cha 0.60 | tabac,saine
  6 avenue Vaizans   ét. 2 : Tesklouslais  F 22 ans parent dealer             commercant         études apprentissage nv 0.53 cst 0.44 int 0.55 cha 0.30 | tabac
  6 avenue Vaizans   ét. 2 : Zeunlinrec    F 73 ans parent magasinier         magasinier         études primaire     nv 0.50 cst 0.68 int 0.37 cha 0.30 | alcool,jeu,sport
  6 avenue Vaizans   ét. 3 : Martron       H 72 ans parent medecin            maraicher          études supérieure   nv 0.47 cst 0.50 int 0.84 cha 0.58 | alcool,lecture,saine
  6 avenue Vaizans   ét. 4 : Dutrilpranl   H 36 ans parent debitant           debitant           études primaire     nv 0.53 cst 0.29 int 0.51 cha 0.59 | alcool
  6 avenue Vaizans   ét. 4 : Drensfanf     F 62 ans parent artisan            gerant de salle    études apprentissage nv 0.60 cst 0.91 int 0.38 cha 0.73 | tabac,jeu,sport,saine
  8 avenue Vaizans   ét. 1 : Feurdrit      H 54 ans parent tabagiste          magasinier         études primaire     nv 0.50 cst 0.60 int 0.56 cha 0.31 | aucune
  8 avenue Vaizans   ét. 1 : Lobenx        H 65 ans parent artisan            artisan            études primaire     nv 0.53 cst 0.03 int 0.40 cha 0.30 | saine
  8 avenue Vaizans   ét. 1 : Vanngorbouc   H 35 ans parent commercant         magasinier         études primaire     nv 0.50 cst 0.39 int 0.26 cha 0.55 | lecture
  8 avenue Vaizans   ét. 2 : Druzenl       H 66 ans parent maraicher          magasinier         études apprentissage nv 0.50 cst 0.16 int 0.28 cha 0.40 | aucune
  8 avenue Vaizans   ét. 2 : Donpis        H 34 ans parent maraicher          maraicher          études secondaire   nv 0.47 cst 0.69 int 0.60 cha 0.52 | sport
  8 avenue Vaizans   ét. 2 : Leunlal       H 63 ans parent artisan            magasinier         études apprentissage nv 0.50 cst 0.85 int 0.63 cha 0.46 | tabac,alcool

Un soir dans le quartier (jour 40, 17 h à minuit) — 2 avenue Vaizans, le foyer le plus porté sur les sorties :
  j40 17:00 Mangrouf      fume une cigarette, à la fenêtre
  j40 17:05 Seveux        termine de boire
  j40 17:10 Seveux        va au tabac du 2 avenue Vaizans (0 m à pied)
  j40 17:40 Nantri        dort, dans la chambre (27.0 m2)
  j40 17:40 Seveux        achète du tabac auprès de Preuscal
  j40 17:40 Seveux        achète un paquet, rentrée rassurée
  j40 17:40 Seveux        fume une cigarette, à la fenêtre
  j40 18:00 Mangrouf      va au débit de spiritueux du 4 avenue Vaizans (11 m à pied)
  j40 18:20 Mangrouf      boit un verre servi par Dutrilpranl
  j40 18:50 Mangrouf      boit 1 verre(s) au comptoir, repart plus léger
  j40 18:50 Mangrouf      dort, dans la chambre (39.3 m2)
  j40 19:20 Seveux        fume une cigarette, à la fenêtre
  j40 20:51 Nantri        termine de dormir
  j40 21:00 Nantri        va au boîte de nuit du 1 avenue Vaizans (63 m à pied)
  j40 21:00 Seveux        fume une cigarette, à la fenêtre
  j40 21:20 Nantri        boit un verre servi par Bourzensbenx
  j40 21:20 Seveux        boit, dans la cuisine (21.3 m2)
  j40 21:50 Nantri        boit 1 verre(s) au comptoir, repart plus léger
  j40 22:00 Nantri        boit, dans la cuisine (21.3 m2)
  j40 22:04 Mangrouf      termine de dormir
  j40 22:06 Seveux        termine de boire
  j40 22:10 Mangrouf      lit, dans sa chambre
  j40 22:30 Seveux        mange, dans la cuisine (21.3 m2)
  j40 22:45 Nantri        termine de boire
  j40 23:10 Mangrouf      boit, dans la cuisine (21.3 m2)
  j40 23:25 Seveux        termine de manger
  j40 23:30 Seveux        fume une cigarette, à la fenêtre
  j40 23:57 Mangrouf      termine de boire

La santé de l'année (organes, tailles, maladies, morts) :
  peau       33% de la masse ; maladies déclarées 15, dont mortelles 0
  sang       15% de la masse ; maladies déclarées 1, dont mortelles 0
  os         31% de la masse ; maladies déclarées 14, dont mortelles 0
  foie        5% de la masse ; maladies déclarées 4, dont mortelles 0 (organe vital)
  estomac     4% de la masse ; maladies déclarées 2, dont mortelles 0
  cerveau     4% de la masse ; maladies déclarées 2, dont mortelles 0 (organe vital)
  poumons     4% de la masse ; maladies déclarées 15, dont mortelles 6 (organe vital)
  reins       1% de la masse ; maladies déclarées 0, dont mortelles 0 (organe vital)
  coeur       1% de la masse ; maladies déclarées 1, dont mortelles 0 (organe vital)
  poumons : exposition finale moyenne 6.24 chez les 17 fumeurs, 0.00 chez les 31 autres ; cancers du poumon déclarés : 15
  foie : exposition finale moyenne 0.57 chez les 15 buveurs ; cirrhoses déclarées : 4
  maladies déclarées : 54 ; guérisons : 0 ; consultations payées : 230 ; renoncements faute d'argent : 4 ; portes fermées : 824
  décès sur l'année : 6
    jour 254 : Sailpinzour, 56 ans, cancer du poumon (poumons)
    jour 340 : Baiszanjent, 49 ans, cancer du poumon (poumons)
    jour 222 : Danjenncair, 65 ans, cancer du poumon (poumons)
    jour 329 : Klailol, 22 ans, cancer du poumon (poumons)
    jour 332 : Tesklouslais, 22 ans, cancer du poumon (poumons)
    jour 352 : Leunlal, 63 ans, cancer du poumon (poumons)
  malades en fin d'année : 31
    Bourzensbenx  cancer du poumon         gravité 0.86, alité
    Zannann       cancer du poumon         gravité 0.63
    Sesfousgros   cancer du poumon         gravité 0.62
    Denrgat       cancer du poumon         gravité 0.49
    Seveux        cancer du poumon         gravité 0.44

Une histoire que personne n'a écrite :
  Nordrorgail, 50 ans, tabagiste, fumeur, au 3 rue Bangeut :
  j182 00:00 Nordrorgail   apprend sa maladie : cancer du poumon (poumons)
  j201 06:00 Nordrorgail   suit le traitement pour cancer du poumon
  j213 06:40 Nordrorgail   suit le traitement pour cancer du poumon
  j237 00:00 Nordrorgail   souffre de cancer du poumon
  j239 07:30 Nordrorgail   suit le traitement pour cancer du poumon
  j246 07:30 Nordrorgail   suit le traitement pour cancer du poumon
  j253 07:30 Nordrorgail   suit le traitement pour cancer du poumon
  j260 07:50 Nordrorgail   suit le traitement pour cancer du poumon
  j267 08:40 Nordrorgail   suit le traitement pour cancer du poumon
  j274 09:10 Nordrorgail   suit le traitement pour cancer du poumon
  j281 09:10 Nordrorgail   suit le traitement pour cancer du poumon
  j303 07:00 Nordrorgail   suit le traitement pour cancer du poumon
  j310 07:00 Nordrorgail   suit le traitement pour cancer du poumon
  j317 07:00 Nordrorgail   suit le traitement pour cancer du poumon
  j324 07:20 Nordrorgail   suit le traitement pour cancer du poumon
  j331 07:20 Nordrorgail   suit le traitement pour cancer du poumon
  j345 07:20 Nordrorgail   suit le traitement pour cancer du poumon
  j352 07:20 Nordrorgail   suit le traitement pour cancer du poumon
  j359 07:20 Nordrorgail   suit le traitement pour cancer du poumon

La détresse psychique (un an) :
  crises : 8 (argent 0, amour 7, santé 1)
  conséquences : paris ruineux 0, cuites de chagrin 6, insomnies d'angoisse 1
  détresse finale : 0.10 en moyenne (0.00 à 1.00) ; maximum : Laipol (1.00)

Le marché de l'emploi (roulements mensuels) : 16 changement(s)
    jour 61   Nordrorgail   quitte le métier de magasinier, devient tabagiste
    jour 61   Leunlal       quitte le métier de artisan, devient magasinier
    jour 91   Cumenc        quitte le métier de artisan, devient commercant
    jour 121  Cumenc        quitte le métier de commercant, devient tabagiste
    jour 151  Logrour       quitte le métier de magasinier, devient tabagiste
    jour 211  Mouncaijanl   quitte le métier de magasinier, devient dealer
    jour 211  Treussas      quitte le métier de commercant, devient debitant
    jour 241  Feuzuf        quitte le métier de magasinier, devient commercant
    jour 241  Baiszanjent   quitte le métier de magasinier, devient commercant
    jour 241  Martron       quitte le métier de medecin, devient maraicher
    jour 271  Mostif        quitte le métier de maraicher, devient artisan
    jour 331  Sesfousgros   quitte le métier de artisan, devient gerant de salle
    jour 331  Baiszanjent   quitte le métier de commercant, devient magasinier
    jour 331  Greunsanlroun quitte le métier de dealer, devient magasinier
    jour 331  Drensfanf     quitte le métier de magasinier, devient gerant de salle
    jour 361  Grousaize     quitte le métier de magasinier, devient commercant

Relations au bout de l'année (par foyer) :
    amants : Muldrolvous (H) – Logrour (F) : sympathie 0.97
    amants : Nailzelfo (F) – Proultrail (H) : sympathie 0.88
    amants : Treussas (F) – Jeulninveul (H) : sympathie 0.98
    amants : Grousaize (H) – Denrgat (F) : sympathie 0.78
    amants : Dutrilpranl (H) – Drensfanf (F) : sympathie 0.81
  étiquettes : amants 5, amis 10, brouillés 1, se supportent 6
  paires d'amants : 5, dont de sexes opposés : 5

L'année en chiffres (48 personnes, 365 jours) :
  shifts 13223 (0.755 par personne et par jour), 91759 h de shift, épuisements 567 (0.032/p/j), famines 260 (0.015/p/j)
  l'ancien monde (couche précédente, 9 jours) : 430 shifts (0.992/p/j), 156 épuisements (0.361/p/j), 3 famines (0.0069/p/j)
  caisses finales : 1.72 en moyenne
  consultations : 230 payées, 4 renoncées faute d'argent

Reproductibilité (recalcul complet du monde et de l'année) : True
```

## Ce que montre l'exécution

Le tabac tue, mécaniquement. 15 cancers du poumon sur 17 fumeurs (88 %), zéro chez les 31 autres ; exposition finale 6,24 contre 0,00 ; six décès, tous fumeurs, de 22 à 65 ans : Danjenncair (65 ans, j222), Sailpinzour (56 ans, j254), Klailol (22 ans, j329), Tesklouslais (22 ans, j340), Baiszanjent (49 ans, j340), Leunlal (63 ans, j352). Les deux seuls fumeurs épargnés (Zordessif, Drensfanf) ont eu l'immunité pour eux.

L'alcool use : 4 cirrhoses chez les 15 buveurs (exposition moyenne 0,57), aucune chez les autres.

L'accès aux soins a des barrières réelles : 230 consultations payées, 4 renoncements faute d'argent, 824 portes fermées. Les heures d'ouverture comptent plus que les mètres. Nordrorgail (50 ans, tabagiste, cancer appris j182) enchaîne dix-neuf visites hebdomadaires payées et survit l'année.

La maladie appauvrit : le foyer du 6 avenue Vaizans (Klailol, Tesklouslais, Zeunlinrec) cumule 79 famines sur l'année, deux traitements hebdomadaires dans une caisse commune, puis deux décès ; Zeunlinrec, 73 ans, leur survit. La faim qui reste a un visage : les foyers malades ou solitaires.

La détresse a des visages : 8 crises (7 amour, 1 santé), 6 cuites de chagrin, 1 insomnie d'angoisse. Laipol termine l'année à 1,00 de détresse : le couple qui ne discute plus descend du plateau de familiarité et ne remonte pas.

Le marché roule lentement : 16 changements, dont Martron (72 ans) qui quitte la médecine pour l'étal du marché, et Mouncaijanl (73 ans) qui devient dealer au jour 211.

Les relations ont une structure : 5 paires d'amants, toutes de sexes opposés ; 10 amis, 6 qui se supportent, 1 brouillée.

L'économie n'est plus esclave : 0,755 shift par personne et par jour (l'ancien monde publié : 0,992), épuisements 0,032 par personne et par jour (ancien : 0,361), famines 0,015 (ancien : 0,0069), caisses 1,72 en moyenne. On travaille moins, on s'effondre onze fois moins, on mange presque autant.

## Le coût réel du temps simulé

Mesuré le 11 décembre 2026, sur la machine du jour : le chiffre dépend du matériel, il n'est pas une constante du modèle. La question : combien coûte, en secondes de calcul réelles, une année de vie de l'îlot.

Les mesures (trois passages complets, mêmes graines, sorties identiques) :

- run complet du module (l'année, le rendu des dix sections, plus le recalcul de contrôle de la Reproductibilité, donc deux années simulées) : 24,337 s ;
- construction du monde (voirie, îlots, foyers) : 0,010 s ;
- habillage de la chaîne sociale (organes, métiers, pratiques, paires) : 0,005 s ;
- la boucle de simulation, une année : 11,95 s en moyenne (11,73 à 12,09 sur trois essais).

Tout le coût est dans la boucle : le monde et ses habitants se construisent pour rien, et le rendu (190 lignes) aussi. La répartition interne :

- un tick de 10 min : 0,227 ms de calcul ;
- la passe quotidienne (organes, immunité, marché de l'emploi) sur les 48 corps : 1,56 ms (mesure directe par instrumentation : 0,570 s pour 365 passes sur l'année ; le chiffre de 32,7 ms donné d'abord ici était la moyenne journalière du coût total de la boucle, pas le coût de la passe) ;
- un jour simulé : 0,033 s de calcul.

Le ratio temps réel / temps simulé :

- 1 s de calcul avance le monde de 733 h, soit 30,5 jours simulés ;
- une année (8760 h, 52560 ticks, 365 passes quotidiennes) coûte 11,95 s ;
- facteur d'accélération : 31 536 000 s simulées pour 11,95 s de calcul, soit 2 639 596 fois ;
- par habitant : 0,25 s de calcul par personne et par an, 0,68 ms par personne et par jour.

La méthode (reproductible) : le code du chronomètre, exécuté trois fois.

```py
# chrono.py : décomposition du coût réel d'une année simulée
import time
import corps
from foyers import foyers

def une_annee():
    """Construit le monde puis simule exactement une année ; renvoie (t_monde, t_habiller, t_simu)."""
    t0 = time.perf_counter()
    il, rues, fs, lieux = foyers()                      # le monde physique + les foyers
    t1 = time.perf_counter()
    VENUES = corps.new_lieux(il, lieux)                 # les lieux de service
    pers = corps.habiller(fs, il, lieux, VENUES)         # la chaîne sociale, les organes
    t2 = time.perf_counter()
    corps.simulation(fs, corps.DUREE_P, pers, lieux, VENUES)   # 52560 ticks de 10 min
    t3 = time.perf_counter()
    return t1 - t0, t2 - t1, t3 - t2

for i, (tm, th, ts) in enumerate([une_annee() for _ in range(3)], 1):
    print("essai %d : monde %.3f s, habiller %.3f s, simulation %.3f s, total %.3f s"
          % (i, tm, th, ts, tm + th + ts))
```

Conditions de validité : les six modules avaient été reconstruits depuis leurs pages avant chronométrage, et vérifiés byte-exact (fnv1a : adressage 3441608459, personnages 263166451, corps 3780310449) ; la sortie recalculée est identique à la sortie publiée dans cette page (190 lignes, 16838 octets, fnv1a 576650910). Les chiffres portent donc exactement sur le code de cette page.

Lecture critique, sans se féliciter : le facteur 2,6 millions est spectaculaire et sans mérite. Le monde est minuscule (48 personnes, 27 foyers, un îlot) ; le coût du tick est linéaire en population ; en extrapolation linéaire (non mesurée), un quartier de 4800 personnes coûterait environ 20 minutes de calcul par année simulée, et le facteur tomberait à 26 000. Et le ratio est gonflé par construction : les couches lentes ne vivent qu'au pas du jour, qui ne coûte que 1,56 ms par jour ; les 52560 ticks de 10 min sont la seule vraie dépense, payée pour résoudre les conflits d'horaires (fenêtres de métier, permanences, garde). Un pas d'une heure a été testé depuis (voir Les pas testés, plus bas) : il est trois fois moins cher seulement, et il ne raterait pas seulement les heures ouvrées des lieux, il détruirait l'économie entière.

### Les pas testés

Méthode : six pas maîtres (5, 10, 15, 20, 30, 60 minutes). Le pas n'intervient dans la boucle qu'à deux endroits (la frontière du jour et l'index du jour : 144 ticks par jour à 10 min). Chaque variante remplace cette constante par les ticks par jour correspondants et force le pas après l'import ; tout le reste du code est inchangé, et les durées internes des actions restent exactes (elles sont en heures, pas en ticks). Garde-fou : la variante 10 minutes, seule à garder le pas importé, reproduit la sortie publiée dans cette page octet pour octet (fnv1a 576650910). Chaque variante rejoue son monde deux fois : Reproductibilité True aux six pas.

Le coût (run complet : deux années simulées et rendu) :

| pas | temps réel | ticks par an |
| --- | --- | --- |
| 5 min | 42,71 s | 105120 |
| 10 min | 24,18 s | 52560 |
| 15 min | 17,83 s | 35040 |
| 20 min | 14,11 s | 26280 |
| 30 min | 10,99 s | 17520 |
| 60 min | 8,16 s | 8760 |

Le coût suit une droite (résidus inférieurs à 0,3 s) : environ 0,18 ms par tick (régression sur les six pas ; la mesure directe à 10 minutes donne 0,21 ms) et 4,9 s de socle indépendant du pas (passes quotidiennes des deux années, construction du monde, rendu). Conséquence : passer de 10 minutes à l'heure ne divise le coût que par trois, pas par six.

La fidélité (indicateurs de l'année simulée) :

| pas | shifts | épuisements | famines | maladies | consultations | renoncements | portes fermées | décès | cancers du poumon | crises | amants | caisses moy. |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 5 | 12226 | 220 | 157 | 58 | 209 | 2 | 636 | 9 | 16 | 5 | 3 | 1,76 |
| 10 | 13223 | 567 | 260 | 54 | 230 | 4 | 824 | 6 | 15 | 8 | 5 | 1,72 |
| 15 | 13919 | 1090 | 596 | 56 | 228 | 6 | 956 | 5 | 15 | 10 | 4 | 1,71 |
| 20 | 14199 | 1815 | 1135 | 55 | 180 | 7 | 1131 | 8 | 15 | 11 | 5 | 1,80 |
| 30 | 13795 | 11522 | 9487 | 47 | 81 | 24 | 2180 | 10 | 10 | 25 | 6 | 1,01 |
| 60 | 10894 | 112486 | 34943 | 39 | 0 | 23 | 169 | 2 | 1 | 48 | 17 | 0,54 |

Lectures :

- Aucun pas ne reproduit un autre : les six sorties divergent dès les premières heures, l'ordonnancement des déclenchements change la séquence des tirages. Le monde est déterministe pour un pas donné, pas indépendant du pas.
- Jusqu'à 15 minutes, le monde est différent dans le détail mais statistiquement homogène : famines 157 à 596, caisses 1,71 à 1,76, amants 3 à 5. Le pas fin gère même les besoins plus proprement que la référence (220 épuisements à 5 minutes contre 567 à 10).
- À 20 minutes, les famines quadruplent (1135 contre 260) : chaque besoin raté entre deux ticks se paie.
- À 30 minutes, l'économie s'effondre : caisses 1,01, famines 9487 (36 fois la référence), consultations 81 contre 230, renoncements 24.
- À 60 minutes, le monde ne fonctionne plus : zéro consultation, caisses 0,54, 34943 famines (près de deux par personne et par jour), 112486 épuisements (plus de six par personne et par jour), et même le social mute (17 paires d'amants).
- La rupture est entre 20 et 30 minutes. Les garanties du monde (garde d'aptitude, règle des 16 h, fenêtres horaires des métiers) arbitrissent des événements plus fins qu'elles : quand le pas approche la taille des fenêtres qu'il doit résoudre, les astreintes ne trouvent plus de créneau et les caisses se vident entre deux déclenchements. Le pas de 10 minutes a un facteur deux de marge avant l'effondrement : il n'était pas un confort, il était calibré.

Correction apportée au passage : la phrase d'origine de cette section (un pas d'une heure serait six fois moins cher) était fausse pour les deux raisons mesurées ci-dessus : le socle porte le rapport à trois, et le monde qu'il produirait ne serait pas ce monde.

## Règles de design

Une société se juge à son plafond d'épargne : le paramètre le plus politique du modèle est un plafond de caisse, pas un salaire.

L'astreinte doit anticiper (partir avant la faim) et son seuil doit suivre la taille du foyer : un foyer de trois brûle trois fois plus qu'un solo.

Un commerçant résiste au sommeil pendant ses heures d'ouverture : la permanence précède le déclenchement du sommeil dans la passe de veille.

Une garde est un sprint, pas un shift : toute boucle de secours doit être vérifiée contre la règle des seize heures, sinon le secours verrouille le service qu'il devait ouvrir.

La cohabitation fait la familiarité, pas l'amour : chaque canal d'un stock relationnel doit avoir son plafond propre, sinon le temps seul sature tout.

L'exposition cumulée plutôt que la probabilité déclarée : on écrit que le tabac expose les poumons, jamais que le fumeur a un cancer.

Une cause de détresse ne vaut que par sa conséquence distincte, et une conséquence doit décharger le stock, sinon la saturation ne produit qu'une crise par personne.

Le temps d'observation appartient à la couche : ici un an, parce qu'un cancer se joue en mois dans ce modèle ; la compression de la latence est assumée et documentée.

## Usages pour d'autres projets

Système de santé de jeu (organes, expositions, immunité, accès) : la couche est autonome, seul le tirage des personnes change.

Économie de quartier : vices et vertus qui paient des vendeurs, lieux de service à permanence quotidienne, marché de l'emploi à roulements mensuels.

Simulateur d'inégalités : renoncement aux soins faute d'argent, famines concentrées sur les foyers malades ou solitaires, effet de ruine des traitements sur une caisse commune.

PNJ ou agents conversationnels : détresse à trois causes avec conséquences distinctes, habitudes quotidiennes conditionnées au niveau de vie, rotations de métier qui racontent une vie.
