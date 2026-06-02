"""Tests for beaconfind."""
import random

from beaconfind import detect


def _regular(src, dst, start, period, n, jitter=0):
    random.seed(1)
    return [(start + i * period + (random.uniform(-jitter, jitter) if jitter else 0), src, dst)
            for i in range(n)]


def test_detects_clean_beacon():
    conns = _regular("10.0.0.1", "evil.com", 1000, 60, 20)
    beacons = detect(conns)
    assert len(beacons) == 1
    b = beacons[0]
    assert b.dst == "evil.com"
    assert 58 <= b.period_s <= 62
    assert b.confidence >= 95


def test_low_jitter_beacon_still_caught():
    conns = _regular("10.0.0.1", "evil.com", 1000, 60, 20, jitter=3)
    assert any(b.dst == "evil.com" for b in detect(conns, max_jitter=0.2))


def test_irregular_traffic_not_flagged():
    random.seed(2)
    conns = [(1000 + sum(random.randint(1, 300) for _ in range(i)), "u", "news.com")
             for i in range(20)]
    assert detect(conns, max_jitter=0.15) == []


def test_too_few_events_ignored():
    conns = _regular("a", "b", 0, 60, 3)
    assert detect(conns, min_events=6) == []


def test_multiple_pairs_separated():
    conns = _regular("a", "b", 0, 60, 10) + _regular("c", "d", 0, 30, 10)
    beacons = detect(conns)
    dsts = {b.dst for b in beacons}
    assert dsts == {"b", "d"}
