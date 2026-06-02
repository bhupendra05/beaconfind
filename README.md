# beaconfind 📡🎯

**Malware phones home on a clock — that regularity is its tell.** `beaconfind` hunts C2 beacons hiding in millions of connection logs by measuring **timing periodicity**: a destination contacted every ~60s with tiny jitter is almost never a human. Pure signal analysis, offline, zero dependencies.

[![Python](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org)
[![Dependencies](https://img.shields.io/badge/dependencies-0-brightgreen.svg)](pyproject.toml)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

```text
$ beaconfind connections.csv

📡 beaconfind — 12,403 connections · 2 suspected beacon(s)

  🚨 [conf 97%] 10.0.0.14 → cdn-update.evil.com
        every ~60s · jitter 3% · 142 callbacks over 2.4h
  🔴 [conf 88%] 10.0.0.31 → 198.51.100.7:443
        every ~300s · jitter 9% · 48 callbacks over 4.0h
```

## How it works
For each `(source → destination)` pair, it computes the **inter-arrival times**, then the **coefficient of variation** (`stdev / mean`). Real user traffic is bursty and irregular (high variation); an automated beacon is metronomic (low variation). Low CV + enough callbacks ⇒ likely C2. Reports the period, jitter, count, and a confidence score.

## Input
A CSV (`timestamp,src,dst`) or JSON list. `timestamp` is epoch seconds or ISO-8601.

## Usage
```bash
beaconfind connections.csv
beaconfind conns.json --min-events 8 --max-jitter 0.2
beaconfind connections.csv --json
```

## Install
```bash
pip install beaconfind
```

## License
MIT
