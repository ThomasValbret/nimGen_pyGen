"""Fonctions pures du pilote. Unités et cadences propres aux fixtures."""
from collections import Counter
from fractions import Fraction
from heapq import heappop, heappush


def integer(value, low=0, high=None):
    if type(value) is not int or value < low or (high is not None and value > high):
        raise ValueError(f"Entier hors domaine [{low}, {high}]: {value!r}")
    return value


def response(shape, effort, coefficient):
    effort = integer(effort, 0, 10)
    if coefficient < 0:
        raise ValueError("Coefficient négatif")
    if shape == "proportionnelle":
        basis = effort
    elif shape == "saturante":
        basis = Fraction(4 * effort, 4 + effort)
    elif shape == "seuil":
        basis = max(0, effort - 2)
    else:
        raise ValueError(f"Forme inconnue: {shape}")
    return coefficient * basis


def restoration(stock, ceiling, effort, shape, coefficient):
    integer(ceiling)
    integer(stock, 0, ceiling)
    return min(ceiling - stock, response(shape, effort, coefficient))


def confidence(previous, verification, breach, shape, coefficient):
    previous = Fraction(previous)
    if not 0 <= previous <= 10 or type(breach) is not bool:
        raise ValueError("État de confiance invalide")
    gain = response(shape, verification, coefficient)
    if breach:
        return previous / 4
    return min(10, previous / 2 + gain)


def operational_fleet(assets):
    seen = set()
    counts = Counter()
    for asset in assets:
        identity, category, available = asset
        if not identity or identity in seen or not category or type(available) is not bool:
            raise ValueError("Actif dupliqué ou mal défini")
        seen.add(identity)
        counts[category] += int(available)
    return dict(sorted(counts.items()))


def service_capacity(stocks, fleet_places):
    values = [integer(value) for value in stocks]
    if not values:
        raise ValueError("Chaîne de service vide")
    return min(*values, integer(fleet_places))


def access_times(edges, origins, destination):
    """Distances de trajet civil fictives. None encode un accès absent."""
    adjacency = {destination: []}
    for left, right, duration in edges:
        integer(duration, 1)
        adjacency.setdefault(left, []).append((right, duration))
        adjacency.setdefault(right, []).append((left, duration))
    distances = {destination: 0}
    queue = [(0, destination)]
    while queue:
        distance, node = heappop(queue)
        if distance != distances[node]:
            continue
        for neighbor, duration in adjacency[node]:
            candidate = distance + duration
            if neighbor not in distances or candidate < distances[neighbor]:
                distances[neighbor] = candidate
                heappush(queue, (candidate, neighbor))
    return {origin: distances.get(origin) for origin in sorted(set(origins))}


def observe_service(stocks, places, edges, origins, destination):
    capacity = service_capacity(stocks, places)
    times = access_times(edges, origins, destination) if capacity else dict.fromkeys(sorted(set(origins)))
    return {"capacity": capacity, "access_times": times}


def incident_choice(action, tokens, party_consent):
    """Résolution symbolique d'un incident pour une interface de jeu."""
    integer(tokens)
    if type(party_consent) is not bool:
        raise ValueError("Consentement invalide")
    if action == "proposer_mediation":
        if tokens == 0:
            return {"outcome": "indisponible", "tokens": tokens}
        outcome = "mediation_acceptee" if party_consent else "dialogue_en_attente"
        return {"outcome": outcome, "tokens": tokens - 1}
    if action == "maintenir_dialogue":
        return {"outcome": "dialogue_en_attente", "tokens": tokens}
    if action == "clore_incident":
        return {"outcome": "incident_clos", "tokens": tokens}
    raise ValueError("Action inconnue")
