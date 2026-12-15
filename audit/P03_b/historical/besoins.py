# besoins.py — cycles de besoins des personnages, pas de temps fin ou grossier
# Principe : un besoin est un STOCK (valeur dans [0,1]) vidé par un FLUX
# (drain par heure), remonté par une ACTION (taux de refill par heure),
# déclenché par un SEUIL BAS et satisfait à un SEUIL HAUT (hystérésis :
# on ne redéclenche pas dès que le stock repasse le seuil bas).
# Ce modèle ne connaît pas le pas de temps : le pas n'est qu'un schéma
# d'intégration et un budget de calcul. Trois moteurs exécutés ici :
#   1. pas fin (10 min) : tout est observé à chaque tick, détection simple ;
#   2. pas grossier naïf (6 h) : détection seulement aux frontières du pas ;
#      les cycles sont aliasés, les seuils franchis en retard ;
#   3. pas grossier événementiel (6 h) : l'instant de franchissement de chaque
#      seuil est calculé analytiquement dans le pas ; les cycles sont
#      conservés pour 36 fois moins de mises à jour.
# Adressage : chaque habitant tire stocks initiaux et priorités de sa
# sous-graine ; le déphasage initial évite que tout le monde mange en même
# temps. Aucun état global, aucune horloge réelle : tout est rejouable.

from adressage import enfant, tirage

# ------------------------------------------------------------------ adresses
G_MONDE  = enfant(1379, ["monde", 6])
G_VILLES = enfant(G_MONDE, ["villes"])
G_VILLE  = enfant(G_VILLES, ["ville", 1])     # la même ville que urbain.py

NB = 7                                        # sept habitants, comme le cercle
BESOINS = ["faim", "soif", "sommeil", "social"]
VERBES = {"faim": "manger", "soif": "boire",
          "sommeil": "dormir", "social": "discuter"}

# [RECETTE] paramètres des besoins : drain/h, refill/h pendant l'action,
# seuil bas (déclenchement), seuil haut (satisfaction).
# Choix : faim ~3 repas/jour (0,65/0,080 = 8,1 h de cycle), soif ~4-5/jour,
# sommeil ~1/jour (0,70/0,030 = 23 h), social ~2 jours.
PARAM = {
    "faim":    {"drain": 0.080, "refill": 0.80, "bas": 0.30, "haut": 0.95},
    "soif":    {"drain": 0.120, "refill": 1.00, "bas": 0.30, "haut": 0.95},
    "sommeil": {"drain": 0.030, "refill": 0.25, "bas": 0.25, "haut": 0.95},
    "social":  {"drain": 0.015, "refill": 0.40, "bas": 0.25, "haut": 0.90},
}

# ------------------------------------------------------------------- modèle
def hab(k):
    """L'habitant k : stocks initiaux et priorités tirés de son adresse.
    La priorité est une permutation hachée des besoins : la personnalité
    est un ordre de priorité (face à deux besoins en défaut, deux
    personnages ne choisissent pas le même)."""
    g = enfant(G_VILLE, ["habitant", k])
    stocks = {b: 0.35 + tirage(g, [b, "stock0"]) * 0.60 for b in BESOINS}
    return {"k": k, "stocks": stocks,
            "prio": sorted(BESOINS, key=lambda b: tirage(g, ["prio", b])),
            "action": None, "log": [], "compteur": {b: 0 for b in BESOINS},
            "creux": dict(stocks)}

