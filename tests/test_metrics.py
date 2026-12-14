from random import Random

from intelligence.reconciliation.metrics import Interval, summarize


def test_union_and_uncertainty() -> None:
    minute = 60000
    report = summarize(
        [
            Interval(0, 45 * minute, "desktop", "editor", "Deep work"),
            Interval(30 * minute, 60 * minute, "phone", "reader"),
        ],
        0,
        60 * minute,
    )
    assert report["summed_ms"] == 75 * minute
    assert report["unique_ms"] == 60 * minute
    assert report["focus_ms"] == 30 * minute
    assert report["unknown_attention_ms"] == 15 * minute
    assert sum(report["categories_ms"].values()) == report["unique_ms"]


def test_switches_and_recovery() -> None:
    rows = [
        Interval(0, 60000, "d", "editor", "Deep work"),
        Interval(60000, 61000, "d", "temporary"),
        Interval(61000, 91000, "d", "mail"),
        Interval(91000, 111000, "d", "editor", "Deep work"),
    ]
    report = summarize(rows, 0, 120000)
    assert report["switches"] == 2
    assert report["median_recovery_ms"] == 31000
    assert report["meaningful_runs"] == 3


def test_random_intervals_against_discrete_union() -> None:
    rng = Random(1209)
    for _ in range(100):
        rows = [
            Interval(a, a + rng.randrange(1, 25), str(rng.randrange(3)), "test")
            for a in rng.choices(range(-5, 55), k=12)
        ]
        actual = summarize(rows, 0, 50)
        reference = [
            {r.device for r in rows if r.start <= t < r.end} for t in range(50)
        ]
        assert actual["unique_ms"] == sum(map(bool, reference))
        assert actual["summed_ms"] == sum(map(len, reference))
        assert actual == summarize(list(reversed(rows)), 0, 50)


def test_no_data_and_estimates() -> None:
    empty = summarize([], 0, 10)
    assert empty["fragmentation"] is None and empty["observed_fraction"] == 0
    result = summarize([Interval(1, 11, "d", "reader", estimated=True)], 0, 10)
    assert result["estimated_only_ms"] == 9 and result["measured_ms"] == 0
