# Personnages, santé et conversations — habiter les personnages

Source : https://app.notion.com/p/43270f92670b81b88182cda5dd6c99fe
Révision : 2026-12-10T02:20:38.658Z

## Le modèle

Habiller les 48 personnes du même îlot (27 foyers, graine 1379), au-dessus des couches déjà en place : adressage, besoins, urbain, foyers. La question de départ : quand deux membres d'un foyer discutent, de quoi parlent-ils, et que faut-il donner à chacun pour que personnalité, caractère, intelligence, santé et liens deviennent des conséquences plutôt que des étiquettes ?

Principe directeur : une partie est TIRÉE, le reste ÉMERGE.

1. TIRÉ à la naissance de la personne (sous-graines de son adresse) : narcissisme, caractère jaloux, gènes de santé, d'intelligence, de charisme et de physique, âge (18 à 74 ans), sexe, éducation reçue, première impression de chaque paire. ÉMERGE, sans qu'aucune ligne ne les décide : les sujets des conversations, la sympathie, les ruminations et rejets du jaloux, les épisodes de maladie, les étiquettes amants / amis / brouillés (des seuils sur des stocks émergents).
2. Le factoriel demandé est gardé, mais chaque composante est BRANCHÉE, sinon elle n'est que de la documentation. Le milieu EST la caisse initiale du foyer (la valeur qui paie les repas). Éducation et milieu nourrissent le niveau d'étude, qui impose le métier minimum (artisan : apprentissage ; commercant : primaire ; magasinier : aucune exigence). Intelligence = 0.45 gène + 0.35 milieu + 0.20 études. Charisme = 0.40 gène + 0.35 physique + 0.25 habits, les habits dépendant de la richesse. Physique = 0.60 gène + 0.30 jeunesse + 0.10 milieu ; il fixe le seuil de maladie.
3. L'intérêt est un stock de PAIRE, la sympathie : recharge 0.0040/h quand les deux sont libres ensemble, drain 0.0015/h dès que l'un est absent ou occupé, plus 0.12 x compatibilité x charisme moyen x effet du sujet par discussion partagée. La formule « fréquentation % proximité - absence % éloignement » est donc littéralement un stock de besoins dont le sujet est une paire : même moteur que la faim, sauf que ce qui a faim est la paire.
4. De quoi ils parlent sort des poids du LOCUTEUR : parler de soi pèse selon le narcissisme, des voisins selon le caractère jaloux, du métier selon l'intelligence, de sa santé selon son mauvais état, de l'argent selon la caisse basse ; la pluie a un poids fixe. L'effet sur l'auditeur dépend du sujet : les monologues refroidissent (x0.5), les commérages rapprochent (x1.1).
5. La jalousie exige un tiers : loi structurelle, elle ne peut naître qu'en foyer de trois. Le tiers libre écarté encaisse 0.06 x caractère, l'occupé rumine 0.05 x caractère, le stock dégonfle de 0.0002/h.
6. La santé est un stock : drain génétique modulé par l'âge et par la condition de vie, refill par la condition de vie. Condition de vie = indicateur dynamique : 0.30 faim + 0.30 social + 0.25 caisse + 0.15 sommeil. On tombe malade sous un seuil qui dépend du physique ; la maladie interdit l'astreinte de travail ; on se rétablit au-dessus de 0.35.
7. Une cause sans mécanisme est refusée. Le sexe est affiché sans effet mécanique. Les maladies ne sont pas nommées : la santé est un stock drainé, pas une nosographie ; nommer contagion, cancer ou traumatique sera un travail ultérieur, avec leurs mécanismes.
8. Le temps d'observation appartient à la couche : trois jours suffisent au métabolisme, la sympathie et la maladie sont lentes, l'observation passe à neuf jours. Moteur inchangé : pas de dix minutes, pas de préemption.

## Le code

Le module complet, exécutable tel quel à côté des couches précédentes (adressage, besoins, foyers).

