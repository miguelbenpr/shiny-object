# Checking whether the plan fits

Use when deadlines, workloads or costs are hard to add up by eye. Build the data from the project. Don't ask the user for JSON. Without Python, or if the case needs another representation, check with a table or equivalent calculation. Do simple sums directly.

## Preparation

- Pick a common integer unit (for example, 30-minute blocks) and an origin 0. Convert working days, waits, time zones and days off to the same scale. Use windows when there are interruptions. Don't add calendar days to working hours as if interchangeable.
- Include remaining work, fixes, validation and delivery. Say where ranges come from. Separate human effort from external waits. Don't assign an invented duration to tasks with no estimate; calculate the maximum time left and say what's missing.
- List tasks in dependency order and, per owner, in the chosen execution order. One identifier per person, even when referred to by role (the checker ignores upper/lower case). Give namesakes different identifiers. Each task is one continuous block; split divisible work and chain the parts. If several people are needed at once, check their schedules separately.
- Run from the skill root with Python 3, JSON on standard input.

```sh
python3 scripts/check_plan.py <<'JSON'
{
  "deadline": 8, "budget": 12000,
  "windows": {"Ana": [[0, 4], [5, 9]]},
  "tasks": [
    {"id":"sample", "who":"Ana", "duration":[2,3], "cost":[8000,10000]},
    {"id":"reply", "who":null, "duration":2, "after":["sample"], "cost":0},
    {"id":"sheet", "who":"Ana", "duration":1, "after":["sample"], "cost":0},
    {"id":"review", "who":"Ana", "duration":[1,2], "after":["reply","sheet"], "cost":2500}
  ]
}
JSON
```

- Every task needs a unique `id`, `who` (null only for waits or milestones with no resource) and `duration` (integer or min/max pair). Optional: `after` (prerequisites), `from` (earliest start) and `cost` in minor units of one currency (e.g. cents), integer or pair. Use 0 only if you know there's no spend. Omit unknown costs.
- `deadline`, `budget` and `windows` are optional. Adjacent windows of one owner are merged. Check any overlap. Count from start inclusive to end exclusive. With no window for a resource, continuous availability is assumed and duration may be underestimated; say so if it matters.

## Reading the result

For the example in hours and euro cents, work ends at hour 6 or 7 with 1–2 h of slack. Cost runs from €105 to €125. With €120 available, the expensive end is €5 short. The deadline alone doesn't justify committing the spend.

- Read `short` and `long` as the extremes of the data entered, without probabilities. If only the short case fits, propose a concrete adjustment and recalculate. When blocked, first check the order of independent tasks and the windows. The script simulates one order; it doesn't optimize or prove impossibility.
- Examine the chain that sets the delivery, each person's load and any intermediate deadline. Check cash by date, pauses, risks outside the range and unmodelled requirements separately. With missing costs, report the known subtotal and that the balance is open. If the known minimum already exceeds the budget, flag the minimum shortfall without waiting for other prices. Check the decisive result a second way. Show the user the consequence and the alternative, not the technical output.
