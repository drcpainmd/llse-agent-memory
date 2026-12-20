"""Rescore frozen answers and test evidence selection. Python 3.10+, offline.
See STUDY.md for upstream attribution, limitations and the optional model run.
"""
import argparse
import ast
import hashlib
import json
import re
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

REVISION = "d15df5d2fb78ccd58d1981d69861d345451258c7"
FILES = {
    "qwen2.5:7b-instruct": (
        "results/19_final_controlled_qwen25.jsonl",
        "d658be4885e7c729b55e47960d21c36613c8607be5076cbca270487ada29f3f1",
        "scripts/19_run_final_controlled_qwen25.py",
        "adc0c668269036a676af61cd434fa5febaa0af595c249929b3d4f87712fced18"),
    "qwen3:14b": (
        "results/20b_final_controlled_qwen3.jsonl",
        "61e0a32d6d235188c3771774f01dd65aed6e6064dddb1c97fc9511aa486cb123",
        "scripts/20_run_final_controlled_qwen3.py",
        "93afd42f6fb8a430de9674749f77e833ae264a02efa2133e8261ad04bcd6edd4"),
}
CLEAN = "latest_plus_3_unrelated"
CONFLICT = "old_plus_latest_plus_2_unrelated"


def checked(root, name, digest):
    raw = (root / name).read_bytes()
    if hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError(f"Unexpected content in {name}. Check out {REVISION}.")
    return raw.decode("utf-8")


def norm(s):
    return " ".join(re.sub(r"[^\w\s-]", " ", s.casefold()).split())


def score(answer, gold, old):
    a = norm(answer)
    hits = [norm(v) for v in gold if norm(v)]
    past = [norm(v) for v in old if norm(v)]
    current = any(v in a for v in hits)
    obsolete = any(v in a for v in past)
    return {"hit": int(current), "strict": int(a in hits),
            "old_only": int(obsolete and not current), "both": int(obsolete and current)}


def load_pairs(root, model):
    name, digest, _, _ = FILES[model]
    rows = defaultdict(dict)
    for line in checked(root, name, digest).splitlines():
        r = json.loads(line)
        pair = rows[r["question_index"]]
        if r["model"] != model or r["condition"] in pair or len(r["evidence_statements"]) != 4:
            raise ValueError("Unexpected archive row")
        pair[r["condition"]] = r
    if len(rows) != 74:
        raise ValueError("Incomplete archive")
    for index in sorted(rows):
        clean, conflict = rows[index][CLEAN], rows[index][CONFLICT]
        if any(clean[k] != conflict[k] for k in ("question", "gold_answers", "stale_values")):
            raise ValueError("Mismatched pair")
        yield index, clean, conflict


def evidence(r):
    # Only chronological ID and text pass to the adapter. Drop the optional
    # 'value' field in the archive, which would give away the obsolete row.
    return sorted((x["number"], x["text"]) for x in r["evidence_statements"])


# A deliberately narrow parser for single-valued English benchmark templates.
# No QA answer, model output or statement ID is part of a semantic key.
RELATION = re.compile(
    r"^(.+?) (is associated with the sport of|is famous for|was created in the country of|"
    r"plays the position of|is a citizen of|is located in the continent of|"
    r"is affiliated with the religion of|died in the city of|was founded in the city of|"
    r"was performed by|was developed by|is located in the city of|is married to|"
    r"speaks the language of|works in the field of|is employed by|was created by|"
    r"was founded by|is) (.+)\.$")


def slot(text):
    match = RELATION.fullmatch(unicodedata.normalize("NFC", text).strip())
    if not match:
        return None
    entity, relation, _ = match.groups()
    if relation == "is" and not (entity.startswith("The ") or entity.endswith("'s child")):
        return None
    return (entity, relation)


def events(packet):
    """Produce public LLSE Free replacement events. A task denotes a fact slot.
    Completed means recorded. No truth value is assigned to the content.
    """
    changes, tasks, previous = [], {}, {}
    for pos, (number, text) in enumerate(sorted(packet), 1):
        key = slot(text) or ("unparsed", number)
        task = tasks.setdefault(key, len(tasks) + 1)
        item = {"task": task, "fact": "completed"}
        if task in previous:
            item["replace"] = previous[task]
        previous[task] = pos
        changes.append(item)
    return changes


def control(packet):
    """Independent dictionary baseline, same parser. Unknowns remain separate."""
    last = {}
    for number, text in sorted(packet):
        key = slot(text) or ("unparsed", number)
        last[key] = (number, text)
    return sorted(last.values())


def reference(packet, changes):
    """Public contract replay. The private engine is not required."""
    live = {}
    for position, (item, row) in enumerate(zip(changes, sorted(packet), strict=True), 1):
        if "replace" in item:
            del live[item["replace"]]
        live[position] = row
    return sorted(live.values())


def run(root, export=None):
    receipts, result, by_id = [], {}, {}
    for model in FILES:
        report = {k: Counter() for k in ["clean", "conflict", "structure"]}
        for index, clean, conflict in load_pairs(root, model):
            for name, row in (("clean", clean), ("conflict", conflict)):
                scores = score(row["model_answer"], row["gold_answers"], row["stale_values"])
                if scores["hit"] != row["substring_exact_match"]:
                    raise ValueError(f"Scoring mismatch at {model} {index}")
                report[name].update(scores)
            a, b = evidence(clean), evidence(conflict)
            pooled = sorted(set(a + b))
            if len(pooled) != 5 or len({n for n, _ in pooled}) != 5:
                raise ValueError("Expected five distinct numbered statements")
            if by_id.setdefault(index, (a, b)) != (a, b):
                raise ValueError("Different inputs across models")
            stat = report["structure"]
            stat["pairs"] += 1
            for label, packet in (("clean", a), ("conflict", b), ("pooled", pooled)):
                changes = events(packet)
                kept = reference(packet, changes)
                stat[label + "_dictionary_equal"] += int(control(packet) == kept)
                target = a if label != "conflict" else sorted(set(a) & set(b))
                stat[label + "_exact"] += int(kept == target)
                stat[label + "_oldest_drop_exact"] += int(packet[1:] == target)
                if model == next(iter(FILES)):
                    receipts.append({"id": index, "arm": label, "events": changes,
                                     "input": [n for n, _ in packet],
                                     "output": [n for n, _ in kept]})
        result[model] = report
    if export:
        with export.open("x", encoding="utf-8") as f:
            for r in receipts:
                print(json.dumps(r, separators=(",", ":")), file=f)
    return result


def templates(root, model):
    """Read the pinned prompt literals as data without importing upstream code."""
    _, _, name, digest = FILES[model]
    module = ast.parse(checked(root, name, digest))
    fn = next(x for x in module.body if isinstance(x, ast.FunctionDef) and x.name == "ask_model")
    values = {}
    for stmt in fn.body:
        if not isinstance(stmt, ast.Assign):
            continue
        key = stmt.targets[0].id
        if key == "system_prompt":
            values[key] = ast.literal_eval(stmt.value)
        if key == "user_prompt":
            fields = []
            for node in stmt.value.values:
                if isinstance(node, ast.Constant):
                    fields.append(node.value)
                elif isinstance(node, ast.FormattedValue) and node.value.id in ("question", "evidence"):
                    fields.append("{" + node.value.id + "}")
                else:
                    raise ValueError("Unexpected format")
            values[key] = "".join(fields)
    return values["system_prompt"], values["user_prompt"]


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("upstream", type=Path)
    p.add_argument("--export", type=Path, help="Create a new event receipt file")
    args = p.parse_args()
    print(json.dumps(run(args.upstream, args.export), indent=2))
