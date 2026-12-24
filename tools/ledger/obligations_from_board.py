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


# 2026-12-13 (edition 152): patch[]'s `due` is NOT reliably a date.
# Measured on the edition-151 board: 250 of 331 patch rows carry PROSE in `due`
# ("CISA KEV due 2026-11-12 (<b>29d PAST</b>) ...", "fixed 18.7 / 17.12 ..."),
# so the strict `_d()` above returned None for 76% of the list and the roster
# silently omitted them.  That falsifies this module's own docstring claim that
# "a row whose date the board carries can never be silently absent from the
# block again" -- it held for events[], never for patch[] as the field is
# actually used.  44 of those prose rows carry an in-window date and 43 are
# PAST-DUE KEV/triage obligations, which the 2026-11-05 rule says still count.
# So: fall back to the FIRST ISO date appearing anywhere in the prose, and mark
# it so a reader knows the date was recovered rather than asserted.
_ISO_IN_PROSE = re.compile(r"\b(20\d\d-\d\d-\d\d)\b")


def _d_loose(s):
    """A date for `s`: the field itself, else the first ISO date inside its prose.

    Returns (date, exact) where exact is False when the date was recovered from
    prose.  Never guesses: a field with no ISO-shaped substring returns None.
    """
    d = _d(s)
    if d:
        return d, True
    for ds in _ISO_IN_PROSE.findall(str(s or "")):
        d = _d(ds)
        if d:
            return d, False
    return None, True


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
            d, exact = _d_loose(r.get(field))
            if d and lo <= d <= hi:
                out.append((d, src, r.get("k", ""), (r.get("t") or "").strip(), exact))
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
    n_loose = 0
    for d, src, k, txt, exact in rows:
        n = (d - t).days
        tag = "[%s] " % src if src != "events" else ""
        if not exact:
            n_loose += 1
            tag += "(date recovered from prose) "
        line = "%s%s — %s" % (tag, k, txt or "(no title on the row)")
        seen.setdefault(d.isoformat(), []).append(line)
    for iso, lines in sorted(seen.items()):
        obl.append([iso, " || ".join(lines)])
    json.dump(obl, sys.stdout, indent=1)
    sys.stderr.write("\n%d dated board rows in [%s-%dd, %s+%dd] across %d distinct dates"
                     " (%d of them with the date recovered from prose)\n"
                     % (len(rows), today, back, today, days, len(obl), n_loose))


def _selftest():
    """The 2026-12-13 defect and its fix, pinned.

    The bug was not a threshold and not a parser crash: `due` stopped being a
    date for most rows and the strict parser returned None, so the roster was
    silently short.  These cases are exactly the field shapes measured on the
    edition-151 board.
    """
    ok = 0

    def chk(got, want, label):
        nonlocal ok
        assert got == want, "%s: %r != %r" % (label, got, want)
        ok += 1

    D = datetime.date
    # an ISO field is still exact
    chk(_d_loose("2026-12-15"), (D(2026, 12, 15), True), "plain iso")
    chk(_d_loose("2026-12-15T00:00:00Z"), (D(2026, 12, 15), True), "iso with time")
    # the real prose shapes, recovered and marked inexact
    chk(_d_loose("CISA KEV due 2026-11-12 (<b>29d PAST</b>) &middot; forensicTriage: Yes"),
        (D(2026, 11, 12), False), "kev prose")
    chk(_d_loose("KEV date PASSED 2026-11-10 (<b>31d</b>)"), (D(2026, 11, 10), False), "passed prose")
    chk(_d_loose("fixed <b>3.1.1</b> (2026-10-29) &middot; upgrading does not un-publish"),
        (D(2026, 10, 29), False), "fixed-in prose")
    # first date wins, so a row naming two dates counts down from the earlier mention
    chk(_d_loose("shipped 2026-11-17 &middot; superseded 2026-12-15")[0], D(2026, 11, 17), "first date wins")
    # never guess: no ISO substring, and version-shaped digits, yield nothing
    chk(_d_loose("fixed 18.7 / 17.12 / 16.16 / 15.20"), (None, True), "versions are not dates")
    chk(_d_loose("shipped <b>2026-11</b> &middot; no day published"), (None, True), "month precision")
    chk(_d_loose(""), (None, True), "empty")
    chk(_d_loose(None), (None, True), "none")
    # an impossible date is rejected rather than raising
    chk(_d_loose("due 2026-13-45 maybe"), (None, True), "impossible date")
    print("obligations_from_board selftest: %d/%d PASS" % (ok, ok))


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        _selftest()
        sys.exit(0)
    main()