```py
# personnages.py — habiller les personnages : personnalité, santé, liens, et
# de quoi ils parlent quand ils discutent.
# Composition : le monde, les foyers et l'économie viennent de foyers.py ;
# ici on HABILLE les mêmes 48 personnes (mêmes noms, mêmes métiers, mêmes
# maisonnées) et on fait parler les mécanismes sociaux qui étaient muets.
#
# Principe directeur — une partie est TIRÉE, le reste ÉMERGE.
#   TIRÉ (les dispositions, à la naissance de la personne, sous-graines de
#   son adresse) : narcissisme, caractère jaloux, gènes (santé, intelligence,
#   charisme, physique), âge, sexe, éducation reçue.
#   ÉMERGE (aucune ligne ne les décide) : les sujets des conversations, la
#   sympathie entre deux personnes, les ruminations et rejets du jaloux, les
#   épisodes de maladie, les étiquettes amants / amis / froids.
#   Une étiquette n'est jamais tirée : c'est un seuil sur un stock qui a
#   émergé du jeu des règles.
#
# La formule d'intérêt « fréquentation % proximité - absence % éloignement »
# est EXACTEMENT un stock de besoins entre deux personnes : la SYMPATHIE est
# un stock de paire, rempli quand on partage du temps (recharges de
# cohabitation, discussions), vidé quand on est séparé (travail, horaires
# décalés). Même moteur que faim et soif ; la paire est le sujet du besoin.
#
# Le modèle factoriel demandé (intelligence = génétique % milieu % éducation,
# charisme = génétique % physique % habits, etc.) est gardé MAIS chaque
# composante est branchée sur un mécanisme distinct, sinon elle ne serait
# que du storytelling : le gène d'intelligence nourrit la compatibilité et
# le niveau d'étude ; le milieu EST la caisse initiale du foyer (pas un
# chiffre décoratif : la même valeur qui paie les repas) ; l'éducation
# nourrit le niveau d'étude, qui impose le métier minimum ; les habits
# dépendent de la richesse ; le physique fixe le seuil de maladie.
# Ce qui n'a pas de mécanisme est refusé : le sexe est affiché mais n'a
# aucun effet mécanique (aucune règle honnête ne l'utilise ici), les
# maladies nommées (contagieuses, cancer, traumatique) ne sont pas simulées
# — la santé est un stock drainé par le gène, l'âge et la condition de vie ;
# en nommer les causes sera un travail ultérieur.
#
# Moteur : pas fin 10 min, copie du moteur de foyers avec trois passes de
# plus par tick (paires, santé, jalousie). Pas de préemption.
# Durée d'observation : NEUF jours. Trois jours suffisent au métabolisme
# (faim, soif, travail) ; les liens, la jalousie et la maladie sont des
# phénomènes LENTS — une couche a son temps caractéristique, et le temps
# d'observation doit suivre la couche qu'on regarde.
DUREE_P = 216.0   # 9 jours

from adressage import enfant, tirage
from besoins import BESOINS, VERBES, PARAM, heure
from foyers import (foyers, G_VILLE, DUREE, TICK, COUT, BAS_ARGENT,
                    PLAFOND, SHIFT, TAUX, V_MARCHE, ART, V_CONJ,
                    BESOIN_DU_VERBE, ev, draine, duree_transaction, debut,
                    pas_action, pas_travail)

# ------------------------------------------------------------- [RECETTE]
# Sympathie (stock de paire, dans [0,1]) :
SYMP_COHAB   = 0.0040  # recharge/h quand les deux sont libres ensemble
SYMP_ABSENCE = 0.0015  # drain/h dès que l'un est ailleurs ou occupé
SYMP_GAIN    = 0.12    # gain par discussion partagée (modulé ci-dessous)
# Jalousie (stock de personne, dans [0,1]) :
JAL_RUMINE = 0.05      # par discussion vue de loin, x caractère jaloux
JAL_REJET  = 0.06      # par écartement libre (on n'a pas été choisi)
JAL_DECAY  = 0.0002    # léger dégonflement par heure
# Santé (stock de personne, dans [0,1]) :
SAN_REFILL = 0.0008    # recharge/h x condition de vie
SAN_MALADE = 0.10      # seuil de maladie, + fragilité physique
SAN_RETABL = 0.35      # santé qui lève l'épisode de maladie
# Étiquettes de paire (seuils sur la sympathie émergente) :
E_TIQUETTES = [(0.70, "amants"), (0.50, "amis"), (0.30, "se supportent"),
               (0.00, "brouillés")]

# Sujets de conversation : le poids dépend du locuteur, l'effet sur la
# sympathie dépend du sujet. Chaque ligne encode un fait social.
SUJETS = ["parle de lui", "parle des voisins", "parle du métier",
          "parle de sa santé", "parle d'argent",
          "parle de la pluie et du temps"]
SUJET_MULT = {"parle de lui": 0.5,       # les monologues refroidissent
              "parle des voisins": 1.1,  # les comméragas rapprochent
              "parle du métier": 1.0,
              "parle de sa santé": 0.8,  # ça inquiète
              "parle d'argent": 0.7,     # ça inquiète aussi
              "parle de la pluie et du temps": 1.0}

# Niveau d'étude : l'indice du métier est le minimum exigé, la chance
# d'aller plus loin vient de l'éducation reçue, du milieu et du gène.
ETUDES = ["aucune", "primaire", "apprentissage", "secondaire", "supérieure"]
REQUIS = {"artisan": 2, "commercant": 1, "magasinier": 0}

# ------------------------------------------------------------- habillage
def habiller(fs):
    """Ajoute aux membres des foyers leur habillage : traits tirés de
    sous-graines de leur propre adresse (mêmes personnes, nouvelles
    dimensions), attributs composés, paires de sympathie par foyer."""
    for f in fs:
        g_f = enfant(G_VILLE, ["cercle", "foyer", f["i"]])
        milieu = f["argent"]        # le milieu EST la caisse initiale
        f["paires"] = {}
        for p in f["membres"]:
            g_p = enfant(g_f, ["membre", p["i"]])
            p["g"] = g_p
            p["age"] = 18 + int(tirage(g_p, ["age"]) * 57)      # 18 à 74 ans
            p["sexe"] = "F" if tirage(g_p, ["sexe"]) < 0.5 else "H"
            p["narcissisme"] = tirage(g_p, ["personnalite", "narcissisme"])
            p["jaloux0"] = tirage(g_p, ["caractere", "jalousie"])
            g_int = tirage(g_p, ["gene", "intel"])
            g_san = tirage(g_p, ["gene", "sante"])
            g_cha = tirage(g_p, ["gene", "charisme"])
            g_phy = tirage(g_p, ["gene", "physique"])
            p["education"] = tirage(g_p, ["education"])
            # niveau d'étude : minimum du métier + chance scolaire
            chance = 0.40 * p["education"] + 0.35 * milieu + 0.25 * g_int
            p["etudes"] = min(4, REQUIS[p["metier"]] + int(chance * 2.2))
            p["intelligence"] = (0.45 * g_int + 0.35 * milieu
                                 + 0.20 * (p["etudes"] / 4.0))
            age_n = (p["age"] - 18) / 57.0
            p["physique"] = 0.60 * g_phy + 0.30 * (1.0 - age_n) + 0.10 * milieu
            habits = tirage(g_p, ["habits"]) * (0.5 + 0.5 * milieu)
            p["charisme"] = 0.40 * g_cha + 0.35 * p["physique"] + 0.25 * habits
            p["sante"] = 0.70 + 0.25 * g_san
            p["drain_sante"] = 0.0004 + 0.0010 * (1.0 - g_san)
            p["malade"] = False
            p["nmaladie"] = 0
            p["dit_astreinte"] = False
            p["jalousie"] = 0.15 * p["jaloux0"]
            p["nrumine"] = 0
            p["nrejet"] = 0
            p["mes_sujets"] = {s: 0 for s in SUJETS}
        # paires de sympathie (première impression tirée de l'adresse)
        for i in range(len(f["membres"])):
            for j in range(i + 1, len(f["membres"])):
                g_pair = enfant(g_f, ["paire", i, j])
                f["paires"][(i, j)] = {"symp": 0.35 + tirage(g_pair, ["symp0"]) * 0.30}

def paire(f, p, q):
    """Le stock de paire entre deux membres (clé (min,max) des indices)."""
    i, j = sorted((p["i"], q["i"]))
    return f["paires"][(i, j)]

def symp(f, p, q):
    return paire(f, p, q)["symp"]

def compat(p, q):
    """Compatibilité de deux personnes : on se lie avec ses semblables.
    Différences d'intelligence, d'étude, d'âge [RECETTE calibrable]."""
    return max(0.0, 1.0 - 0.5 * abs(p["intelligence"] - q["intelligence"])
               - 0.3 * abs(p["etudes"] - q["etudes"]) / 4.0
               - 0.2 * abs(p["age"] - q["age"]) / 57.0)

def condition_de_vie(p, f):
    """Indicateur DYNAMIQUE, recalculé au dernier état : nourriture, vie
    sociale, richesse, repos. Émergent : personne ne le tire."""
    return (0.30 * p["stocks"]["faim"] + 0.30 * p["stocks"]["social"]
            + 0.25 * f["argent"] / PLAFOND + 0.15 * p["stocks"]["sommeil"])

def choisir_sujet(p, f):
    """Le sujet d'une discussion, tiré des poids du LOCUTEUR : ce dont on
    parle dit qui on est (narcissique, jaloux, intellectuel, malade, fauché,
    ou sous la pluie). Départage déterministe par tirage numéroté."""
    w = [0.5 + 1.5 * p["narcissisme"],
         0.5 + 1.2 * p["jaloux0"],
         0.5 + 1.4 * p["intelligence"],
         0.3 + 1.5 * (1.0 - p["sante"]),
         0.3 + 1.5 * (1.0 - f["argent"] / PLAFOND),
         1.0]
    r = tirage(p["g"], ["sujet", p["compteur"]["discuter"]]) * sum(w)
    for s, x in zip(SUJETS, w):
        if r < x:
            return s
        r -= x
    return SUJETS[-1]

# ------------------------------------------------------- moteur (copié + étendu)
def declenche(p, f, b, t0):
    """Le besoin b passe sous son seuil bas : le membre agit. Branche
    étendue : le social choisit son partenaire (le libre qu'on apprécie le
    plus), tire un sujet, paie la sympathie, et réveille la jalousie des
    témoins occupés ou des écartés."""
    verbe = VERBES[b]
    p["famine"] = False          # un besoin satisfaisable lève la famine
    if b == "social":
        libres = [q for q in f["membres"] if q is not p and q["action"] is None]
        if libres:
            part = max(libres, key=lambda q: (symp(f, p, q), -q["i"]))
            su = choisir_sujet(p, f)
            p["mes_sujets"][su] += 1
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
            # sympathie : compatibilité x charisme moyen x effet du sujet
            mult = SUJET_MULT[su] * (0.7 + 0.6 * (p["charisme"] + part["charisme"]) / 2.0)
            paire(f, p, part)["symp"] = min(
                1.0, symp(f, p, part) + SYMP_GAIN * compat(p, part) * mult)
            # la jalousie des tiers : les occupés ruminent, les libres écartés encaissent
            for q in f["membres"]:
                if q is p or q is part:
                    continue
                if q["action"] is None:
                    q["jalousie"] += JAL_REJET * q["jaloux0"]
                    q["nrejet"] += 1
                    ev(q, t0, "écarté de la discussion, sur le pas de la porte "
                       "(%s a préféré %s) ; jalousie %.2f"
                       % (p["nom"], part["nom"], q["jalousie"]))
                elif q["action"]["verbe"] != "dort":
                    q["jalousie"] += JAL_RUMINE * q["jaloux0"]
                    q["nrumine"] += 1
                    vq = q["action"]["verbe"]
                    conj = {"travail": "travaille",
                            "discuter": "discute"}.get(vq, V_CONJ.get(vq, vq))
                    ev(q, t0, "%s pendant que %s et %s discutent ; jalousie %.2f"
                       % (conj, p["nom"], part["nom"], q["jalousie"]))
        else:
            ev(p, t0, "discute seul, sur le pas de la porte")
            p["nsolo"] += 1
    elif b == "sommeil":
        ch = p["chambre"]
        ev(p, t0, "dort, dans %s (%.1f m2)"
           % (ART.get(ch["nom"], "la pièce principale"), ch["aire"]))
    else:                        # faim, soif : à la cuisine, payé à la fin
        cu = f["cuisine"]
        ev(p, t0, V_CONJ[verbe] + ", dans %s (%.1f m2)"
           % (ART.get(cu["nom"], "la pièce principale"), cu["aire"]))
    debut(p, t0, verbe, duree_transaction(p, b))

def pas_veille(p, f, dt, t0):
    """Copie de foyers.pas_veille, appelant la branche sociale étendue."""
    draine(p, dt, t0 + dt)
    for b in p["prio"]:
        if p["stocks"][b] > PARAM[b]["bas"]:
            continue
        verbe = VERBES[b]
        if b in ("faim", "soif") and f["argent"] < COUT[verbe] - 1e-12:
            if not p["famine"]:
                p["famine"] = True
                p["nfamine"] += 1
                ev(p, t0, "famine : plus d'argent pour " + verbe)
            continue
        declenche(p, f, b, t0)
        return

def pas_sante(f, dt, t0):
    """Santé de tous les membres : drain génétique modulé par l'âge et la
    condition de vie, refill par la condition de vie. L'épisode de maladie
    (une fois par passage sous le seuil) interdit l'astreinte de travail."""
    for p in f["membres"]:
        cv = condition_de_vie(p, f)
        p["cond_vie"] = cv
        age_sur = (p["age"] - 52) / 22.0
        v = (p["sante"]
             - p["drain_sante"] * (1.0 + 0.8 * (1.0 - cv))
               * (1.0 + max(0.0, age_sur)) * dt
             + SAN_REFILL * cv * dt)
        seuil = SAN_MALADE + 0.10 * (1.0 - p["physique"])
        if v < seuil and not p["malade"]:
            p["malade"] = True
            p["nmaladie"] += 1
            ev(p, t0 + dt, "tombe malade (santé %.2f)" % max(0.0, v))
        elif p["malade"] and v > SAN_RETABL:
            p["malade"] = False
            p["dit_astreinte"] = False
            ev(p, t0 + dt, "se rétablit (santé %.2f)" % v)
        p["sante"] = max(0.0, v)

def pas_paires(f, dt, t0):
    """La sympathie de chaque paire : recharge quand les deux sont libres
    ensemble (la fréquentation), drain dès que l'un est ailleurs ou occupé
    (l'absence). C'est la formule d'intérêt, en stock."""
    ms = f["membres"]
    for (i, j), pa in f["paires"].items():
        if ms[i]["action"] is None and ms[j]["action"] is None:
            pa["symp"] = min(1.0, pa["symp"] + SYMP_COHAB * dt)
        else:
            pa["symp"] = max(0.0, pa["symp"] - SYMP_ABSENCE * dt)
    for p in ms:                 # léger dégonflement de la jalousie
        p["jalousie"] = max(0.0, p["jalousie"] - JAL_DECAY * dt)

def pas_foyer(f, dt, t0):
    """Copie de foyers.pas_foyer, étendue : les malades ne partent pas en
    astreinte (l'astreinte saute au suivant, ou à personne), et chaque tick
    fait vivre les paires et la santé."""
    for p in f["membres"]:
        if p["action"] is not None:
            pas_action(p, f, dt, t0)
        else:
            pas_veille(p, f, dt, t0)
    if f["argent"] <= BAS_ARGENT:
        libres = [q for q in f["membres"]
                  if q["action"] is None and not q["malade"]]
        if libres:
            q = max(libres, key=lambda q: (q["stocks"]["sommeil"], -q["i"]))
            debut(q, t0, "travail", 2 * q["t_traj"] + SHIFT)
            ev(q, t0, "part travailler : %s du %s (%d m à pied, shift de %d h)"
               % (q["metier"], q["lieu"], round(q["t_traj"] * V_MARCHE), SHIFT))
        else:                    # caisse basse, seuls des malades sont libres
            for q in f["membres"]:
                if q["action"] is None and q["malade"] and not q["dit_astreinte"]:
                    q["dit_astreinte"] = True
                    ev(q, t0, "malade : ne peut pas partir travailler "
                       "(la caisse attendra)")
    pas_paires(f, dt, t0)
    pas_sante(f, dt, t0)

def simulation(fs, duree=DUREE_P):
    """Mêmes ticks que foyers, passes sociales et sanitaires en plus.
    Ordre fixe (foyers par indice, membres par indice) : rejouable."""
    for i in range(int(round(duree / TICK))):
        t0 = i * TICK
        for f in fs:
            pas_foyer(f, TICK, t0)

def etiquette(s):
    for seuil, nom in E_TIQUETTES:
        if s >= seuil:
            return nom
    return E_TIQUETTES[-1][1]

# ------------------------------------------------------------------ rendus
def journal(f, duree_j=24.0):
    """Le journal d'un foyer, toutes entrées fusionnées et triées."""
    entrees = []
    for p in f["membres"]:
        for k, (t, hms, quoi) in enumerate(p["log"]):
            if t < duree_j:
                entrees.append((t, p["i"], k, p["nom"], hms, quoi))
    return sorted(entrees)

# --------------------------------------------------------------------- main
if __name__ == "__main__":
    il, rues, fs, lieux = foyers()
    habiller(fs)
    simulation(fs, DUREE_P)
    pers = [p for f in fs for p in f["membres"]]

    # --- 1. le quartier, habillé -------------------------------------------
    print("Îlot (%d,%d) — %d foyers, %d personnes, habillées :"
          % (il["i"], il["j"], len(fs), len(pers)))
    ages = [p["age"] for p in pers]
    print("  âges : %d à %d ans ; %d femmes, %d hommes"
          % (min(ages), max(ages),
             sum(1 for p in pers if p["sexe"] == "F"),
             sum(1 for p in pers if p["sexe"] == "H")))
    for nom, cle in [("narcissisme", "narcissisme"),
                     ("caractère jaloux", "jaloux0"),
                     ("intelligence", "intelligence"),
                     ("charisme", "charisme"),
                     ("physique", "physique")]:
        xs = [p[cle] for p in pers]
        print("  %-17s : %.2f à %.2f, moyenne %.2f"
              % (nom, min(xs), max(xs), sum(xs) / len(xs)))
    ec = {}
    for p in pers:
        ec[ETUDES[p["etudes"]]] = ec.get(ETUDES[p["etudes"]], 0) + 1
    print("  niveaux d'étude :", ", ".join("%s %d" % kv for kv in sorted(ec.items())))

    print("\nFiches du quartier (48 personnes) :")
    for f in fs:
        for p in f["membres"]:
            print("  %-18s ét. %d : %-13s %s %2d ans %-10s études %-12s "
                  "narc %.2f jal %.2f int %.2f cha %.2f phy %.2f"
                  % (f["adresse"], f["n"], p["nom"], p["sexe"], p["age"],
                     p["metier"], ETUDES[p["etudes"]], p["narcissisme"],
                     p["jaloux0"], p["intelligence"], p["charisme"],
                     p["physique"]))

    # --- 2. journal d'un foyer de trois, jour 1 ----------------------------
    fj = next(f for f in fs if len(f["membres"]) == 3)
    print("\nJournal du foyer au %s, étage %d (jour 1) — %s :"
          % (fj["adresse"], fj["n"],
             ", ".join(p["nom"] for p in fj["membres"])))
    for t, i, k, nom, hms, quoi in journal(fj):
        print("  %-8s %-13s %s" % (hms, nom, quoi))

    # --- 2bis. le fil social du même foyer, neuf jours durant --------------
    print("\nFil social du même foyer (9 jours : discussions, sujets, "
          "jalousie, maladie) :")
    fil = []
    for p in fj["membres"]:
        for k, (t, hms, quoi) in enumerate(p["log"]):
            if ("discute avec" in quoi or "écarté" in quoi
                    or "jalousie" in quoi or "malade" in quoi
                    or "rétablit" in quoi):
                fil.append((t, p["i"], k, p["nom"], hms, quoi))
    for t, i, k, nom, hms, quoi in sorted(fil):
        print("  %-8s %-13s %s" % (hms, nom, quoi))

    # --- 3. relations au bout des trois jours ------------------------------
    print("\nRelations au bout des neuf jours (par foyer) :")
    for f in fs:
        ms = f["membres"]
        if len(ms) == 1:
            print("  %-18s ét. %d : %s vit seul (aucune paire)"
                  % (f["adresse"], f["n"], ms[0]["nom"]))
            continue
        for (i, j), pa in sorted(f["paires"].items()):
            print("  %-18s ét. %d : %s–%s : sympathie %.2f (%s)"
                  % (f["adresse"], f["n"], ms[i]["nom"], ms[j]["nom"],
                     pa["symp"], etiquette(pa["symp"])))
        if len(ms) == 3:
            print("      jalousies : %s"
                  % ", ".join("%s %.2f" % (p["nom"], p["jalousie"])
                              for p in ms))

    # --- 4. de quoi ils parlent --------------------------------------------
    npart = sum(p["npartage"] for p in pers)
    print("\nDe quoi ils parlent (%d discussions, %d participations, 9 jours) :"
          % (npart // 2, npart))
    tot = {s: sum(p["mes_sujets"][s] for p in pers) for s in SUJETS}
    for s, n in sorted(tot.items(), key=lambda kv: -kv[1]):
        print("  %-31s %2d  (%3d%% des sujets)"
              % (s, n, round(100.0 * n / max(1, sum(tot.values())))))
    foyer_de = {id(p): f for f in fs for p in f["membres"]}
    def attendu_de_lui(p):
        """Part théorique du sujet « parle de lui » d'après les poids du
        locuteur (état final : approximation assumée)."""
        f = foyer_de[id(p)]
        w = [0.5 + 1.5 * p["narcissisme"], 0.5 + 1.2 * p["jaloux0"],
             0.5 + 1.4 * p["intelligence"], 0.3 + 1.5 * (1.0 - p["sante"]),
             0.3 + 1.5 * (1.0 - f["argent"] / PLAFOND), 1.0]
        return w[0] / sum(w)
    # agrégé : attendu (poids des locuteurs) contre observé, sur toutes
    # les discussions du quartier ; les locuteurs solitaires n'en ont aucune.
    att_glb = sum(attendu_de_lui(p) * sum(p["mes_sujets"].values())
                  for p in pers) / max(1, sum(tot.values()))
    print("  « parle de lui » : attendu %d%% (poids des locuteurs), "
          "observé %d%% (%d/%d)"
          % (round(100.0 * att_glb),
             round(100.0 * tot["parle de lui"] / max(1, sum(tot.values()))),
             tot["parle de lui"], sum(tot.values())))
    multi = [p for f in fs if len(f["membres"]) > 1 for p in f["membres"]]
    par_narc = sorted(multi, key=lambda p: -p["narcissisme"])
    for lbl, g in [("les cinq plus narcissiques (qui cohabitent)", par_narc[:5]),
                   ("les cinq moins narcissiques (qui cohabitent)", par_narc[-5:])]:
        n = sum(p["mes_sujets"]["parle de lui"] for p in g)
        d = sum(sum(p["mes_sujets"].values()) for p in g)
        att = sum(attendu_de_lui(p) for p in g) / len(g)
        obs = "observé %d%% (%d/%d)" % (round(100.0 * n / d) if d else 0, n, d)
        print("  %-41s : attendu %d%%, %s"
              % (lbl, round(100.0 * att), obs))
    # la jalousie exige un tiers : elle ne peut naître qu'en foyer de trois
    trios = [p for f in fs if len(f["membres"]) == 3 for p in f["membres"]]
    nr = sum(p["nrumine"] for p in pers)
    nt = sum(p["nrejet"] for p in pers)
    print("  ruminations et rejets : %d et %d, tous en foyer de trois "
          "(%d concernés)" % (nr, nt, len(trios)))
    par_jal = sorted(trios, key=lambda p: -p["jaloux0"])
    for lbl, g in [("les cinq triotes au caractère le plus jaloux", par_jal[:5]),
                   ("les cinq triotes les moins jaloux", par_jal[-5:])]:
        print("  %-41s : jalousie moyenne %.2f, %d ruminations, %d rejets"
              % (lbl, sum(p["jalousie"] for p in g) / len(g),
                 sum(p["nrumine"] for p in g),
                 sum(p["nrejet"] for p in g)))
    pj = max(pers, key=lambda p: p["jalousie"])
    print("  jalousie maximale : %s %.2f (caractère %.2f, %d ruminations, "
          "%d rejets)" % (pj["nom"], pj["jalousie"], pj["jaloux0"],
                          pj["nrumine"], pj["nrejet"]))

    # --- 5. santé ------------------------------------------------------------
    episodes = [(t, p["nom"], q) for p in pers for (t, h, q) in p["log"]
                if q.startswith("tombe malade")]
    print("\nSanté (9 jours) :")
    print("  épisodes de maladie : %d ; malades au dernier tick : %d"
          % (sum(p["nmaladie"] for p in pers),
             sum(1 for p in pers if p["malade"])))
    for t, nom, q in sorted(episodes):
        j, hm = heure(t)
        print("  j%d %s %-13s %s" % (j, hm, nom, q))
    cvs = [p["cond_vie"] for p in pers]
    print("  condition de vie au dernier tick : %.2f en moyenne (%.2f à %.2f)"
          % (sum(cvs) / len(cvs), min(cvs), max(cvs)))
    print("  santé finale : %.2f en moyenne (%.2f à %.2f)"
          % (sum(p["sante"] for p in pers) / len(pers),
             min(p["sante"] for p in pers),
             max(p["sante"] for p in pers)))

    # --- 5bis. une histoire que personne n'a écrite -----------------------
    if episodes:
        mal = next(p for p in pers if p["nmaladie"])
        fm = next(f for f in fs if mal in f["membres"])
        print("\nUne histoire que personne n'a écrite : le malade et son foyer :")
        print("  %s, %d ans, %s, drain génétique de santé %.4f/h, "
              "au %s ét. %d :" % (mal["nom"], mal["age"], mal["metier"],
                                  mal["drain_sante"], fm["adresse"], fm["n"]))
        for t, hms, q in mal["log"]:
            if ("malade" in q or "rétablit" in q or q.startswith("famine")
                    or q.startswith("épuisement") or "ne peut pas" in q):
                print("  %-8s %-13s %s" % (hms, mal["nom"], q))
        print("  pendant ce temps, le foyer :")
        for p in fm["membres"]:
            print("    %-13s %2d shifts (%3.0f h), %d épuis., %d famine ; "
                  "santé %.2f" % (p["nom"], p["compteur"]["travail"],
                                  p["heures"],
                                  sum(1 for e in p["log"]
                                      if e[2].startswith("épuisement")),
                                  p["nfamine"], p["sante"]))
        print("    caisse finale : %.2f" % fm["argent"])

    # --- 6. ce que la couche du dessous est devenue ------------------------
    print("\nCouche foyers, sur neuf jours (la maladie y laisse des traces) :")
    print("  %d shifts, %.0f h de shift, %d épuisements, %d famines"
          % (sum(p["compteur"]["travail"] for p in pers),
             sum(p["heures"] for p in pers),
             sum(1 for p in pers for e in p["log"]
                 if e[2].startswith("épuisement")),
             sum(p["nfamine"] for p in pers)))

    # --- 7. reproductibilité -------------------------------------------------
    il2, rues2, fs2, lieux2 = foyers()
    habiller(fs2)
    simulation(fs2, DUREE_P)
    ok = (il == il2 and rues == rues2 and fs == fs2 and lieux == lieux2)
    print("\nReproductibilité (recalcul complet du monde et des 9 jours) :", ok)
```

