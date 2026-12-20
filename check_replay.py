"""Cross-check fixed receipts, shuffled inputs, and the opt-in request generator."""
import argparse
import json
from pathlib import Path

from replay import FILES, control, events, evidence, load_pairs, reference, run, score
from rerun import prepare


def require(condition, label):
    if not condition:
        raise ValueError(label)


def check(root):
    receipts = Path(__file__).with_name("engine-receipts.jsonl")
    fixed = [json.loads(s) for s in receipts.read_text(encoding="utf-8").splitlines()]
    actual = {(r["id"], r["arm"]): r["roots"] for r in fixed}
    require(len(fixed) == len(actual) == 222, "missing or duplicate engine receipts")
    report = run(root)
    for model, expected in zip(FILES, ((74, 33, 73, 32), (74, 65, 74, 65)), strict=True):
        stats = report[model]
        got = tuple(stats[arm][key] for key in ("hit", "strict") for arm in ("clean", "conflict"))
        require(got == expected, "archive counts")
        prepared = prepare(root, model)
        require(len(prepared) == 222, "request count")
        require(len(set((i, arm) for i, arm, *_ in prepared)) == 222, "duplicate request")
        for _, arm, body, _, _ in prepared:
            msg = body["messages"][1]["content"]
            rows = msg.split("\n\nQUESTION")[0].splitlines()[2:]
            require(len(rows) == (3 if arm == "filtered" else 4), "wrong statement count")
            require(body["model"] == model and body.get("think", False) is False, "model settings")
        for i, a, b in load_pairs(root, model):
            clean, conflict = evidence(a), evidence(b)
            packets = {"clean": clean, "conflict": conflict, "pooled": sorted(set(clean + conflict))}
            for arm, packet in packets.items():
                values = [packet[p - 1] for p in actual[i, arm]]
                shuffled = packet[::-1]
                kept = reference(shuffled, events(shuffled))
                require(kept == control(packet) == values, f"receipt {i} {arm}")
    unknown = [(2, "New material"), (1, "Earlier material")]
    require(control(unknown) == sorted(unknown), "unparsed facts dropped")
    require(score("red and blue", ["red"], ["blue"]) ==
            {"hit": 1, "strict": 0, "old_only": 0, "both": 1}, "mixed answer")
    print("Checked 296 archived scores, 222 unique engine receipts and 444 request templates.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("upstream", type=Path)
    check(parser.parse_args().upstream)
