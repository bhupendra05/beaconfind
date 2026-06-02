"""Command-line entrypoint: `beaconfind`."""
from __future__ import annotations

import argparse
import json
import sys
from typing import List, Optional, Sequence

from .core import Beacon, detect, load_connections


def _fmt_period(s: float) -> str:
    if s < 90:
        return f"~{s:.0f}s"
    if s < 5400:
        return f"~{s / 60:.0f}m"
    return f"~{s / 3600:.1f}h"


def _render(total: int, beacons: List[Beacon]) -> str:
    out = [f"\n📡 beaconfind — {total} connections · {len(beacons)} suspected beacon(s)\n"]
    if not beacons:
        out.append("🟢 No regular-interval beaconing detected.\n")
        return "\n".join(out)
    for b in beacons:
        span_h = b.count * b.period_s / 3600
        icon = "🚨" if b.confidence >= 95 else "🔴" if b.confidence >= 85 else "🟠"
        out.append(f"  {icon} [conf {b.confidence}%] {b.src} → {b.dst}")
        out.append(f"        every {_fmt_period(b.period_s)} · jitter {b.jitter_pct:.0f}% · "
                   f"{b.count} callbacks over {span_h:.1f}h")
    out.append("")
    return "\n".join(out)


def main(argv: Optional[Sequence[str]] = None) -> int:
    p = argparse.ArgumentParser(prog="beaconfind",
                                description="Detect C2 beacons by timing regularity.")
    p.add_argument("file", help="connection log: CSV (timestamp,src,dst) or JSON")
    p.add_argument("--min-events", type=int, default=6)
    p.add_argument("--max-jitter", type=float, default=0.15, help="max coefficient of variation")
    p.add_argument("--json", action="store_true")
    args = p.parse_args(argv)

    try:
        conns = load_connections(args.file)
    except (FileNotFoundError, ValueError, json.JSONDecodeError) as e:
        print(f"Error: {e}", file=sys.stderr)
        return 3

    beacons = detect(conns, min_events=args.min_events, max_jitter=args.max_jitter)
    if args.json:
        print(json.dumps({"connections": len(conns), "beacons": [b.to_dict() for b in beacons]},
                         indent=2))
    else:
        print(_render(len(conns), beacons))
    return 2 if beacons else 0


if __name__ == "__main__":
    sys.exit(main())
