"""All intervals are UTC milliseconds, half-open and clipped before aggregation."""

from collections import Counter, defaultdict
from dataclasses import dataclass
from statistics import median

VERSION = "intervals-v1"
CATEGORIES = (
    "Deep work",
    "Learning",
    "Administrative",
    "Communication",
    "Creative",
    "Intentional recreation",
    "Passive consumption",
    "Potential doomscrolling",
    "Personal maintenance",
    "Neutral",
    "Idle",
    "Unknown",
)
SYSTEM = {
    "searchhost.exe",
    "shellexperiencehost.exe",
    "startmenuexperiencehost.exe",
    "credentialuibroker.exe",
}


@dataclass(frozen=True)
class Interval:
    start: int
    end: int
    device: str
    app: str
    category: str = "Unknown"
    estimated: bool = False


def summarize(rows: list[Interval], start: int, end: int) -> dict:
    if end <= start:
        raise ValueError("End must follow start")
    changes: dict[int, list[tuple[Interval, int]]] = defaultdict(list)
    for row in rows:
        left, right = max(row.start, start), min(row.end, end)
        if left < right:
            changes[left].append((row, 1))
            changes[right].append((row, -1))
    active: Counter[Interval] = Counter()
    device_ms: Counter[str] = Counter()
    categories: Counter[str] = Counter()
    runs: list[tuple[int, int, Interval]] = []
    unique = uncertain = measured = 0
    previous = start
    for point in sorted(changes):
        if active:
            delta = point - previous
            unique += delta
            devices = {r.device for r in active}
            for device in devices:
                device_ms[device] += delta
            if any(not row.estimated for row in active):
                measured += delta
            if len(active) == 1:
                row = next(iter(active))
                categories[row.category] += delta
                if (
                    runs
                    and runs[-1][1] == previous
                    and runs[-1][2].app == row.app
                    and runs[-1][2].device == row.device
                    and runs[-1][2].category == row.category
                ):
                    runs[-1] = (runs[-1][0], point, row)
                else:
                    runs.append((previous, point, row))
            else:
                uncertain += delta
                categories["Unknown"] += delta
        for row, direction in changes[point]:
            active[row] += direction
            if not active[row]:
                del active[row]
        previous = point
    meaningful = [
        (a, b, r) for a, b, r in runs if b - a >= 5000 and r.app.lower() not in SYSTEM
    ]
    switches = 0
    returns = []
    focus = []
    sessions = []
    interrupted: dict[tuple[str, str], int] = {}
    prior = None
    for a, b, row in meaningful:
        ident = (row.device, row.app)
        if prior and a - prior[1] <= 30000:
            if (prior[2].device, prior[2].app) != ident:
                switches += 1
                if prior[2].category == "Deep work":
                    interrupted[(prior[2].device, prior[2].app)] = prior[1]
        else:
            interrupted.clear()
        if row.category == "Deep work":
            if ident in interrupted:
                returns.append(a - interrupted.pop(ident))
            focus.append(b - a)
        sessions.append(b - a)
        prior = (a, b, row)
    rate = switches * 3600000 / unique if unique else None
    return {
        "version": VERSION,
        "device_ms": dict(device_ms),
        "summed_ms": sum(device_ms.values()),
        "unique_ms": unique,
        "unknown_attention_ms": uncertain,
        "categories_ms": dict(categories),
        "measured_ms": measured,
        "observed_fraction": measured / (end - start),
        "estimated_only_ms": unique - measured,
        "switches": switches,
        "switches_per_hour": rate,
        "median_run_ms": median(sessions) if sessions else None,
        "short_runs": sum(d < 60000 for d in sessions),
        "meaningful_runs": len(sessions),
        "focus_ms": sum(focus),
        "longest_focus_ms": max(focus, default=0),
        "median_recovery_ms": median(returns) if returns else None,
        "fragmentation": round(
            100
            * (
                0.5 * min((rate or 0) / 30, 1)
                + 0.3 * sum(d < 60000 for d in sessions) / len(sessions)
                + 0.2 * (1 - min(median(sessions) / 300000, 1))
            )
        )
        if sessions
        else None,
    }
