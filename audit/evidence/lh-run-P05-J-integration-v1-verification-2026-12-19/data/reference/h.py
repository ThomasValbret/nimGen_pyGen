"""Small deterministic references for P05-H fixtures. No production bindings."""

from dataclasses import dataclass, replace
from math import asin, cos, isfinite


@dataclass(frozen=True)
class Link:
    start: str
    end: str
    capacity: int
    duration: int
    energy: int
    loss: int
    available: bool = True

    def __post_init__(self):
        if self.duration <= 0 or min(self.capacity, self.energy, self.loss) < 0:
            raise ValueError("invalid link")


@dataclass(frozen=True)
class Transit:
    cargo: str
    route: tuple[str, ...]
    destination: str
    quantity: int
    remaining: int
    loss: int
    admission_tick: int


@dataclass(frozen=True)
class Transport:
    tick: int
    links: dict[str, Link]
    custody: dict[str, tuple[str, int]]
    trips: dict[str, Transit]
    energy: int
    lost: int = 0

    def capacity(self, link):
        edge = self.links[link]
        reserved = sum(t.quantity for t in self.trips.values() if link in t.route)
        return edge.capacity - reserved if edge.available else 0

    def admit(self, cargo, route, permitted):
        """One dispatch at a time; the fixture reserves the whole route until delivery."""
        if not permitted:
            return self, "right"
        if cargo not in self.custody:
            return self, "custody"
        if not route or len(set(route)) != len(route) or any(x not in self.links for x in route):
            return self, "route"
        location, quantity = self.custody[cargo]
        links = [self.links[key] for key in route]
        if location != links[0].start or any(a.end != b.start for a, b in zip(links, links[1:])):
            return self, "route"
        if quantity <= 0 or any(self.capacity(key) < quantity for key in route):
            return self, "capacity"
        cost = sum(link.energy for link in links)
        loss = sum(link.loss for link in links)
        if self.energy < cost:
            return self, "energy"
        if loss >= quantity:
            return self, "loss"
        trip = Transit(cargo, tuple(route), links[-1].end, quantity,
                       sum(link.duration for link in links), loss, self.tick)
        custody = dict(self.custody)
        del custody[cargo]
        return replace(self, custody=custody, trips={**self.trips, cargo: trip},
                       energy=self.energy - cost), "committed"

    def advance(self):
        custody = dict(self.custody)
        trips = {}
        lost = self.lost
        for cargo, trip in self.trips.items():
            progressing = all(self.links[key].available for key in trip.route)
            remaining = trip.remaining - int(progressing)
            if remaining == 0:
                custody[cargo] = (trip.destination, trip.quantity - trip.loss)
                lost += trip.loss
            else:
                trips[cargo] = replace(trip, remaining=remaining)
        return replace(self, tick=self.tick + 1, custody=custody, trips=trips, lost=lost)

    def toggle(self, link, available):
        return replace(self, links={**self.links, link: replace(self.links[link], available=available)})

    def mass(self):
        return sum(q for _, q in self.custody.values()) + sum(t.quantity for t in self.trips.values()) + self.lost


def energy_balance(stock_j, incoming_w, useful_w, loss_w, seconds):
    values = (stock_j, incoming_w, useful_w, loss_w, seconds)
    if not all(isfinite(x) and x >= 0 for x in values) or seconds == 0:
        raise ValueError("invalid energy domain")
    after = stock_j + (incoming_w - useful_w - loss_w) * seconds
    if after < 0:
        raise ValueError("energy deficit")
    return after


def branch_flux(conductance, source, sink):
    """Ohmic current, linear hydraulic flow or conductive heat, with typed callers."""
    if conductance < 0 or not all(isfinite(x) for x in (conductance, source, sink)):
        raise ValueError("invalid conductance or boundary value")
    return conductance * (source - sink)


def resistive_branch(siemens, voltage_a, voltage_b):
    current = branch_flux(siemens, voltage_a, voltage_b)
    return current, current * (voltage_a - voltage_b)


def ac_lossless_two_bus(power_pu, susceptance_pu):
    """Equal magnitudes of 1 pu, positive branch susceptance, high-voltage branch."""
    if susceptance_pu <= 0 or abs(power_pu) >= susceptance_pu:
        raise ValueError("no admissible lossless two-bus solution")
    angle = asin(power_pu / susceptance_pu)
    reactive = susceptance_pu * (1 - cos(angle))
    return angle, reactive


def ecology(stock, influx, harvest, growth, capacity):
    if not all(isfinite(x) and x >= 0 for x in (stock, influx, harvest, growth, capacity)):
        raise ValueError("invalid ecology state")
    available = stock + influx
    if harvest > available:
        raise ValueError("harvest exceeds available stock")
    incorporated = min(growth, max(0, capacity - (available - harvest)))
    return available - harvest + incorporated, incorporated


@dataclass(frozen=True)
class Asset:
    wear: int
    parts: int
    finish: int | None = None

    def request(self, now, duration, access, inspected):
        if not inspected:
            return self, "inspection"
        if not access:
            return self, "access"
        if self.finish is not None:
            return self, "pending"
        if self.parts < 1:
            return self, "parts"
        if duration <= 0:
            raise ValueError("repair duration must be positive")
        return replace(self, parts=self.parts - 1, finish=now + duration), "committed"

    def advance(self, now, usage):
        if usage < 0:
            raise ValueError("negative wear increment")
        if self.finish is not None and now >= self.finish:
            # One replacement convention for this fixture.
            return replace(self, wear=0, finish=None)
        return replace(self, wear=self.wear + usage)


@dataclass(frozen=True)
class Site:
    material_kg: int
    water_l: int
    energy_j: int
    labor_h: int
    built: int = 0
    pending_until: int | None = None

    def start(self, now, duration, permitted, costs):
        if not permitted:
            return self, "right"
        if self.pending_until is not None:
            return self, "pending"
        if len(costs) != 4 or min(costs) <= 0 or duration <= 0:
            raise ValueError("invalid construction contract")
        available = (self.material_kg, self.water_l, self.energy_j, self.labor_h)
        if any(a < b for a, b in zip(available, costs)):
            return self, "resources"
        stock = [a - b for a, b in zip(available, costs)]
        return Site(*stock, built=self.built, pending_until=now + duration), "committed"

    def advance(self, now):
        if self.pending_until is None or now < self.pending_until:
            return self
        return replace(self, built=self.built + 1, pending_until=None)

    def dwellings(self, services, occupied):
        if not 0 <= occupied <= self.built:
            raise ValueError("inconsistent occupancy")
        habitable = self.built if all(services) else 0
        vacant = max(0, habitable - occupied)
        return habitable, vacant


def dwelling_views(completed_ids, service_ready_ids, occupied_ids):
    """Eligibility comes from typed upstream services and committed construction."""
    if not occupied_ids <= completed_ids:
        raise ValueError("occupancy outside completed inventory")
    habitable = completed_ids & service_ready_ids
    return habitable, habitable - occupied_ids


def service_projection(supply_w, pump_w, road_open):
    """Typed service obligations for the synthetic fixtures."""
    if pump_w <= 0 or supply_w < 0:
        raise ValueError("invalid service contract")
    water = supply_w >= pump_w
    return {"water": water, "maintenance_access": bool(road_open),
            "inhabitability_reasons": [
                name for name, valid in (("water", water), ("access", road_open)) if not valid
            ]}


def delayed_delivery(sent, latency, now):
    if latency <= 0:
        raise ValueError("positive latency required")
    return now >= sent + latency