## L'exécution (sortie réelle, non tronquée)

Graine 1379, neuf jours, sortie intégrale.

```txt
Îlot (5,1) — 27 foyers, 48 personnes, habillées :
  âges : 20 à 74 ans ; 23 femmes, 25 hommes
  narcissisme       : 0.02 à 0.99, moyenne 0.49
  caractère jaloux  : 0.05 à 0.98, moyenne 0.55
  intelligence      : 0.21 à 0.83, moyenne 0.54
  charisme          : 0.18 à 0.78, moyenne 0.49
  physique          : 0.12 à 0.83, moyenne 0.46
  niveaux d'étude : apprentissage 12, aucune 4, primaire 18, secondaire 14

Fiches du quartier (48 personnes) :
  1 rue Bangeut      ét. 1 : Mouncaijanl   F 73 ans commercant études apprentissage narc 0.48 jal 0.18 int 0.61 cha 0.21 phy 0.26
  1 rue Bangeut      ét. 2 : Cumenc        F 22 ans artisan    études apprentissage narc 0.46 jal 0.44 int 0.49 cha 0.66 phy 0.61
  3 rue Bangeut      ét. 1 : Traisjairuc   F 65 ans magasinier études primaire     narc 0.88 jal 0.97 int 0.26 cha 0.50 phy 0.14
  3 rue Bangeut      ét. 2 : Mostif        H 50 ans magasinier études primaire     narc 0.38 jal 0.31 int 0.47 cha 0.74 phy 0.76
  3 rue Bangeut      ét. 3 : Preuscal      F 21 ans artisan    études secondaire   narc 0.06 jal 0.85 int 0.56 cha 0.58 phy 0.55
  3 rue Bangeut      ét. 3 : Nordrorgail   F 50 ans artisan    études apprentissage narc 0.09 jal 0.70 int 0.53 cha 0.45 phy 0.42
  3 rue Bangeut      ét. 4 : Sesfousgros   H 74 ans magasinier études primaire     narc 0.24 jal 0.09 int 0.47 cha 0.37 phy 0.34
  3 rue Bangeut      ét. 4 : Bourzensbenx  H 61 ans commercant études primaire     narc 0.61 jal 0.97 int 0.58 cha 0.25 phy 0.26
  5 rue Bangeut      ét. 1 : Feuzuf        F 63 ans magasinier études primaire     narc 0.91 jal 0.49 int 0.63 cha 0.37 phy 0.59
  5 rue Bangeut      ét. 2 : Raiveuc       F 20 ans magasinier études primaire     narc 0.72 jal 0.96 int 0.78 cha 0.75 phy 0.54
  7 rue Bangeut      ét. 1 : Fergen        F 60 ans commercant études primaire     narc 0.06 jal 0.89 int 0.64 cha 0.18 phy 0.30
  7 rue Bangeut      ét. 2 : Muldrolvous   H 23 ans magasinier études primaire     narc 0.27 jal 0.31 int 0.64 cha 0.58 phy 0.71
  7 rue Bangeut      ét. 2 : Logrour       F 29 ans artisan    études secondaire   narc 0.28 jal 0.41 int 0.83 cha 0.63 phy 0.73
  9 rue Bangeut      ét. 1 : Sailpinzour   F 56 ans magasinier études primaire     narc 0.40 jal 0.64 int 0.68 cha 0.51 phy 0.58
  9 rue Bangeut      ét. 1 : Nailzelfo     F 74 ans commercant études apprentissage narc 0.52 jal 0.11 int 0.56 cha 0.39 phy 0.12
  9 rue Bangeut      ét. 1 : Proultrail    H 44 ans artisan    études secondaire   narc 0.77 jal 0.86 int 0.69 cha 0.75 phy 0.77
  9 rue Bangeut      ét. 2 : Baiszanjent   F 49 ans commercant études primaire     narc 0.52 jal 0.70 int 0.40 cha 0.55 phy 0.61
  2 avenue Vaizans   ét. 1 : Renrklaisbon  F 55 ans magasinier études aucune       narc 0.99 jal 0.15 int 0.21 cha 0.69 phy 0.75
  2 avenue Vaizans   ét. 2 : Neujatreuf    H 57 ans magasinier études aucune       narc 0.53 jal 0.88 int 0.24 cha 0.50 phy 0.35
  2 avenue Vaizans   ét. 3 : Mangrouf      F 59 ans artisan    études apprentissage narc 0.64 jal 0.36 int 0.36 cha 0.59 phy 0.72
  2 avenue Vaizans   ét. 3 : Nantri        H 48 ans magasinier études aucune       narc 0.85 jal 0.53 int 0.32 cha 0.33 phy 0.24
  2 avenue Vaizans   ét. 3 : Seveux        H 68 ans magasinier études primaire     narc 0.19 jal 0.15 int 0.36 cha 0.34 phy 0.51
  2 avenue Vaizans   ét. 4 : Zordessif     H 29 ans magasinier études primaire     narc 0.35 jal 0.57 int 0.53 cha 0.54 phy 0.67
  2 avenue Vaizans   ét. 4 : Laipol        H 69 ans artisan    études secondaire   narc 0.24 jal 0.60 int 0.80 cha 0.47 phy 0.12
  2 avenue Vaizans   ét. 4 : Zannann       F 25 ans artisan    études apprentissage narc 0.45 jal 0.35 int 0.45 cha 0.64 phy 0.38
  4 avenue Vaizans   ét. 1 : Danjenncair   H 65 ans artisan    études secondaire   narc 0.48 jal 0.10 int 0.75 cha 0.34 phy 0.15
  4 avenue Vaizans   ét. 2 : Treussas      F 73 ans commercant études primaire     narc 0.09 jal 0.86 int 0.39 cha 0.34 phy 0.29
  4 avenue Vaizans   ét. 2 : Jeulninveul   H 41 ans artisan    études secondaire   narc 0.87 jal 0.23 int 0.48 cha 0.51 phy 0.83
  4 avenue Vaizans   ét. 3 : Cizit         H 36 ans magasinier études primaire     narc 0.33 jal 0.97 int 0.60 cha 0.48 phy 0.29
  4 avenue Vaizans   ét. 3 : Greunsanlroun F 55 ans artisan    études secondaire   narc 0.50 jal 0.42 int 0.79 cha 0.52 phy 0.26
  4 avenue Vaizans   ét. 3 : Bilgrux       F 73 ans magasinier études aucune       narc 0.10 jal 0.95 int 0.44 cha 0.41 phy 0.26
  4 avenue Vaizans   ét. 4 : Peugot        H 27 ans artisan    études secondaire   narc 0.30 jal 0.84 int 0.33 cha 0.24 phy 0.51
  4 avenue Vaizans   ét. 5 : Lenzo         H 71 ans commercant études apprentissage narc 0.67 jal 0.38 int 0.63 cha 0.58 phy 0.65
  4 avenue Vaizans   ét. 5 : Grousaize     H 48 ans commercant études primaire     narc 0.84 jal 0.64 int 0.47 cha 0.78 phy 0.64
  4 avenue Vaizans   ét. 5 : Denrgat       F 55 ans commercant études apprentissage narc 0.84 jal 0.05 int 0.65 cha 0.63 phy 0.28
  6 avenue Vaizans   ét. 1 : Kluspain      F 26 ans artisan    études secondaire   narc 0.34 jal 0.73 int 0.52 cha 0.44 phy 0.42
  6 avenue Vaizans   ét. 2 : Klailol       H 22 ans artisan    études secondaire   narc 0.57 jal 0.62 int 0.70 cha 0.62 phy 0.52
  6 avenue Vaizans   ét. 2 : Tesklouslais  F 22 ans magasinier études primaire     narc 0.49 jal 0.22 int 0.59 cha 0.31 phy 0.68
  6 avenue Vaizans   ét. 2 : Zeunlinrec    F 73 ans artisan    études secondaire   narc 0.84 jal 0.98 int 0.62 cha 0.34 phy 0.34
  6 avenue Vaizans   ét. 3 : Martron       H 72 ans magasinier études primaire     narc 0.72 jal 0.47 int 0.67 cha 0.57 phy 0.65
  6 avenue Vaizans   ét. 4 : Dutrilpranl   H 36 ans artisan    études apprentissage narc 0.43 jal 0.87 int 0.56 cha 0.58 phy 0.45
  6 avenue Vaizans   ét. 4 : Drensfanf     F 62 ans artisan    études secondaire   narc 0.23 jal 0.89 int 0.42 cha 0.72 phy 0.56
  8 avenue Vaizans   ét. 1 : Feurdrit      H 54 ans commercant études apprentissage narc 0.84 jal 0.89 int 0.78 cha 0.34 phy 0.23
  8 avenue Vaizans   ét. 1 : Lobenx        H 65 ans artisan    études secondaire   narc 0.60 jal 0.15 int 0.67 cha 0.34 phy 0.48
  8 avenue Vaizans   ét. 1 : Vanngorbouc   H 35 ans commercant études apprentissage narc 0.73 jal 0.14 int 0.47 cha 0.60 phy 0.53
  8 avenue Vaizans   ét. 2 : Druzenl       H 66 ans artisan    études secondaire   narc 0.39 jal 0.85 int 0.34 cha 0.40 phy 0.30
  8 avenue Vaizans   ét. 2 : Donpis        H 34 ans commercant études apprentissage narc 0.02 jal 0.06 int 0.55 cha 0.52 phy 0.45
  8 avenue Vaizans   ét. 2 : Leunlal       H 63 ans magasinier études primaire     narc 0.28 jal 0.68 int 0.57 cha 0.44 phy 0.46

Journal du foyer au 9 rue Bangeut, étage 1 (jour 1) — Sailpinzour, Nailzelfo, Proultrail :
  j1 01:00 Sailpinzour   mange, dans la cuisine (22.2 m2)
  j1 01:55 Sailpinzour   termine de manger
  j1 02:40 Proultrail    mange, dans la cuisine (22.2 m2)
  j1 03:34 Proultrail    termine de manger
  j1 03:50 Sailpinzour   boit, dans la cuisine (22.2 m2)
  j1 03:50 Proultrail    boit, dans la cuisine (22.2 m2)
  j1 04:00 Nailzelfo     boit, dans la cuisine (22.2 m2)
  j1 04:35 Sailpinzour   termine de boire
  j1 04:36 Proultrail    termine de boire
  j1 04:45 Nailzelfo     termine de boire
  j1 05:20 Nailzelfo     mange, dans la cuisine (22.2 m2)
  j1 06:10 Sailpinzour   part travailler : magasinier du 5 avenue Vaizans (42 m à pied, shift de 8 h)
  j1 06:14 Nailzelfo     termine de manger
  j1 06:20 Proultrail    part travailler : artisan du 10 rue Bangeut (19 m à pied, shift de 8 h)
  j1 06:40 Nailzelfo     dort, dans la chambre (25.9 m2)
  j1 08:40 Sailpinzour   déjeune sur place, au travail
  j1 09:51 Nailzelfo     termine de dormir
  j1 10:00 Nailzelfo     boit, dans la cuisine (22.2 m2)
  j1 10:20 Proultrail    déjeune sur place, au travail
  j1 10:54 Nailzelfo     termine de boire
  j1 12:50 Nailzelfo     mange, dans la cuisine (22.2 m2)
  j1 13:45 Nailzelfo     termine de manger
  j1 14:20 Sailpinzour   rentre du travail (7.8 h de shift) ; boit un grand verre d'eau
  j1 14:20 Sailpinzour   mange, dans la cuisine (22.2 m2)
  j1 14:30 Proultrail    rentre du travail (7.8 h de shift) ; boit un grand verre d'eau
  j1 14:30 Proultrail    mange, dans la cuisine (22.2 m2)
  j1 15:00 Nailzelfo     boit, dans la cuisine (22.2 m2)
  j1 15:16 Sailpinzour   termine de manger
  j1 15:20 Sailpinzour   dort, dans la chambre (27.7 m2)
  j1 15:26 Proultrail    termine de manger
  j1 15:30 Proultrail    dort, dans la chambre (27.7 m2)
  j1 15:45 Nailzelfo     termine de boire
  j1 18:32 Sailpinzour   termine de dormir
  j1 18:45 Proultrail    termine de dormir
  j1 19:30 Sailpinzour   boit, dans la cuisine (22.2 m2)
  j1 19:40 Proultrail    boit, dans la cuisine (22.2 m2)
  j1 19:50 Nailzelfo     boit, dans la cuisine (22.2 m2)
  j1 20:15 Sailpinzour   termine de boire
  j1 20:25 Proultrail    termine de boire
  j1 20:35 Nailzelfo     termine de boire
  j1 20:40 Nailzelfo     mange, dans la cuisine (22.2 m2)
  j1 21:37 Nailzelfo     termine de manger
  j1 21:50 Sailpinzour   mange, dans la cuisine (22.2 m2)
  j1 22:00 Proultrail    mange, dans la cuisine (22.2 m2)
  j1 22:40 Sailpinzour   part travailler : magasinier du 5 avenue Vaizans (42 m à pied, shift de 8 h)
  j1 22:45 Sailpinzour   termine de manger
  j1 22:50 Proultrail    part travailler : artisan du 10 rue Bangeut (19 m à pied, shift de 8 h)
  j1 22:55 Proultrail    termine de manger
  j1 23:00 Nailzelfo     part travailler : commercant du 4 avenue Vaizans (29 m à pied, shift de 8 h)

Fil social du même foyer (9 jours : discussions, sujets, jalousie, maladie) :
  j4 09:30 Sailpinzour   discute avec Proultrail : écoute parle de sa santé, dans le séjour (32.1 m2)
  j4 09:30 Nailzelfo     écarté de la discussion, sur le pas de la porte (Proultrail a préféré Sailpinzour) ; jalousie 0.01
  j4 09:30 Proultrail    discute avec Sailpinzour : parle de sa santé, dans le séjour (32.1 m2)
  j5 18:50 Sailpinzour   discute avec Nailzelfo : écoute parle du métier, dans le séjour (32.1 m2)
  j5 18:50 Nailzelfo     discute avec Sailpinzour : parle du métier, dans le séjour (32.1 m2)
  j5 18:50 Proultrail    travaille pendant que Nailzelfo et Sailpinzour discutent ; jalousie 0.15
  j6 02:30 Sailpinzour   boit pendant que Proultrail et Nailzelfo discutent ; jalousie 0.10
  j6 02:30 Nailzelfo     discute avec Proultrail : écoute parle des voisins, dans le séjour (32.1 m2)
  j6 02:30 Proultrail    discute avec Nailzelfo : parle des voisins, dans le séjour (32.1 m2)
  j7 23:30 Sailpinzour   discute avec Proultrail : écoute parle du métier, dans le séjour (32.1 m2)
  j7 23:30 Nailzelfo     discute pendant que Proultrail et Sailpinzour discutent ; jalousie 0.01
  j7 23:30 Proultrail    discute avec Sailpinzour : parle du métier, dans le séjour (32.1 m2)

Relations au bout des neuf jours (par foyer) :
  1 rue Bangeut      ét. 1 : Mouncaijanl vit seul (aucune paire)
  1 rue Bangeut      ét. 2 : Cumenc vit seul (aucune paire)
  3 rue Bangeut      ét. 1 : Traisjairuc vit seul (aucune paire)
  3 rue Bangeut      ét. 2 : Mostif vit seul (aucune paire)
  3 rue Bangeut      ét. 3 : Preuscal–Nordrorgail : sympathie 0.60 (amis)
  3 rue Bangeut      ét. 4 : Sesfousgros–Bourzensbenx : sympathie 0.96 (amants)
  5 rue Bangeut      ét. 1 : Feuzuf vit seul (aucune paire)
  5 rue Bangeut      ét. 2 : Raiveuc vit seul (aucune paire)
  7 rue Bangeut      ét. 1 : Fergen vit seul (aucune paire)
  7 rue Bangeut      ét. 2 : Muldrolvous–Logrour : sympathie 0.85 (amants)
  9 rue Bangeut      ét. 1 : Sailpinzour–Nailzelfo : sympathie 0.49 (se supportent)
  9 rue Bangeut      ét. 1 : Sailpinzour–Proultrail : sympathie 0.68 (amis)
  9 rue Bangeut      ét. 1 : Nailzelfo–Proultrail : sympathie 0.45 (se supportent)
      jalousies : Sailpinzour 0.09, Nailzelfo 0.00, Proultrail 0.13
  9 rue Bangeut      ét. 2 : Baiszanjent vit seul (aucune paire)
  2 avenue Vaizans   ét. 1 : Renrklaisbon vit seul (aucune paire)
  2 avenue Vaizans   ét. 2 : Neujatreuf vit seul (aucune paire)
  2 avenue Vaizans   ét. 3 : Mangrouf–Nantri : sympathie 0.29 (brouillés)
  2 avenue Vaizans   ét. 3 : Mangrouf–Seveux : sympathie 0.60 (amis)
  2 avenue Vaizans   ét. 3 : Nantri–Seveux : sympathie 0.46 (se supportent)
      jalousies : Mangrouf 0.03, Nantri 0.10, Seveux 0.00
  2 avenue Vaizans   ét. 4 : Zordessif–Laipol : sympathie 0.62 (amis)
  2 avenue Vaizans   ét. 4 : Zordessif–Zannann : sympathie 0.48 (se supportent)
  2 avenue Vaizans   ét. 4 : Laipol–Zannann : sympathie 0.50 (amis)
      jalousies : Zordessif 0.10, Laipol 0.08, Zannann 0.04
  4 avenue Vaizans   ét. 1 : Danjenncair vit seul (aucune paire)
  4 avenue Vaizans   ét. 2 : Treussas–Jeulninveul : sympathie 0.54 (amis)
  4 avenue Vaizans   ét. 3 : Cizit–Greunsanlroun : sympathie 0.66 (amis)
  4 avenue Vaizans   ét. 3 : Cizit–Bilgrux : sympathie 0.42 (se supportent)
  4 avenue Vaizans   ét. 3 : Greunsanlroun–Bilgrux : sympathie 0.54 (amis)
      jalousies : Cizit 0.15, Greunsanlroun 0.08, Bilgrux 0.16
  4 avenue Vaizans   ét. 4 : Peugot vit seul (aucune paire)
  4 avenue Vaizans   ét. 5 : Lenzo–Grousaize : sympathie 0.34 (se supportent)
  4 avenue Vaizans   ét. 5 : Lenzo–Denrgat : sympathie 0.53 (amis)
  4 avenue Vaizans   ét. 5 : Grousaize–Denrgat : sympathie 0.52 (amis)
      jalousies : Lenzo 0.01, Grousaize 0.12, Denrgat 0.00
  6 avenue Vaizans   ét. 1 : Kluspain vit seul (aucune paire)
  6 avenue Vaizans   ét. 2 : Klailol–Tesklouslais : sympathie 0.49 (se supportent)
  6 avenue Vaizans   ét. 2 : Klailol–Zeunlinrec : sympathie 0.69 (amis)
  6 avenue Vaizans   ét. 2 : Tesklouslais–Zeunlinrec : sympathie 0.43 (se supportent)
      jalousies : Klailol 0.11, Tesklouslais 0.04, Zeunlinrec 0.21
  6 avenue Vaizans   ét. 3 : Martron vit seul (aucune paire)
  6 avenue Vaizans   ét. 4 : Dutrilpranl–Drensfanf : sympathie 0.66 (amis)
  8 avenue Vaizans   ét. 1 : Feurdrit–Lobenx : sympathie 0.45 (se supportent)
  8 avenue Vaizans   ét. 1 : Feurdrit–Vanngorbouc : sympathie 0.31 (se supportent)
  8 avenue Vaizans   ét. 1 : Lobenx–Vanngorbouc : sympathie 0.51 (amis)
      jalousies : Feurdrit 0.23, Lobenx 0.00, Vanngorbouc 0.00
  8 avenue Vaizans   ét. 2 : Druzenl–Donpis : sympathie 0.36 (se supportent)
  8 avenue Vaizans   ét. 2 : Druzenl–Leunlal : sympathie 0.33 (se supportent)
  8 avenue Vaizans   ét. 2 : Donpis–Leunlal : sympathie 0.53 (amis)
      jalousies : Druzenl 0.17, Donpis 0.00, Leunlal 0.13

De quoi ils parlent (57 discussions, 114 participations, 9 jours) :
  parle des voisins               13  ( 23% des sujets)
  parle du métier                 11  ( 19% des sujets)
  parle de la pluie et du temps   10  ( 18% des sujets)
  parle de sa santé                9  ( 16% des sujets)
  parle de lui                     7  ( 12% des sujets)
  parle d'argent                   7  ( 12% des sujets)
  « parle de lui » : attendu 18% (poids des locuteurs), observé 12% (7/57)
  les cinq plus narcissiques (qui cohabitent) : attendu 25%, observé 0% (0/6)
  les cinq moins narcissiques (qui cohabitent) : attendu 10%, observé 9% (1/11)
  ruminations et rejets : 31 et 7, tous en foyer de trois (24 concernés)
  les cinq triotes au caractère le plus jaloux : jalousie moyenne 0.18, 5 ruminations, 3 rejets
  les cinq triotes les moins jaloux         : jalousie moyenne 0.00, 4 ruminations, 2 rejets
  jalousie maximale : Feurdrit 0.23 (caractère 0.89, 2 ruminations, 1 rejets)

Santé (9 jours) :
  épisodes de maladie : 1 ; malades au dernier tick : 1
  j7 23:00 Zeunlinrec    tombe malade (santé 0.17)
  condition de vie au dernier tick : 0.53 en moyenne (0.37 à 0.73)
  santé finale : 0.59 en moyenne (0.01 à 0.91)

Une histoire que personne n'a écrite : le malade et son foyer :
  Zeunlinrec, 73 ans, artisan, drain génétique de santé 0.0014/h, au 6 avenue Vaizans ét. 2 :
  j2 02:10 Zeunlinrec    famine au travail : plus d'argent pour déjeuner
  j3 05:50 Zeunlinrec    épuisement : faim
  j5 12:50 Zeunlinrec    épuisement : faim
  j6 20:10 Zeunlinrec    épuisement : faim
  j7 23:00 Zeunlinrec    tombe malade (santé 0.17)
  j8 06:30 Zeunlinrec    malade : ne peut pas partir travailler (la caisse attendra)
  pendant ce temps, le foyer :
    Klailol       10 shifts ( 77 h), 0 épuis., 0 famine ; santé 0.88
    Tesklouslais  12 shifts ( 92 h), 5 épuis., 0 famine ; santé 0.61
    Zeunlinrec     7 shifts ( 55 h), 3 épuis., 1 famine ; santé 0.01
    caisse finale : 1.00

Couche foyers, sur neuf jours (la maladie y laisse des traces) :
  430 shifts, 3341 h de shift, 156 épuisements, 3 famines

Reproductibilité (recalcul complet du monde et des 9 jours) : True
```

