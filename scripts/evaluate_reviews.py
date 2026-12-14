"""Measure saved conference reviews against independent human annotations. No API calls."""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
from itertools import combinations


def ratio(count, total):
    return count / total if total else None


def evaluate(manifest: Path):
    totals = Counter()
    decisions = defaultdict(list)
    seen = set()
    for line in manifest.read_text(encoding="utf-8-sig").splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        root = (manifest.parent / row["directory"]).resolve()
        if root in seen:
            raise ValueError(f"Repeated review: {root}")
        seen.add(root)

        def read(name):
            return json.loads((root / f"{name}.json").read_text(encoding="utf-8"))

        meta = read("review_metadata")
        analysis = read("review_result")["analysis"]
        scores = read("review_scores")
        decision = scores["overall_recommendation"]
        group = (meta["document_hash"], meta["rubric_sha256"], meta["strictness"], meta["model"],
                 meta["pipeline_version"], json.dumps(meta["constraints"], sort_keys=True))
        decisions[group].append(decision)
        issues = {item["issue_id"] for item in analysis["issues"] if item["classification"] != "Reviewer suggestion"}
        matched = row["matches"]
        gold = set(row["expected_issues"])
        supported = set(row["supported_findings"])
        if not (set(matched) <= supported <= issues and set(matched.values()) <= gold):
            raise ValueError(f"Unrecognized annotation IDs: {root}")
        if len(matched.values()) != len(set(matched.values())):
            raise ValueError(f"Each gold issue can be matched only once: {root}")
        if type(row["bilingual_equivalent"]) is not bool:
            raise ValueError("bilingual_equivalent must be boolean")
        covered = {item["topic"] for item in analysis["coverage"] if item["status"] in {"assessed", "not_reported"}}
        applicable = set(row["applicable_topics"])
        totals.update(runs=1, predicted=len(issues), expected=len(gold), correct=len(matched),
                      supported=len(supported), bilingual=int(row["bilingual_equivalent"]),
                      covered=len(covered & applicable), applicable=len(applicable))
    if not seen:
        raise ValueError("Empty benchmark")
    for values in decisions.values():
        for a, b in combinations(values, 2):
            totals.update(pairs=1, changed=int(a != b))
    return dict(
        counts=dict(totals),
        precision=ratio(totals["correct"], totals["predicted"]),
        recall=ratio(totals["correct"], totals["expected"]),
        supported_rate=ratio(totals["supported"], totals["predicted"]),
        unsupported_rate=ratio(totals["predicted"] - totals["supported"], totals["predicted"]),
        coverage=ratio(totals["covered"], totals["applicable"]),
        bilingual_equivalence=ratio(totals["bilingual"], totals["runs"]),
        decision_change_rate=ratio(totals["changed"], totals["pairs"]),
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    print(json.dumps(evaluate(parser.parse_args().manifest), indent=2))
