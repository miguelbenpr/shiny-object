"""Simulate a given work order in two scenarios. JSON on stdin. Standard library only."""
import json
import sys
import unicodedata


def require(condition, message):
    if not condition:
        raise ValueError(message)


def integer(value, key):
    require(type(value) is int and value >= 0, f"{key} must be a non-negative integer")
    return value


def name(value):
    require(isinstance(value, str) and value.strip() == value and value, "Empty name or surrounding spaces")
    return value


def pair(value, key):
    if not isinstance(value, list):
        value = [value, value]
    require(len(value) == 2, f"{key} needs a value or a pair")
    a, b = [integer(n, key) for n in value]
    require(a <= b, f"Reversed range in {key}")
    return a, b


def normalize(plan):
    """Merge spellings of the same owner without altering the input."""
    people = {}

    def label(value):
        form = " ".join(unicodedata.normalize("NFC", name(value)).split())
        return people.setdefault(form.casefold(), form)

    tasks = [dict(t, who=label(t["who"])) if t["who"] is not None else dict(t)
              for t in plan["tasks"]]
    windows = {}
    for key, intervals in plan.get("windows", {}).items():
        who = label(key)
        require(who not in windows, f"Two calendars for {who}. Merge them first")
        merged = []
        for start, end in intervals:
            if merged and merged[-1][1] == start:
                merged[-1][1] = end
            else:
                merged.append([start, end])
        windows[who] = merged
    return dict(plan, tasks=tasks, windows=windows)


def validate(plan):
    require(isinstance(plan, dict) and not set(plan) - {"deadline", "budget", "windows", "tasks"},
           "Check the plan fields")
    for field in ("deadline", "budget"):
        if field in plan:
            integer(plan[field], field)
    tasks = plan.get("tasks")
    require(isinstance(tasks, list) and tasks, "No tasks")
    seen, people = set(), set()
    for t in tasks:
        require(isinstance(t, dict) and not set(t) - {"id", "who", "duration", "after", "from", "cost"},
               "Check the task fields")
        key = name(t.get("id"))
        require(key not in seen, f"Duplicate ID {key}")
        require("who" in t, f"Missing who in {key}")
        if t["who"] is not None:
            people.add(name(t["who"]))
        pair(t.get("duration"), key + " duration")
        integer(t.get("from", 0), key + " from")
        if t.get("cost") is not None:
            pair(t["cost"], key + " cost")
        previous_list = t.get("after", [])
        require(isinstance(previous_list, list), f"after must be a list in {key}")
        for previous in previous_list:
            require(name(previous) in seen, f"{key} needs {previous} first. Check order, missing tasks or cycles")
        seen.add(key)
    windows = plan.get("windows", {})
    require(isinstance(windows, dict), "Check the windows")
    def canon(value):
        return " ".join(unicodedata.normalize("NFC", name(value)).split()).casefold()
    require({canon(v) for v in windows} <= {canon(p) for p in people}, "Unknown owner in windows")
    for person, intervals in windows.items():
        require(isinstance(intervals, list), f"Check the windows of {person}")
        last_end = -1
        for interval in intervals:
            require(isinstance(interval, list), "Each window needs [start, end]")
            a, b = pair(interval, person)
            require(last_end <= a < b, f"Sort and check overlapping windows of {person}")
            last_end = b


def simulate(plan, index):
    end, last, load, slots = {}, {}, {}, {}
    windows = plan.get("windows", {})
    for t in plan["tasks"]:
        key, who = t["id"], t["who"]
        duration = pair(t["duration"], "duration")[index]
        previous_list = list(t.get("after", []))
        if who in last:
            previous_list.append(last[who])
        start = max([t.get("from", 0)] + [end[p] for p in previous_list])
        if who in windows and duration:
            start = next((max(a, start) for a, b in windows[who]
                           if max(a, start) + duration <= b), None)
            if start is None:
                return {"blocked": key, "owner": who, "cause": "no window long enough",
                        "previous_slots": slots}
        if who is not None:
            last[who] = key
            load[who] = load.get(who, 0) + duration
        end[key] = start + duration
        slots[key] = [start, end[key]]
    finish = max(end.values())
    result = {"slots": slots, "load": load, "end": finish}
    if "deadline" in plan:
        result["time_slack"] = plan["deadline"] - finish
    return result


def calculate(plan):
    validate(plan)
    plan = normalize(plan)
    unknown = [t["id"] for t in plan["tasks"] if t.get("cost") is None]
    costs = [pair(t["cost"], "cost") for t in plan["tasks"] if t.get("cost") is not None]
    totals = [sum(c[i] for c in costs) for i in (0, 1)]
    result = {"short": simulate(plan, 0), "long": simulate(plan, 1),
                 "known_cost": totals, "unconfirmed_cost": unknown}
    if "budget" in plan:
        balance = [plan["budget"] - n for n in totals]
        if not unknown:
            result["balance_short_long"] = balance
        if balance[0] < 0:
            result["minimum_shortfall"] = -balance[0]
            result["budget_status"] = "exceeded even at the known minimum"
        elif balance[1] < 0:
            result["budget_status"] = "may be exceeded with known costs"
        elif unknown:
            result["budget_status"] = "waiting for costs"
        else:
            result["budget_status"] = "within the modelled budget"
    return result


def unique_object(pairs):
    require(len(dict(pairs)) == len(pairs), "Repeated JSON fields")
    return dict(pairs)


if __name__ == "__main__":
    try:
        print(json.dumps(calculate(json.load(sys.stdin, object_pairs_hook=unique_object)), ensure_ascii=False))
    except ValueError as error:
        sys.exit(f"Invalid data. {error}")