## Ce que montre l'exécution

- 57 discussions, 114 participations sur neuf jours. Les voisins (23%) devant le métier (19%) et la pluie (18%) ; parler de soi ne fait que 12%, l'argent 12%, la santé 16%. Le narcissisme pèse sur les poids, mais la disponibilité prime : on parle surtout de qui n'est pas là.
- « Parle de lui » : attendu 18% (poids des locuteurs), observé 12% (7/57). Les cinq plus narcissiques qui cohabitent : attendu 25%, observé 0% (0/6) ; l'échantillon est trop petit pour une loi, la variance domine encore. Les cinq moins narcissiques : attendu 10%, observé 9% (1/11).
- La jalousie n'existe qu'en trio : 31 ruminations et 7 rejets, tous en foyer de trois (24 concernés) ; en duo, la mécanique ne peut rien produire. Gradient net : les cinq triotes au caractère le plus jaloux finissent à 0.18, les cinq moins jaloux à 0.00 ; maximum Feurdrit 0.23 (caractère 0.89).
- Les étiquettes sont des seuils sur la sympathie émergente : sur 29 paires, 2 amants (0.96 et 0.85), 14 amis, 12 qui se supportent, 1 brouillée (0.29). Personne n'a tiré « amants » : ils ont partagé des heures libres et des sujets qui rapprochent.
- Une histoire que personne n'a écrite : Zeunlinrec, 73 ans, artisan, pire gène de santé (drain 0.0014/h). Famine au travail au jour 2, épuisements de faim aux jours 3, 5 et 6, malade au jour 7, interdit d'astreinte au jour 8. Pendant ce temps Tesklouslais enchaîne 12 shifts (92 h, 5 épuisements), Klailol 10 (77 h), et la caisse finit à 1.00 : l'aidant épuisé autour du malade est sorti tout seul d'une règle d'astreinte et d'un seuil de maladie.
- La couche du dessous garde ses rythmes : sur neuf jours, 430 shifts, 3341 h de shift, 156 épuisements, 3 famines, soit les mêmes débits journaliers que sur trois jours. L'observation plus longue n'a pas changé le régime, elle a donné aux liens et à la maladie le temps d'agir.
- Santé finale : 0.59 en moyenne (0.01 à 0.91), condition de vie 0.53 (0.37 à 0.73). Un seul épisode de maladie sur 48 personnes en neuf jours : la santé est lente.
- Reproductibilité : True (recalcul complet du monde et des neuf jours).

