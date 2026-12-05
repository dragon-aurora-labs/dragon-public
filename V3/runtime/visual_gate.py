"""DRAGON visual candidate gate.

Ranks local visual-critic reports, rejects score regressions, and never treats a
numeric score as commercial approval. The winner is the highest score, then the
fewest issues; a newer candidate never displaces a stronger baseline unless it
meets the threshold and is not a regression.

Usage:
  python visual_gate.py --baseline old.json --candidate new.json [--min-score 7]
  python visual_gate.py --files a.json b.json c.json [--min-score 7]
"""
import argparse
import json
import pathlib
import sys

ADVISORY = "ADVISORY_ONLY"


def load(path):
    data = json.loads(pathlib.Path(path).read_text(encoding="utf-8-sig"))
    critique = data.get("critique", data)
    score = critique.get("score")
    verdict = critique.get("verdict")
    issues = critique.get("issues", [])
    if data.get("status") not in (None, "COMPLETE"):
        raise ValueError(f"{path}: report status is {data.get('status')}")
    if type(score) is not int or not 0 <= score <= 10:
        raise ValueError(f"{path}: invalid score")
    if verdict not in ("CANDIDATE", "NEEDS_REVISION"):
        raise ValueError(f"{path}: invalid verdict")
    if not isinstance(issues, list) or len(issues) > 5:
        raise ValueError(f"{path}: invalid issues")
    for item in issues:
        if not isinstance(item, dict) or set(item) != {"observation", "action"}:
            raise ValueError(f"{path}: invalid issue shape")
    return {"path": str(path), "score": score, "verdict": verdict,
            "issues": len(issues), "image": data.get("image"),
            "sha256": data.get("sha256"), "model": (data.get("metrics") or {}).get("model")}


def rank(candidates, min_score):
    ordered = sorted(candidates, key=lambda c: (-c["score"], c["issues"], c["path"]))
    for c in ordered:
        c["advisory"] = ADVISORY
        c["meets_threshold"] = c["score"] >= min_score and c["verdict"] == "CANDIDATE"
    return ordered


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--baseline")
    ap.add_argument("--candidate")
    ap.add_argument("--files", nargs="+")
    ap.add_argument("--min-score", type=int, default=7)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--fail-on-reject", action="store_true")
    args = ap.parse_args()
    try:
        if not args.files and not (args.baseline and args.candidate):
            raise ValueError("provide --files or --baseline with --candidate")
        paths = args.files or [args.baseline, args.candidate]
        candidates = [load(p) for p in paths]
        ordered = rank(candidates, args.min_score)
        winner = ordered[0]
        baseline = load(args.baseline) if args.baseline else None
        decision = "NEEDS_REVISION"
        candidate = load(args.candidate) if args.candidate else None
        if baseline:
            same = baseline["sha256"] and baseline["sha256"] == winner["sha256"]
            if candidate and candidate["path"] != baseline["path"] and candidate["score"] < baseline["score"]:
                decision = "REJECT_REGRESSION"
                winner = baseline
            elif same or winner["path"] == baseline["path"]:
                decision = "KEEP_BASELINE"
            elif winner["meets_threshold"]:
                decision = "ACCEPT_CANDIDATE"
            else:
                decision = "NEEDS_REVISION"
        else:
            decision = "ACCEPT_CANDIDATE" if winner["meets_threshold"] else "NEEDS_REVISION"
        result = {
            "status": "OK",
            "decision": decision,
            "winner": winner,
            "ranking": ordered,
            "min_score": args.min_score,
            "approval": ADVISORY,
            "reasons": [],
        }
        if decision == "REJECT_REGRESSION":
            result["reasons"].append(
                f"candidate scored {candidate['score']} below baseline {baseline['score']}; newer is not better")
        if decision == "NEEDS_REVISION":
            result["reasons"].append("no candidate reached the threshold with verdict CANDIDATE")
        if decision == "ACCEPT_CANDIDATE":
            result["reasons"].append("highest score, threshold met; still advisory, not commercial approval")
        if args.json:
            print(json.dumps(result, indent=2))
        else:
            print(f"DECISION {decision} winner={winner['path']} score={winner['score']} "
                  f"issues={winner['issues']} verdict={winner['verdict']} (advisory only)")
            for c in ordered:
                print(f"  {c['score']:>2} {c['issues']} issues {c['path']}")
        if args.fail_on_reject and decision in ("REJECT_REGRESSION", "NEEDS_REVISION"):
            return 1
        return 0
    except (OSError, ValueError, KeyError) as exc:
        print(json.dumps({"status": "BLOCKED", "reason": str(exc)}))
        return 2


if __name__ == "__main__":
    sys.exit(main())
