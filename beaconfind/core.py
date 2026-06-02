"""Beacon detection: low-jitter periodicity in per-pair connection timing."""
from __future__ import annotations

import csv
import io
import json
import os
import statistics
from dataclasses import asdict, dataclass
from datetime import datetime
from typing import Dict, List, Tuple, Union


@dataclass
class Beacon:
    src: str
    dst: str
    count: int
    period_s: float
    jitter_pct: float
    confidence: int

    def to_dict(self) -> dict:
        return asdict(self)


def _to_epoch(ts: Union[str, int, float]) -> float:
    if isinstance(ts, (int, float)):
        return float(ts)
    s = str(ts).strip().replace("Z", "+00:00")
    try:
        return datetime.fromisoformat(s).timestamp()
    except ValueError:
        return float(s)  # last resort: numeric string


def load_connections(path: str) -> List[Tuple[float, str, str]]:
    if not os.path.exists(path):
        raise FileNotFoundError(f"File not found: {path}")
    with open(path, encoding="utf-8") as f:
        text = f.read()
    rows: List[Tuple[float, str, str]] = []
    if path.endswith(".json") or text.lstrip().startswith("["):
        for r in json.loads(text):
            rows.append((_to_epoch(r.get("timestamp", r.get("ts"))),
                         str(r.get("src", r.get("source", ""))),
                         str(r.get("dst", r.get("dest", r.get("destination", ""))))))
        return rows
    reader = csv.DictReader(io.StringIO(text))
    for r in reader:
        r = {(k or "").strip().lower(): v for k, v in r.items()}
        ts = r.get("timestamp") or r.get("time") or r.get("ts")
        src = r.get("src") or r.get("source") or r.get("src_ip") or ""
        dst = r.get("dst") or r.get("dest") or r.get("destination") or r.get("dst_ip") or ""
        if ts:
            rows.append((_to_epoch(ts), str(src), str(dst)))
    return rows


def detect(connections: List[Tuple[float, str, str]],
           min_events: int = 6, max_jitter: float = 0.15) -> List[Beacon]:
    """Flag (src,dst) pairs whose callbacks are suspiciously regular."""
    pairs: Dict[Tuple[str, str], List[float]] = {}
    for ts, src, dst in connections:
        pairs.setdefault((src, dst), []).append(ts)

    beacons: List[Beacon] = []
    for (src, dst), times in pairs.items():
        if len(times) < min_events:
            continue
        times.sort()
        deltas = [b - a for a, b in zip(times, times[1:]) if b - a > 0]
        if len(deltas) < 2:
            continue
        mean = statistics.mean(deltas)
        if mean <= 0:
            continue
        cv = statistics.pstdev(deltas) / mean   # coefficient of variation = jitter
        if cv <= max_jitter:
            confidence = round((1 - min(cv, 1.0)) * 100)
            beacons.append(Beacon(src, dst, len(times), round(mean, 1),
                                  round(cv * 100, 1), confidence))

    beacons.sort(key=lambda b: -b.confidence)
    return beacons
