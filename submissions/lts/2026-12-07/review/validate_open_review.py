#!/usr/bin/env python3
"""Insert local review entries into a copy of content/open_review.json and check the shape lib/outcome.ts reads.

LTS does not ship a JSON Schema for this file. outcome.ts requires flagged and known entries to carry a reason string.
review_vote.py writes date, evidence, reason. This script checks those fields and that each id is new.

Usage:
    python3 validate_open_review.py /path/to/content/open_review.json
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SENT = re.compile(r"(?<=[.!?])\s+")

def sentences(s):
    return len([p for p in SENT.split(s.strip()) if p.strip()])

def main():
    if len(sys.argv) != 2:
        sys.exit("usage: validate_open_review.py content/open_review.json")
    data = json.loads(Path(sys.argv[1]).read_text())
    for bucket in ("confirmed", "flagged", "known"):
        if not isinstance(data.get(bucket), dict):
            sys.exit(f"missing object {bucket}")
    errors = []
    entries = sorted(ROOT.glob("*/entry.json"))
    if not entries:
        sys.exit("no entry.json files")
    for path in entries:
        obj = json.loads(path.read_text())
        if len(obj) != 1:
            errors.append(f"{path}: expected one id")
            continue
        pid, body = next(iter(obj.items()))
        for bucket in ("confirmed", "flagged", "known"):
            if pid in data[bucket]:
                errors.append(f"{pid} already in {bucket}")
        if set(body) - {"date", "pr", "evidence", "reason", "note"}:
            errors.append(f"{pid}: unexpected keys {sorted(body)}")
        if not isinstance(body.get("evidence"), list) or not body["evidence"]:
            errors.append(f"{pid}: evidence must be a non-empty list")
        reason = body.get("reason") or ""
        n = sentences(reason)
        if not 2 <= n <= 4:
            errors.append(f"{pid}: reason has {n} sentences")
        # place under flagged unless the folder's PR body says known; the sibling PR_BODY is the record
        pr = path.parent / "PR_BODY.md"
        bucket = "known" if "known" in pr.read_text().split("entry for")[0] else "flagged"
        # PR body says `known` or `flagged` in the first sentence
        text = pr.read_text()
        if "`known`" in text:
            bucket = "known"
        elif "`flagged`" in text:
            bucket = "flagged"
        else:
            errors.append(f"{pid}: PR body does not name a bucket")
            continue
        data[bucket][pid] = body
    try:
        json.dumps(data)
    except Exception as e:
        errors.append(f"json: {e}")
    if errors:
        print("\n".join(errors))
        sys.exit(1)
    print(f"ok {len(entries)} entries")

if __name__ == "__main__":
    main()
