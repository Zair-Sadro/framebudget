# FrameBudget

A small, dependency-free Python CLI for comparing frame-time captures during game QA.
It reports actual throughput (frames divided by elapsed time), median and nearest-rank p95 frame time, worst frame and time-budget misses. Compare before/after captures against explicit thresholds without mistaking an average FPS for smoothness.

## Quick start

Python 3.9+ required. No network, telemetry, credentials or dependencies.

```sh
python framebudget.py examples/baseline.csv examples/candidate.csv --min-fps 30 --max-p95-ms 50
python -m unittest discover -s tests -v
```

CSV format: one positive finite frame duration in milliseconds per row, with header `frame_ms`. Use `--column` for another header. The examples are synthetic, not real benchmark measurements.

Exit codes: 0 = report or threshold pass; 1 = invalid input or I/O error; 2 = threshold fail. Short captures (<120 frames) are marked; passing a short capture does not establish release readiness.

## How to compare responsibly

Use the same scene, camera, hardware, resolution, graphics setting and warm-up. Run A/B/A rather than selecting your best result. FPS is 1000 divided by arithmetic mean frame time; p95 uses nearest rank. Negative p95 change is good; positive FPS change is good. A threshold pass only checks the candidate against the specified absolute thresholds; it does not assert improvement over the baseline. The reported over-33ms share means frames exceeding 1000/30 milliseconds.

## Project status

Initial release. Open to issues, reproducible benchmark fixtures and contributions.
No claims of adoption, production validation or performance improvements are made.
The tool was motivated by the practical need to compare frame-time captures during independent game development, without sharing game code or private logs.

Licensed under MIT.
