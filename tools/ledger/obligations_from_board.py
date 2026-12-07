#!/usr/bin/env python3
"""Emit candidate dated obligations FROM THE LENS BOARD, not from yesterday's prose.

WHY THIS EXISTS (2026-12-07, edition 146)
-----------------------------------------
`obligations-<date>.json` is the input to `shared_rules.py`, and it is the one
block in SHARED_RULES.md whose numbers are generated rather than typed. But the
LIST ITSELF was still being retyped each morning from the previous run's
CLAUDE.md prose -- so the countdowns were right and the roster was incomplete.

Measured this morning against the edition-145 board: the hand-written block
carried 15 rows, while `events[]` held 22 rows dated inside today+14. Five
dated obligations inside the flag bar were missing from the block entirely:

    2026-12-09  node-security-releases-dec9
    2026-12-15  nextjs-security-release-eight-highs-dec15
    2026-12-15  openai-selfserve-finetune-creation-ends-dec15
    2026-12-15  gemini-argon-autoroute-carbon-dec15
    2026-12-17  cockroachdb-252-lts-eom-dec17

and three more were described in the surrounding prose but never dated, so the
generator could not count them down. None of this is a threshold problem: it is
the same class as handoff rules 1-3 (do not trust our prose about the field) and
of the 11-08 hand-typed-countdown defect -- the authority is the board, and the
board was never read.

So: generate the ROSTER from `events[]` and `patch[]`, then hand-annotate. A row
whose date the board carries can never be silently absent from the block again.
Hand annotation is still required and still valuable -- the mechanism, the
precondition, the trap -- but it edits a complete list instead of writing one.

Usage:
    python3 obligations_from_board.py <lens-index.html> <today> [--days 14] [--back 45]
        -> prints a JSON array [[iso_date, text], ...] on stdout, soonest first

A PASSED row is kept (back to --back days) because a passed KEV date converts
into a TRIAGE obligation rather than a discharged one (2026-11-05 finding).
"""
import datetime
import json
import re
import sys


def _d(s):
    try:
        return datetime.date.fromisoformat(str(s)[:10])
    except Exception:
        return None


def load_board(path):
    h = open(path, encoding="utf-8").read()
    m = re.search(r'id="lensLedger">(.*?)</script>', h, re.S)
    if not m:
        raise SystemExit("no #lensLedger in %s" % path)
    return json.loads(m.group(1))


def collect(board, today, days=14, back=45):
    """Rows the block MUST account for: dated, and inside [today-back, today+days]."""
    t = _d(today)
    lo, hi = t - datetime.timedelta(days=back), t + datetime.timedelta(days=days)
    out = []
    for src, field in (("events", "date"), ("patch", "due")):
        for r in board.get(src, []):
            d = _d(r.get(field))
            if d and lo <= d <= hi:
                out.append((d, src, r.get("k", ""), (r.get("t") or "").strip()))
    out.sort(key=lambda x: (x[0], x[1], x[2]))
    return out


def main():
    if len(sys.argv) < 3:
        raise SystemExit(__doc__.strip().splitlines()[-4].strip())
    path, today = sys.argv[1], sys.argv[2]
    days = int(sys.argv[sys.argv.index("--days") + 1]) if "--days" in sys.argv else 14
    back = int(sys.argv[sys.argv.index("--back") + 1]) if "--back" in sys.argv else 45
    rows = collect(load_board(path), today, days, back)
    t = _d(today)
    obl, seen = [], {}
    for d, src, k, txt in rows:
        n = (d - t).days
        tag = "[%s] " % src if src != "events" else ""
        line = "%s%s — %s" % (tag, k, txt or "(no title on the row)")
        seen.setdefault(d.isoformat(), []).append(line)
    for iso, lines in sorted(seen.items()):
        obl.append([iso, " || ".join(lines)])
    json.dump(obl, sys.stdout, indent=1)
    sys.stderr.write("\n%d dated board rows in [%s-%dd, %s+%dd] across %d distinct dates\n"
                     % (len(rows), today, back, today, days, len(obl)))


if __name__ == "__main__":
    main()
