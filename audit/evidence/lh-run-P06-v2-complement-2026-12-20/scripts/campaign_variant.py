"""Paired, synthetic research portfolios. Years are elapsed fixture units."""
from copy import deepcopy
from fractions import Fraction
from profile import Seat, Skill, allowed, capacity, crossing, draw, evidence, practice, right, use


def threshold(seed, project, attempt, size):
    return {"remaining": str(Fraction(1 + draw(seed, project, attempt, "result", bound=size), size)),
            "elapsed": "0", "event_time": None}


def portfolio(seed, scenario, spec, *, terminal_rate_factor, terminal_trace):
    import i
    from i_complement import validation_state
    cfg = spec["fixture"]
    projects = {
        row["id"]: dict(row, state="research", attempt=0, exposure=threshold(
            seed, row["id"], 0, cfg["threshold_quanta"]), evidence=[], proof_tick=None,
            public=False, knowledge_retained=False, prototype_spend=0, installed={}, usage={})
        for row in cfg["projects"]
    }
    events = []
    budgets = []
    histories = []
    observations = []
    skill = {d: Skill(Fraction(1, 3), 0, 30, 0) for d in ("science", "technical", "biology")}
    senior = {"science": True, "technical": True, "biology": False}
    trained = set()
    seen = set()
    training_queue = {}
    totals = {"N": 0, "S": 0}
    education_domains = {"large": list(skill), "elite": ["science"], "technical": ["technical"]}

    def event(year, stage, project, **facts):
        events.append({"year": year, "stage": stage, "project": project, **facts})

    for year in range(max(spec["horizons"])):
        # Right and effect dates are supplied separately from research outcomes.
        is_educating = scenario in education_domains and year < 26
        policy_right = right("chair", "education", "N", "campus", year)
        policy = [{"order": 1, "start": 0, "end": 26, "field": "credits", "value": cfg["education_credits"],
                   "target": "campus"}] if is_educating and policy_right else []
        education = i.apply_policy({"credits": 0}, policy, "campus", year)["credits"]
        if education:
            domains = education_domains[scenario]
            first = (year * education) % len(domains)
            ranked = (domains[first:] + domains[:first])[:education]
            for domain in capacity(ranked, education, len(ranked), len(ranked)):
                when = year + cfg["education_delay"]
                training_queue.setdefault(when, []).append(
                    Seat(f"campus/{domain}/{year}", domain, when, when + 1, skill[domain].version))
                event(year, "enrolled", domain, execution_year=when)
        for seat in training_queue.pop(year, []):
            prior = skill[seat.holder]
            if seat.skill_version != prior.version:
                event(year, "registration_released", seat.holder, seat=seat.id, reason="version_changed")
                if not capacity([seat.holder], 1, 1, 1) or not right("campus", "enroll", "N", seat.holder, year):
                    continue
                seat = Seat(seat.id + "/renewal", seat.holder, year, year + 1, prior.version)
                event(year, "enrolled", seat.holder, seat=seat.id, execution_year=year)
            skill[seat.holder], reason = practice(
                seat, prior, year, True, True, right("campus", "practice", "N", seat.holder, year), seen)
            if reason == "completed":
                trained.add(seat.holder)
            event(year, reason, seat.holder, seat=seat.id, version=skill[seat.holder].version)
        if year == cfg["departure"] - 1 and scenario == "mentoring":
            # The entrant has a separately attested starting assessment, with a named tutor still present.
            skill["technical"] = Skill(Fraction(1, 3), year, year + 1, skill["technical"].version + 1)
            apprentice = Seat("mentor/technical", "technical", year, year + 1, skill["technical"].version)
            event(year, "enrolled", "technical", seat=apprentice.id, execution_year=year)
            skill["technical"], reason = practice(apprentice, skill["technical"], year, True, senior["technical"],
                right("mentor", "practice", "N", "technical", year), seen)
            if reason == "completed":
                trained.add("technical")
            event(year, reason, "technical", seat=apprentice.id)
        if year == cfg["departure"] and scenario in {"loss", "mentoring"}:
            senior["technical"] = False
            event(year, "expert_departed", "technical")

        shared = {"archive", "power", "bench", "route", "handling", "equipment", "research_right"}
        if scenario == "no_route":
            shared -= {"handling", "bench"}
        rivals = scenario in {"rivalry", "private", "private_exit"}
        # One scarce research slot in rivalry; private scenarios have a separate funded partner.
        team_slots = ({"public-bio", "parallel-bio"} if scenario in {"private", "private_exit"} else
                      {["public-bio", "parallel-bio"][year % 2]} if rivals else {"public-bio"})
        private_active = scenario in {"private", "private_exit"}
        biological_reallocation = (cfg["biology_transfer"] if scenario == "biology"
                                  and right("chair", "fund", "N", "public-bio", year) and year < 30 else 0)
        requests = {}
        for key, project in projects.items():
            external = shared | ({"partner"} if key == "parallel-bio" and private_active else set())
            is_eligible = allowed(project["groups"], external)
            working = project["state"] not in {"withdrawn", "exhausted", "production"}
            if key == "public-bio" and scenario == "abandon" and year == cfg["withdrawal"]:
                project["state"] = "withdrawn"
                working = False
                event(year, "withdrawn", key, retained=project["knowledge_retained"])
            if key == "parallel-bio" and scenario == "private_exit" and year == cfg["private_exit"]:
                project["state"] = "withdrawn"
                working = False
                event(year, "withdrawn", key, retained=project["knowledge_retained"])
            if key.endswith("-bio") and project["state"] == "research":
                working = working and key in team_slots
            if key == "parallel-bio" and not rivals:
                working = False
            if key == "workshop" and scenario == "interrupted" and cfg["pause"][0] <= year < cfg["pause"][1]:
                working = False
            project["eligible"] = is_eligible
            project["external"] = sorted(external)
            transfer = biological_reallocation if key == "public-bio" else -biological_reallocation if key == "workshop" else 0
            requests[key] = project["credits"] + transfer if i.eligible([is_eligible], working) else 0

        available = cfg["annual_credits"] - education
        allocations = {}
        for key in ["public-bio", "workshop", "school-method", "terminal", "parallel-bio"]:
            allocations[key] = min(available, requests[key])
            available -= allocations[key]
        budgets.append({"year": year, "allocation": allocations, "requested": requests, "education": education,
                        "unspent": available, "biology_transfer": biological_reallocation})
        next_usage = {}
        prior_supply = any(p["id"] == "workshop" and p["usage"].get("N", {}).get("available_service")
                           for p in projects.values())
        for key, project in projects.items():
            credits = allocations[key]
            state = project["state"]
            domain = project["domain"]
            experienced = senior[domain] or (domain in trained and skill[domain].end > year
                                            and skill[domain].score >= Fraction(cfg["training_threshold"]))
            if credits and state == "research":
                rate = Fraction(credits * (2 if experienced else 1), cfg["base_rate_denominator"])
                if scenario == "stagnation":
                    rate /= cfg["stagnation_divisor"]
                base_rate = rate
                if key == "terminal" and prior_supply:
                    rate *= terminal_rate_factor
                old = project["exposure"]
                project["exposure"] = crossing(old, 1, rate)
                if key == "terminal":
                    terminal_trace.append({
                        "year": year, "attempt": project["attempt"], "credits": credits,
                        "prior_workshop_service": prior_supply, "base_rate": str(base_rate),
                        "effective_rate": str(rate), "before": old, "after": project["exposure"],
                    })
                if project["exposure"]["event_time"] is not None:
                    project["state"] = "candidate"
                    project["first_candidate"] = project.get("first_candidate", year)
                    project["candidate_year"] = year
                    project["evidence"] = []
                    event(year, "candidate", key, attempt=project["attempt"],
                          exposure=project["exposure"]["event_time"])
            elif credits and state == "candidate":
                index = len(project["evidence"])
                actor = project["actor"]
                lab = actor if index == 0 else f"{actor}/peer/{index}"
                outcome = ("positive" if draw(seed, key, project["attempt"], "replication", index, bound=8)
                           < cfg["replication_positive_out_of_8"] else "negative")
                row = evidence(f"{key}/{project['attempt']}/{index}", year, lab, lab + "/dataset", outcome)
                project["evidence"].append(row)
                result = validation_state(project["evidence"])
                event(year, "replication", key, evidence=row, adjudication=result["status"])
                if result["status"] == "SUPPORTED_UNDER_FIXTURE_POLICY":
                    project.update(state="corroborated", proof_tick=year, knowledge_retained=True,
                                   public=not (key == "parallel-bio" and private_active))
                    event(year, "corroborated", key, public=project["public"], candidate_year=project["candidate_year"])
                elif len(project["evidence"]) == 3 or result["status"] == "REFUTED_UNDER_FIXTURE_POLICY":
                    project["attempt"] += 1
                    exhausted = project["attempt"] == cfg["attempt_limit"]
                    project["state"] = "exhausted" if exhausted else "research"
                    project["exposure"] = threshold(seed, key, project["attempt"], cfg["threshold_quanta"])
                    event(year, "exhausted" if exhausted else "new_attempt", key, attempt=project["attempt"])
            elif credits and state == "corroborated" and domain != "biology":
                project["prototype_spend"] += credits
                if project["prototype_spend"] >= cfg["prototype_credits"]:
                    project["state"] = "prototype"
                    event(year, "prototype", key, cumulative_credits=project["prototype_spend"])
            elif credits and state == "prototype" and experienced:
                project["state"] = "production"
                event(year, "production", key)

            statuses = {}
            for site in cfg["sites"]:
                service = state == "production" and project["state"] == "production"
                equipment = project["eligible"] and (site == "N" or scenario != "constrained")
                permission = right("operator", "deploy", site, key, year, recognized=project["public"])
                maintained = not (scenario == "interrupted" and key == "workshop" and
                                  cfg["pause"][0] <= year < cfg["pause"][1])
                experienced_here = experienced and (site == "N" or project["public"])
                archive = ["method"] if project["knowledge_retained"] and (site == "N" or project["public"]) else []
                statuses[site] = use(archive, experienced_here, equipment, permission,
                                     service, maintained, demand=True)
                if project["usage"].get(site) != statuses[site]:
                    event(year, "service", key, site=site, **statuses[site])
                if statuses[site]["adopted"] and site not in project["installed"]:
                    project["installed"][site] = year
                    event(year, "adopted", key, site=site)
                totals[site] += int(statuses[site]["available_service"])
            next_usage[key] = statuses
        for key, status in next_usage.items():
            projects[key]["usage"] = status

        if year + 1 in spec["horizons"]:
            candidates = [e for e in events if e["stage"] == "candidate"]
            validated = [e for e in events if e["stage"] == "corroborated"]
            observations.append({
                "horizon": year + 1, "candidate_count": len(candidates), "corroboration_count": len(validated),
                "adopters": sum(len(p["installed"]) for p in projects.values()),
                "service_years": dict(totals), "statuses": {key: p["state"] for key, p in projects.items()},
                "credits": sum(sum(b["allocation"].values()) + b["education"] for b in budgets),
                "refutations_or_exhaustions": sum(e["stage"] in {"new_attempt", "exhausted"} for e in events),
                "private_priority": next((e["project"] for e in sorted(validated, key=lambda e: (e["year"], e["project"]))
                    if e["project"].endswith("-bio")), None)
            })
            histories.append({"year": year + 1, "projects": deepcopy(projects),
                              "skills": {k: str(v.score) for k, v in skill.items()}})
    return {"seed": seed, "scenario": scenario, "budget": budgets, "events": events,
            "observations": observations, "snapshots": histories}
