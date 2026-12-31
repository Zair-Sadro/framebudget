"""Dependency-free frame time report and comparison for game QA."""
import argparse
import csv
import json
import math
import statistics
import sys
from dataclasses import asdict, dataclass

@dataclass(frozen=True)
class Metrics:
    samples: int
    fps: float
    median_ms: float
    p95_ms: float
    worst_ms: float
    over_33ms_pct: float
    short_capture: bool

def read_frames(stream, column="frame_ms"):
    reader = csv.DictReader(stream)
    if reader.fieldnames:
        reader.fieldnames[0] = reader.fieldnames[0].removeprefix("\ufeff")
    if not reader.fieldnames or column not in reader.fieldnames:
        raise ValueError(f"missing CSV column: {column}")
    frames = []
    for row in reader:
        try:
            value = float(row[column])
        except (ValueError, TypeError):
            raise ValueError(f"line {reader.line_num}: invalid frame time") from None
        if not math.isfinite(value) or value <= 0:
            raise ValueError(f"line {reader.line_num}: frame time must be finite and positive")
        frames.append(value)
    if not frames:
        raise ValueError("capture has no frames")
    return frames

def summarize(frames):
    values = sorted(frames)
    if not values or any(not math.isfinite(x) or x <= 0 for x in values):
        raise ValueError("expected nonempty finite positive frame times")
    n = len(values)
    return Metrics(n, 1000 / statistics.mean(values), statistics.median(values),
                   values[math.ceil(.95 * n)-1], values[-1],
                   100 * sum(x > 1000/30 for x in values) / n, n < 120)

def compare(baseline, candidate, min_fps=30, max_p95_ms=50):
    if any(not math.isfinite(v) or v <= 0 for v in (min_fps, max_p95_ms)):
        raise ValueError("thresholds must be finite and positive")
    a, b = summarize(baseline), summarize(candidate)
    return {"baseline": asdict(a), "candidate": asdict(b),
            "fps_change_pct": 100 * (b.fps/a.fps - 1),
            "p95_change_pct": 100 * (b.p95_ms/a.p95_ms - 1),
            "thresholds": {"min_fps": min_fps, "max_p95_ms": max_p95_ms},
            "passes": b.fps >= min_fps and b.p95_ms <= max_p95_ms}

def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("baseline", help="CSV path")
    p.add_argument("candidate", nargs="?", help="optional comparison CSV")
    p.add_argument("--column", default="frame_ms")
    p.add_argument("--min-fps", type=float, default=30)
    p.add_argument("--max-p95-ms", type=float, default=50)
    args = p.parse_args(argv)
    try:
        with open(args.baseline, encoding="utf-8-sig", newline="") as f:
            a = read_frames(f, args.column)
        if args.candidate:
            with open(args.candidate, encoding="utf-8-sig", newline="") as f:
                b = read_frames(f, args.column)
            result = compare(a, b, args.min_fps, args.max_p95_ms)
        else:
            result = asdict(summarize(a))
        print(json.dumps(result, indent=2, allow_nan=False))
    except (ValueError, OSError) as e:
        print(f"framebudget: {e}", file=sys.stderr)
        return 1
    return 2 if result.get("passes") is False else 0

if __name__ == "__main__":
    sys.exit(main())