## Règles de design

1. Une partie tirée, le reste émergé. Un trait que nulle règle ne lit n'existe pas ; une étiquette qu'on ne calcule pas n'existe pas non plus.
2. Un facteur ne vaut que par ses branchements : « intelligence = génétique % milieu % éducation » devient mécanique parce que le gène nourrit la compatibilité, le milieu est la caisse, les études imposent le métier et règlent les sujets. Sans branchement, un facteur est une fiche de personnage, pas une simulation.
3. L'intérêt est un stock de besoins dont le sujet est une paire : la fréquentation recharge, l'absence draine. Pas de modèle de relation séparé.
4. Une conversation est disponibilité + préférence + sujet, jamais de la volonté : les deux seuls libres se parlent, celui qu'on apprécie le plus est choisi, le sujet sort des poids du locuteur. Aucun jet de « veut-il parler ».
5. Le format du logement écrit le menu des émotions : la jalousie exige un tiers, donc elle ne peut exister qu'en foyer de trois. Une loi sociale peut résider dans une structure, pas dans un tirage.
6. Le temps d'observation appartient à la couche : trois jours pour le métabolisme, neuf pour les liens et la maladie. Changer la durée sans changer le pas.
7. Une cause sans mécanisme est refusée : sexe affiché sans effet, maladies non nommées. Écrire « cancer » sans mécanisme de cancer serait du décor.

## Usages pour d'autres projets

- Personnages de jeu : dispositions tirées + relations émergentes = des PNJ reproductibles dont amitiés et amours ne sont pas scriptées, rejouables à la graine près.
- Le drame de l'aidant, rejouable : la matrice « le malade ne peut plus partir en astreinte, les valides épuisent la caisse et eux-mêmes » se transpose aux gardes médicales et aux astreintes techniques ; en faire une matrice d'analyse, pas une anecdote.
- Équipes distantes : le stock de paire à drain d'absence (0.0040/h ensemble, 0.0015/h séparé) est une jauge honnête du lien entre deux personnes qui se voient peu ; on peut y brancher des outils de collaboration et un seuil d'alerte.
- Bavardage émergent : la table de sujets pondérés par les traits du locuteur donne des dialogues crédibles, déterministes et reproductibles, pour PNJ ou agents de conversation.
