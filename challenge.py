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


def main():
    packet = read("cases.json")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", choices=list(packet["cases"]), default="serial")
    parser.add_argument("--answers", type=Path, help="One file with the four JSON decisions")
    parser.add_argument("--online", action="store_true", help="Use the public serial case")
    parser.add_argument("--internal", action="store_true", help="Exclude operator verification")
    args = parser.parse_args()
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
        picks = json.loads(args.answers.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        parser.error("Cannot read the JSON answers.")
    if (not isinstance(picks, dict) or set(picks) != set("1234")
            or any(not isinstance(code, str) or code not in packet["actions"]
                   for code in picks.values())):
        parser.error("Use exactly the four task IDs and one allowed action per ID.")
    if args.online:
        result = request("/api/challenge/score", args.internal, picks)
    else:
        key = read("expected.json")[args.case]
        rows = [{"task": int(i), "answer": code, "match": picks[i] == code}
                for i, code in key.items()]
        result = {"case": args.case, "matches": sum(row["match"] for row in rows),
                  "total": len(rows), "results": rows}
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
