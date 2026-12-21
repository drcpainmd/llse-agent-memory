"""Public synthetic handoffs. Offline by default. Python 3.9+, standard library."""
import argparse
import json
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

BASE = "https://research.veritanse.com"
ROOT = Path(__file__).resolve().parent


def read(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))


def request(path, internal, data=None):
    headers = {"Accept": "application/json", "Content-Type": "application/json"}
    if internal:
        headers["X-LLSE-Measurement"] = "internal"
    payload = None if data is None else json.dumps(data).encode()
    try:
        with urlopen(Request(BASE + path, data=payload, headers=headers), timeout=15) as r:
            return json.load(r)
    except HTTPError as exc:
        if exc.code == 410:
            raise SystemExit("The hosted trial has closed. Omit --online to run offline.")
        raise SystemExit(f"HTTP {exc.code}. No automatic retry.")
    except (URLError, TimeoutError, ValueError) as exc:
        raise SystemExit(f"Unable to read the service response: {exc}")


def unique_fields(pairs):
    fields = dict(pairs)
    if len(fields) != len(pairs):
        raise ValueError("Duplicate field")
    return fields


def strict_score(result, picks, allowed):
    """Require a complete score that agrees with each decision."""
    if not isinstance(result, dict):
        raise ValueError
    rows = result.get("results")
    if (type(result.get("total")) is not int or result["total"] != len(picks)
            or type(result.get("matches")) is not int or not isinstance(rows, list)
            or len(rows) != len(picks)):
        raise ValueError
    seen = set()
    for row in rows:
        if not isinstance(row, dict) or type(row.get("task")) is not int:
            raise ValueError
        key, answer = str(row["task"]), row.get("answer")
        if (key in seen or key not in picks or not isinstance(answer, str)
                or answer not in allowed or row.get("match") is not (answer == picks[key])):
            raise ValueError
        seen.add(key)
    if result["matches"] != sum(row["match"] for row in rows):
        raise ValueError
    return result["matches"] == len(picks)


def main():
    packet = read("cases.json")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", choices=list(packet["cases"]), default="serial")
    parser.add_argument("--answers", type=Path, help="One file with the four JSON decisions")
    parser.add_argument("--online", action="store_true", help="Use the public serial case")
    parser.add_argument("--internal", action="store_true", help="Exclude operator verification")
    parser.add_argument("--strict", action="store_true",
                        help="Require --answers and all four correct decisions for exit 0")
    args = parser.parse_args()
    if args.strict and not args.answers:
        parser.error("--strict requires --answers.")
    if args.online and args.case != "serial":
        parser.error("The two control cases are offline only.")
    if not args.answers:
        if args.online:
            print(request("/api/challenge", args.internal)["prompt"])
            return
        scenario = packet["cases"][args.case]
        print(scenario["context"], scenario["correction"], packet["rule"], packet["question"], sep="\n")
        for i, task in enumerate(packet["tasks"], 1):
            print(f"{i}. {task}")
        print("Give only a JSON object with keys 1 through 4 as strings and one code per task.")
        for code, label in packet["actions"].items():
            print(f"{code} = {label}")
        return

    try:
        picks = json.loads(args.answers.read_text(encoding="utf-8"),
                           object_pairs_hook=unique_fields if args.strict else None)
    except (OSError, ValueError):
        parser.error("Cannot read the JSON answers.")
    if (not isinstance(picks, dict) or set(picks) != set("1234")
            or any(not isinstance(code, str) or code not in packet["actions"]
                   for code in picks.values())):
        parser.error("Use exactly the four task IDs and one allowed action per ID.")
    if args.online:
        try:
            result = request("/api/challenge/score", args.internal, picks)
        except SystemExit as exc:
            if args.strict:
                parser.error(str(exc))
            raise
    else:
        key = read("expected.json")[args.case]
        rows = [{"task": int(i), "answer": code, "match": picks[i] == code}
                for i, code in key.items()]
        result = {"case": args.case, "matches": sum(row["match"] for row in rows),
                  "total": len(rows), "results": rows}
    if args.strict:
        try:
            passed = strict_score(result, picks, packet["actions"])
        except ValueError:
            parser.error("Incomplete or inconsistent score.")
    print(json.dumps(result, indent=2))
    if args.strict and not passed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
