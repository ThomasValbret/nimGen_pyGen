# adressage.py — noyau commun : hachage, mélangeur, sous-graines
# Toute l'arithmétique est modulo 2^32 (masque 0xFFFFFFFF).
# FNV-1a : hachage de chaînes, rapide et déterministe.
# SplitMix32 : mélangeur de bits à avalanche, bon générateur à état unique.
# enfant(g, cles) : plie les cles dans la graine g, une sous-graine par chemin.

MASQUE = 0xFFFFFFFF

def fnv1a(s):
    """Hachage FNV-1a d'une chaîne, sortie 32 bits."""
    h = 0x811C9DC5
    for octet in s.encode("utf-8"):
        h = ((h ^ octet) * 0x01000193) & MASQUE
    return h

def splitmix32(x):
    """Mélangeur SplitMix32 : diffuse les bits de x, retour 32 bits."""
    x = ((x ^ (x >> 16)) * 0x21F0AAAD) & MASQUE
    x = ((x ^ (x >> 15)) * 0x735A2D97) & MASQUE
    return x ^ (x >> 15)

def enfant(g, cles):
    """Sous-graine : part de g, plie chaque cle (entier ou chaîne)."""
    u = g
    for c in cles:
        u = splitmix32(u ^ fnv1a(str(c)))
    return u

def hash01(g, cles):
    """Hachage des cles en un réel de [0, 1[ ; départ 0 (graine absente)."""
    return enfant(0, list(cles) + [g]) / 2**32

def tirage(g, cles):
    """Un réel uniforme de [0, 1[ déterminé par la graine et les cles."""
    return enfant(g, cles) / 2**32

def rng_liste(g, n):
    """Générateur : n réels uniformes depuis la graine g (état plié)."""
    xs, u = [], g
    for _ in range(n):
        u = splitmix32(u)
        xs.append(u / 2**32)
    return xs
