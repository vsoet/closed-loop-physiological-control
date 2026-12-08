"""Descriptive subject-level analysis; no inference across patient-days."""
import argparse
from collections import Counter
import json
from pathlib import Path
from statistics import mean, median

def summarize(rows):
    names = set()
    for row in rows:
        name = row["virtual_profile"]
        if name in names:
            raise ValueError(f"Duplicate profile: {name}")
        names.add(name)
        completed = row["stop_reason"] is None
        if (completed and row["recorded_minutes"] != row["requested_minutes"]) or row["recorded_minutes"] > row["requested_minutes"]:
            raise ValueError(f"Inconsistent completion for {name}")
    full = [r for r in rows if r["stop_reason"] is None]
    return dict(
        attempted_profiles=len(rows),
        completed_profiles=len(full),
        requested_virtual_days=sum(r["requested_minutes"] for r in rows) / 1440,
        recorded_virtual_days=sum(r["recorded_minutes"] for r in rows) / 1440,
        stop_reasons=dict(Counter(r["stop_reason"] for r in rows if r["stop_reason"])),
        completed_profile_cgm={
            k: {"mean": round(mean(r["cgm"][k] for r in full), 4),
                "median": round(median(r["cgm"][k] for r in full), 4)}
            for k in ("tir_70_180_pct", "tbr_lt70_pct", "tbr_lt54_pct", "cv_pct")
        } if full else None,
    )

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    args = parser.parse_args()
    source = json.loads(args.source.read_text())
    rows = source["runs"]
    out = {group: summarize([r for r in rows if r["virtual_profile"].startswith(group + "#")])
           for group in ("adult", "adolescent", "child")}
    out["all"] = summarize(rows)
    print(json.dumps(out, indent=2, sort_keys=True))

if __name__ == "__main__":
    main()
