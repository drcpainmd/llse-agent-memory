"""Explicit opt-in local Ollama rerun. No model pull, remote endpoint or retry."""
import argparse
import json
import random
import time
from collections import Counter, defaultdict
from http.client import HTTPConnection
from pathlib import Path

from replay import FILES, control, events, evidence, load_pairs, reference, score, templates


def local(path, payload=None):
    conn = HTTPConnection("127.0.0.1", 11434, timeout=180)
    try:
        body = None if payload is None else json.dumps(payload).encode()
        conn.request("GET" if body is None else "POST", "/api/" + path, body,
                     {"Content-Type": "application/json"})
        res = conn.getresponse()
        if res.status != 200:
            raise RuntimeError(f"Ollama returned HTTP {res.status} on {path}")
        result = json.load(res)
        if result.get("error"):
            raise RuntimeError(result["error"])
        return result
    finally:
        conn.close()


def prepare(root, model):
    system, form = templates(root, model)
    jobs = []
    for index, a, b in load_pairs(root, model):
        packet = evidence(b)
        kept = reference(packet, events(packet))
        if kept != control(packet):
            raise ValueError("Recheck the dictionary comparator before running.")
        for arm, facts in (("clean", evidence(a)), ("conflict", packet), ("filtered", kept)):
            block = "\n".join(f"{num}. {text}" for num, text in facts)
            content = form.format(evidence=block, question=b["question"])
            payload = {
                "model": model, "stream": False,
                "options": {"num_ctx": 2048, "temperature": 0, "seed": 42, "num_predict": 64},
                "messages": [{"role": "system", "content": system},
                             {"role": "user", "content": content}],
            }
            if model == "qwen3:14b":
                payload["think"] = False
            jobs.append((index, arm, payload, b["gold_answers"], b["stale_values"]))
    random.Random(42).shuffle(jobs)
    return jobs


def run(root, models, output):
    installed = {x["name"]: x["digest"] for x in local("tags")["models"]}
    if set(models) - installed.keys():
        raise ValueError("Load the two requested model tags locally before starting.")
    version = local("version")["version"]
    plans = {m: prepare(root, m) for m in models}
    with output.open("x", encoding="utf-8") as f:
        for model, jobs in plans.items():
            totals = defaultdict(Counter)
            for seq, (index, arm, payload, gold, old) in enumerate(jobs, 1):
                start = time.monotonic()
                r = local("chat", payload)
                if not r.get("done") or r["message"].get("thinking", "").strip():
                    raise ValueError("Incomplete response or unexpected thinking")
                answer = r["message"]["content"]
                metrics = score(answer, gold, old)
                row = dict(model=model, digest=installed[model], ollama=version, case=index,
                           arm=arm, answer=answer, scores=metrics, done_reason=r.get("done_reason"),
                           prompt_tokens=r.get("prompt_eval_count"), output_tokens=r.get("eval_count"),
                           elapsed_seconds=round(time.monotonic() - start, 6))
                print(json.dumps(row, ensure_ascii=False), file=f, flush=True)
                totals[arm].update(metrics)
                totals[arm]["n"] += 1
                if seq % 37 == 0:
                    print(model, seq, "of", len(jobs), flush=True)
            print(json.dumps({"model": model, "digest": installed[model], "ollama": version,
                              "results": totals}), flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("upstream", type=Path)
    p.add_argument("--model", choices=list(FILES), help="Default is both models.")
    p.add_argument("--run-local", type=Path, metavar="NEW_FILE",
                   help="Call loopback Ollama and create a new JSONL log.")
    args = p.parse_args()
    wanted = [args.model] if args.model else list(FILES)
    if args.run_local:
        run(args.upstream, wanted, args.run_local)
    else:
        for name in wanted:
            print(name, len(prepare(args.upstream, name)), "requests prepared. No inference.")
