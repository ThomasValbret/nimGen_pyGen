"""Read-only D planning for externally declared functional demand."""

from collections.abc import Mapping
from dataclasses import dataclass

from ._p05j_d import care_tasks
from .world_boundary import Interval, Refusal, _identifiers, _integer, _tick


@dataclass(frozen=True)
class DeclaredCareDemand:
    demand_uid: str
    beneficiary_uid: str
    episode_uid: str
    function: str
    count: int
    declared_at: int

    def __post_init__(self):
        _identifiers(self.demand_uid, self.beneficiary_uid, self.episode_uid, self.function)
        _integer(self.count)
        _tick(self.declared_at)


@dataclass(frozen=True)
class CareWindow:
    demand: DeclaredCareDemand
    skill: str
    interval: Interval


def propose_care_window(demand: DeclaredCareDemand, template: Mapping[str, dict], *,
                        window: Interval, start: int) -> CareWindow | None:
    """Place one P05-D task at the supplied start within a half-open P03R window.

    The recipe supplies minutes per declared unit. A zero count yields no task.
    The proposal carries the original demand and leaves admissions and writes to
    their owners. No information about treatment or payment enters the calculation.
    """
    _tick(start)
    if start < demand.declared_at:
        raise Refusal("before_care_demand")
    if demand.function not in template:
        raise Refusal("care_recipe_missing")
    recipe = template[demand.function]
    _identifiers(recipe["skill"])
    _integer(recipe["minutes"], 1)
    tasks = care_tasks({demand.function: demand.count}, template)
    if not tasks:
        return None
    task, = tasks
    end = start + task["minutes"] * 60_000_000
    if not window.start <= start < end <= window.end:
        raise Refusal("outside_care_window")
    return CareWindow(demand, task["skill"], Interval(start, end))
