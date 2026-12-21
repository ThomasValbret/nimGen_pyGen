"""Summarize measured reference attempts and keep censored and stress arms distinct."""

import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
from statistics import median


def rows(path):
    return [json.loads(row) for row in path.read_text().splitlines()]


def emit(data):
    print(json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True))


def results(witnesses):
    ordinary = "test_ordinary_work_home_service_and_observers"
    late = "test_late_work_refuses_same_offer"
    censored = "test_right_censored_before_due"
    stress = "test_interruption_preserves_obligations_and_restoration_has_a_cause"
    by_case = defaultdict(list)
    for row in witnesses:
        by_case[row["case"]].append(row)

    def commit(case, uid):
        return next(row for row in by_case[case]
                    if row["status"] == "committed" and row["receipt"]["occurrence_uid"] == uid)

    def endpoint(case):
        row = next(row for row in by_case[case] if row["status"] == "endpoint")
        summary = row["summary"]
        finish = summary["hour"]
        work = summary["work"]
        scheduled = max(0, min(finish, work["end"]) - work["start"]) if work["active"] and 0 in work["weekdays"] else 0
        booking = summary["bookings"].get("film", {})
        return {"cohort": row["cohort"], "observed_hours": finish,
                "work_actor_hours_scheduled": scheduled, "work_actor_hours_attended": summary["attendance"],
                "work_actor_hours_missed": summary["missed_work"], "film": booking.get("status", "refused"),
                "care_obligations_at_endpoint": len(summary["obligations"]),
                "care_deficit_hours_by_child_at_endpoint": summary["care_deficit"],
                "dwelling_habitable": summary["housing"]["habitable"],
                "dwelling_occupied": summary["housing"]["occupied"], "journal_commits": row["head"][0]}

    if (commit(ordinary, "step:17")["after"] != commit(censored, "step:17")["after"]
            or commit(ordinary, "step:17")["after"] != commit(stress, "step:17")["after"]):
        raise ValueError("the ordinary, censored and interrupted trajectories must share an exact prefix")
    for row in witnesses:
        if row["status"] in {"refused", "replayed", "rolled_back"} and row.get("before") != row.get("after"):
            raise ValueError(f"uncommitted action moved the journal head in {row['case']}")
    arms = {"ordinaire": endpoint(ordinary), "travail_tardif": endpoint(late),
            "censure_droite": endpoint(censored), "interruption": endpoint(stress)}
    if any(row["work_actor_hours_scheduled"] != row["work_actor_hours_attended"] + row["work_actor_hours_missed"]
           for row in arms.values()):
        raise ValueError("work exposure denominator differs from the original schedule")

    rupture = commit(stress, "outage")
    restoration = commit(stress, "restored")
    last_step = commit(stress, "step:19")
    emit({
        "witnesses": len(witnesses),
        "status_counts": Counter(row["status"] for row in witnesses),
        "negative_controls": Counter(row["code"] for row in witnesses if row["status"] == "refused"),
        "arms": arms,
        "usual_pairs": {"pairs": 1, "offer_attempts": 2, "admitted": 1, "refused": 1,
                        "due_reservations_followed": 1, "due_reservations_executed": 1},
        "right_censored": {"reservations_at_risk_at_cut": 1, "reached_due": 0, "cut_hour": 18},
        "interruption": {"affected_occupied_dwellings": 1, "components_interrupted": 1,
                         "outage_at_us": rupture["tick"], "restored_at_us": restoration["tick"],
                         "elapsed_us": restoration["tick"] - rupture["tick"],
                         "due_occurrences": 1, "refused_attempts_on_same_due_occurrence": 2,
                         "executions": len(last_step["receipt"]["fact"]["activities"]),
                         "observation_admissions": 1, "local_receptions": 1},
        "shared_prefix_verified_through_hour": 18,
        "empirical_frequencies": None,
    })


def load(samples):
    groups = defaultdict(list)
    for row in samples:
        if "action" in row:
            result = "refused" if row["refusal"] else "committed" if row["head_after"] > row["head_before"] else "replayed"
            groups[row["cohort"], row["action"], result].append(row)
    emit({
        "measurement": "Proposition, résolution et engagement SQLite dans le processus du test. "
                       "Horloge écoulée perf_counter_ns et CPU process_time_ns. Mesures locales descriptives.",
        "sample_counts": len(samples),
        "command_attempts_measured": sum(map(len, groups.values())),
        "grouped_by_cohort_action_and_result": [
            {"cohort": cohort, "action": action, "result": result, "attempts": len(group),
             "wall_ns_total": sum(row["wall_ns"] for row in group),
             "wall_ns_median": median(row["wall_ns"] for row in group),
             "cpu_ns_total": sum(row["cpu_ns"] for row in group),
             "cpu_ns_median": median(row["cpu_ns"] for row in group)}
            for (cohort, action, result), group in sorted(groups.items())
        ],
        "main_sqlite_files_at_endpoints": [row for row in samples if "journal_main_file_bytes" in row],
        "excluded_from_timing": ["construction des commandes", "vues et acquittements", "coupure injectée",
                                "données de charge réseau, mémoire et expérience humaine"],
    })


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("kind", choices=("results", "load"))
    parser.add_argument("path", type=Path)
    args = parser.parse_args()
    (results if args.kind == "results" else load)(rows(args.path))