def heure(t):
    """(jour, hh:mm) depuis un temps en heures."""
    j = int(t // 24) + 1
    m = int(round((t % 24) * 60))
    return j, "%02d:%02d" % (m // 60, m % 60)

def ev(h, t, quoi, val):
    """Ajout d'un événement horodaté au journal de l'habitant."""
    j, hm = heure(t)
    h["log"].append(("j%d %s" % (j, hm), quoi, round(val, 2)))

def pas_de_temps(h, dt, t0):
    """MOTEUR 1 et 2 : un pas de durée dt débutant à t0, détection des seuils
    uniquement aux frontières du pas (aux ticks). (1) déclenchement si un
    seuil bas est franchi, dans l'ordre de priorité du personnage ;
    (2) intégration : les taux sont constants, donc la fin d'action se résout
    exactement ; (3) pas de préemption : l'action en cours continue."""
    if h["action"] is None:
        for b in h["prio"]:
            if h["stocks"][b] <= PARAM[b]["bas"]:
                h["action"] = b
                h["compteur"][b] += 1
                ev(h, t0, "commence à " + VERBES[b], h["stocks"][b])
                break
    if h["action"] is None:
        # veille : tous les stocks se dégradent, éventuellement jusqu'à 0
        for b in BESOINS:
            v = h["stocks"][b] - PARAM[b]["drain"] * dt
            if v <= 0.0 and h["stocks"][b] > 0.0:
                ev(h, t0, "épuisement : " + b, 0.0)
            h["stocks"][b] = max(0.0, v)
    else:
        b = h["action"]
        net = PARAM[b]["refill"] - PARAM[b]["drain"]
        t_fin = (PARAM[b]["haut"] - h["stocks"][b]) / net   # heures restantes
        occupe = min(dt, t_fin)
        # pendant l'action : le besoin actif remonte, les autres se dégradent
        h["stocks"][b] = min(PARAM[b]["haut"], h["stocks"][b] + net * occupe)
        for x in BESOINS:
            if x != b:
                v = h["stocks"][x] - PARAM[x]["drain"] * occupe
                if v <= 0.0 and h["stocks"][x] > 0.0:
                    ev(h, t0 + occupe, "épuisement : " + x, 0.0)
                h["stocks"][x] = max(0.0, v)
        if t_fin <= dt:                       # l'action se termine dans le pas
            ev(h, t0 + t_fin, "termine de " + VERBES[b], PARAM[b]["haut"])
            h["action"] = None
            reste = dt - t_fin                # fin de pas en veille
            for x in BESOINS:
                h["stocks"][x] = max(0.0, h["stocks"][x] - PARAM[x]["drain"] * reste)
    for b in BESOINS:
        h["creux"][b] = min(h["creux"][b], h["stocks"][b])

def pas_evenementiel(h, dt, t0):
    """MOTEUR 3 : même pas gros (dt), mais les franchissements de seuils sont
    CALCULÉS dans le pas au lieu d'être observés aux frontières. Tant qu'il
    reste du temps dans le pas : si une action est en cours, la résoudre
    analytiquement ; sinon chercher le premier seuil à franchir (temps exact
    jusqu'au seuil = (stock - seuil) / drain), intégrer la veille jusqu'à cet
    instant, déclencher, continuer. Le pas devient un simple budget de
    calcul : le résultat ne dépend plus de sa taille."""
    t = 0.0                                   # temps consommé dans le pas
    for _ in range(12):                       # garde-fou : peu d'événements/pas
        reste = dt - t
        if reste <= 1e-9:
            break
        # 1. action en cours : résolution exacte de sa fin
        if h["action"] is not None:
            b = h["action"]
            net = PARAM[b]["refill"] - PARAM[b]["drain"]
            t_fin = (PARAM[b]["haut"] - h["stocks"][b]) / net
            occupe = min(reste, t_fin)
            for x in BESOINS:
                if x != b:
                    v = h["stocks"][x] - PARAM[x]["drain"] * occupe
                    if v <= 0.0 and h["stocks"][x] > 0.0:
                        ev(h, t0 + t + occupe, "épuisement : " + x, 0.0)
                    h["stocks"][x] = max(0.0, v)
            h["stocks"][b] = min(PARAM[b]["haut"], h["stocks"][b] + net * occupe)
            t += occupe
            if t_fin <= reste:                 # l'action finit dans le pas
                ev(h, t0 + t, "termine de " + VERBES[b], PARAM[b]["haut"])
                h["action"] = None
            continue
        # 2. veille : premier seuil à franchir dans le reste du pas
        t_hit, b_hit = None, None
        for b in BESOINS:
            tt = max(0.0, (h["stocks"][b] - PARAM[b]["bas"]) / PARAM[b]["drain"])
            if tt <= reste and (t_hit is None or tt < t_hit):
                t_hit, b_hit = tt, b
        if b_hit is None:                     # rien à faire : drainer et sortir
            for x in BESOINS:
                v = h["stocks"][x] - PARAM[x]["drain"] * reste
                if v <= 0.0 and h["stocks"][x] > 0.0:
                    ev(h, t0 + t, "épuisement : " + x, 0.0)
                h["stocks"][x] = max(0.0, v)
            t = dt
            break
        # intégrer la veille jusqu'à l'instant exact du franchissement
        for x in BESOINS:
            h["stocks"][x] = max(0.0, h["stocks"][x] - PARAM[x]["drain"] * t_hit)
        h["stocks"][b_hit] = PARAM[b_hit]["bas"]
        ev(h, t0 + t + t_hit, "commence à " + VERBES[b_hit], h["stocks"][b_hit])
        h["compteur"][b_hit] += 1
        h["action"] = b_hit
        t += t_hit
    for b in BESOINS:
        h["creux"][b] = min(h["creux"][b], h["stocks"][b])

def simulation(pas_h, duree_h, moteur="frontieres"):
    """Toute la communauté pendant duree_h heures, par pas de pas_h.
    moteur = "frontieres" (détection aux ticks) ou "evenement" (franchissements
    calculés). Ordre de mise à jour fixe (par indice) : rejouable à l'identique."""
    moteur_fn = pas_de_temps if moteur == "frontieres" else pas_evenementiel
    hs = [hab(k) for k in range(NB)]
    n = int(round(duree_h / pas_h))
    for i in range(n):
        t0 = i * pas_h
        for h in hs:
            moteur_fn(h, pas_h, t0)
    return hs, n

# ------------------------------------------------------------------- rendu
def barre(v):
    """Barre d'affichage de 10 caractères : l'état « à l'écran » d'un stock."""
    n = int(round(v * 10))
    return "[" + "#" * n + "." * (10 - n) + "]"

def ecran(hs, titre):
    """Instantané à l'écran : une ligne par habitant, quatre barres."""
    print(titre)
    for h in hs:
        cell = "  ".join("%s%s%.2f" % (b[:2], barre(h["stocks"][b]), h["stocks"][b])
                         for b in BESOINS)
        print("  H%d  %s" % (h["k"], cell))

def bilan(hs, titre):
    """Bilan par habitant : actions, creux, épuisements."""
    print(titre)
    for h in hs:
        ep = sum(1 for e in h["log"] if e[1].startswith("épuisement"))
        print("  H%d : %d repas, %d boissons, %d nuits, %d discussions ; "
              "creux min faim %.2f / soif %.2f / sommeil %.2f ; épuisements %d"
              % (h["k"], h["compteur"]["faim"], h["compteur"]["soif"],
                 h["compteur"]["sommeil"], h["compteur"]["social"],
                 h["creux"]["faim"], h["creux"]["soif"], h["creux"]["sommeil"], ep))

# --------------------------------------------------------------------- main
if __name__ == "__main__":
    # --- moteur 1 : pas fin, 1 tick = 10 minutes --------------------------
    fin, n_fin = simulation(10.0 / 60.0, 72.0)
    print("Moteur 1, pas fin : 1 tick = 10 min ; %d ticks pour 3 jours ; "
          "%d habitants." % (n_fin, NB))

    print("\nJournal de l'habitant 0, jour 1 (pas fin) :")
    for e in fin[0]["log"]:
        if e[0].startswith("j1"):
            print("  %-8s %-24s stock %.2f" % (e[0], e[1], e[2]))

    # instantané à l'écran, fin du jour 1 (préfixe identique des 72 h)
    jour1, _ = simulation(10.0 / 60.0, 24.0)
    print("")
    ecran(jour1, "État à l'écran à la fin du jour 1 (fa/so/sl/soc = stocks) :")

    # déphasage : premier déclenchement de chacun
    print("\nPremier déclenchement de chaque habitant (déphasage) :")
    for h in fin:
        e0 = h["log"][0]
        print("  H%d : %-8s %s (stock %.2f)" % (h["k"], e0[0], e0[1], e0[2]))

    bilan(fin, "\nBilan moteur 1, pas fin (3 jours) :")

    # --- moteur 2 : pas grossier naïf, détection aux frontières ------------
    gros, n_gros = simulation(6.0, 72.0)
    print("\nMoteur 2, pas grossier naïf : 1 pas = 6 h, seuils observés aux "
          "frontières ; %d pas pour 3 jours (%d fois moins de mises à jour)."
          % (n_gros, n_fin // n_gros))
    bilan(gros, "Bilan moteur 2 (3 jours) :")

    # --- moteur 3 : pas grossier événementiel ------------------------------
    even, _ = simulation(6.0, 72.0, moteur="evenement")
    print("\nMoteur 3, pas grossier événementiel : 1 pas = 6 h, franchissements "
          "calculés dans le pas ; %d pas pour 3 jours." % n_gros)
    bilan(even, "Bilan moteur 3 (3 jours) :")

    # --- comparaison des trois moteurs -------------------------------------
    print("\nComparaison des totaux sur 3 jours :")
    print("  %-14s %8s %10s %10s" % ("besoin", "pas fin", "naïf 6h", "évémt 6h"))
    for b in BESOINS:
        print("  %-14s %8d %10d %10d"
              % (b, sum(h["compteur"][b] for h in fin),
                 sum(h["compteur"][b] for h in gros),
                 sum(h["compteur"][b] for h in even)))
    def ep(hs):
        return sum(1 for h in hs for e in h["log"] if e[1].startswith("épuisement"))
    print("  %-14s %8d %10d %10d" % ("épuisements", ep(fin), ep(gros), ep(even)))
    def creux(hs):
        return sum(h["creux"]["faim"] for h in hs) / NB
    print("  %-14s %8.2f %10.2f %10.2f" % ("creux faim moyen", creux(fin),
                                           creux(gros), creux(even)))

    # --- reproductibilité ------------------------------------------------------
    fin2, _ = simulation(10.0 / 60.0, 72.0)
    even2, _ = simulation(6.0, 72.0, moteur="evenement")
    ok = (all(a["log"] == b["log"] and a["stocks"] == b["stocks"]
              for a, b in zip(fin, fin2))
          and all(a["log"] == b["log"] and a["stocks"] == b["stocks"]
                  for a, b in zip(even, even2)))
    print("\nReproductibilité (recalcul complet, moteurs 1 et 3) :", ok)
