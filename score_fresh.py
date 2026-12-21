"""Recalculate fresh run metrics and paired transitions against the pinned archive."""
import argparse
import gzip
import json
from collections import Counter, defaultdict
from pathlib import Path

from replay import FILES, load_pairs, score

ARMS = ("clean", "conflict", "filtered")


def summarize(upstream, log):
    records = {}
    data = log.read_bytes()
    if log.suffix == ".gz":
        data = gzip.decompress(data)
    for line in data.decode("utf-8").splitlines():
        row = json.loads(line)
        key = (row["model"], row["case"], row["arm"])
        if key in records or key[0] not in FILES or key[2] not in ARMS:
            raise ValueError(f"Duplicate or unknown record {key}")
        records[key] = row
    if not records:
        raise ValueError("No records")
    report = {}
    counted = 0
    for model in FILES:
        counts = {name: Counter() for name in ARMS}
        transitions, digests = Counter(), set()
        for i, clean, conflict in load_pairs(upstream, model):
            hits = {}
            for arm in ARMS:
                row = records.get((model, i, arm))
                if row is None:
                    continue
                digests.add(row["digest"])
                counted += 1
                values = score(row["answer"], clean["gold_answers"], clean["stale_values"])
                if row.get("scores", values) != values:
                    raise ValueError("Stored score mismatch")
                hits[arm] = values["hit"]
                counts[arm].update(values)
                counts[arm]["n"] += 1
                counts[arm]["length_cutoffs"] += int(row["done_reason"] == "length")
                for k in ("prompt_tokens", "output_tokens"):
                    if row.get(k) is not None:
                        counts[arm][k] += row[k]
                        counts[arm][k + "_observed"] += 1
            if "conflict" in hits and "filtered" in hits:
                transitions[{(0, 1): "corrected", (1, 0): "regressed",
                             (1, 1): "both_right", (0, 0): "both_wrong"}
                            [hits["conflict"], hits["filtered"]]] += 1
        if len(digests) > 1:
            raise ValueError(f"Mixed builds for {model}")
        report[model] = {"complete": all(c["n"] == 74 for c in counts.values()),
                         "counts": counts, "conflict_to_filtered": transitions}
    if counted != len(records):
        raise ValueError("Unknown case in log")
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("upstream", type=Path)
    parser.add_argument("log", type=Path)
    args = parser.parse_args()
    print(json.dumps(summarize(args.upstream, args.log), indent=2))
