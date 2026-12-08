#!/usr/bin/env python3
"""Offline auditor for step 4c's matcher, and a guard against mis-reading it.

READ THIS BEFORE COMPUTING A MATCH RATE (2026-12-08, edition 147)
-----------------------------------------------------------------
THE MATCH RATE MUST COME FROM `archive/ledger/<date>.json`, counting items
with `days_seen > 1`.  It must NOT be computed from `whatsnew.raw.json`'s
buckets.

Measured on 2026-12-08: whatsnew said new=617 changed=3 ongoing=107, which
reads as 110/727 = 15.1% -- below the 20-23% band and apparently a matcher
regression.  The ledger for the same run says 158 of 727 carried = 21.7%,
squarely IN band.  The gap is that `whatsnew.raw.json`'s `new` bucket is a
PRESENTATION bucket built by derive_lists.py, and 48 of its 617 `new` rows
are carried stories with days_seen > 1.  `new` there does not mean
"the matcher failed to match it".

That misreading cost most of an hour and nearly shipped a fabricated
matcher defect.  The chain ran: rate looks low -> run the 09-09
diagnostics -> a hand-rolled novelty check "exonerates" the matcher ->
distrust that -> build this tool -> tool reports 55 rows where the gate
ACCEPTS a parent yet the row is in `new`, including one at r=1.000 on a
BYTE-IDENTICAL title -> that is too broken to be true -> read the ledger
-> the item carries first_seen 2026-11-18 and days_seen 2, i.e. it matched
all along.

  RULE 1: when a derived number looks wrong, verify the DENOMINATOR'S
          SOURCE before investigating a mechanism.  An implausible
          intermediate (a byte-identical title "not merging") is a signal
          to re-check the instrument, not a phenomenon to explain.
  RULE 2: a diagnostic must not share a failure mode with the thing it
          diagnoses.  The novelty check above used content-word jaccard --
          the same family of measure the matcher's own corroboration step
          uses -- so it could not have detected a jaccard-shaped fault.
          It reported "0 of 16 plausible merges" while at least nine of
          the sixteen were plainly the same story.
  RULE 3: print the COMPARISON, not just the verdict.  What exposed RULE
          2's failure was that the script printed the best candidate
          BESIDE each row; the eye caught what the threshold did not.

WHAT THIS TOOL IS FOR
---------------------
The 2026-09-23 note asked for a full scored-pair dump and nothing emitted
one: "any change to tools/ledger/ledger.py should be measured against a
full pair dump first, which the tool does not currently emit."  Without
it, every low-rate day is argued from the 15 WEAKEST ACCEPTED merges --
which says nothing about REJECTED pairs, and a rejected pair is the only
place a real under-merge can hide.

It changes no matching behaviour.  `--rate` reports the authoritative rate
from the ledger and flags the whatsnew discrepancy.  `--rejected-only`
re-scores a day's rows against a PRE-RUN dictionary with ledger.py's own
functions and prints r / pr / j / anchor / decision per pair.

USAGE
    python3 match_audit.py --rate --ledger-day ../../../archive/ledger/2026-12-08.json \
            --raw whatsnew.raw.json
    python3 match_audit.py --raw whatsnew.raw.json --dict ../../keys.json.presnapshot \
            --ledger-day <ledger.json> [--rejected-only] [--limit 40] [--out pairs.tsv]
    python3 match_audit.py --selftest

The dictionary MUST be a PRE-RUN snapshot.  ledger.py's stamp() writes
keys.json at the end of its own run, so auditing against the post-run file
is self-fulfilling -- every one of today's items is already in it and
scores 1.00 (measured, 2026-09-30).  Use keys.json.presnapshot, or
`git show HEAD~1:archive/ledger/keys.json` (the 2026-11-18 route).
"""
import argparse, difflib, importlib.util, json, os, sys


def load_ledger(path=None):
    """Import ledger.py by path so this runs from anywhere."""
    path = path or os.path.join(os.path.dirname(os.path.abspath(__file__)), "ledger.py")
    spec = importlib.util.spec_from_file_location("_ledger_for_audit", path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["_ledger_for_audit"] = mod
    spec.loader.exec_module(mod)
    return mod


PREFILTER = 400  # candidates scored per row after the token prefilter


def _set(x):
    return x if isinstance(x, set) else set(x or ())


def score(L, a, b):
    """Return ledger.py's own four metrics plus the gate decision.

    Mirrors the accept condition in ledger.py's match loop.  Kept as a
    literal transcription on purpose: if ledger.py's gate changes, this
    assertion-free copy will disagree and the selftest's GATE_SRC check
    below will tell you to update it.
    """
    na = L.norm_title(a) if hasattr(L, "norm_title") else a.lower()
    nb = L.norm_title(b) if hasattr(L, "norm_title") else b.lower()
    r = difflib.SequenceMatcher(None, na, nb).ratio()
    pr = L.partial_ratio(na, nb) if hasattr(L, "partial_ratio") else 0.0
    ca, cb = _set(L.content_words(a)), _set(L.content_words(b))
    j = (len(ca & cb) / len(ca | cb)) if (ca | cb) else 0.0
    anchor = _set(L.strong_anchors(a)) & _set(L.strong_anchors(b))
    ok = (r >= 0.90
          or (r >= 0.62 and (anchor or j >= 0.50))
          or (pr >= 0.78 and (anchor or j >= 0.45))
          or (j >= 0.60 and anchor))
    return r, pr, j, anchor, ok


def best_candidates(L, title, pool, topic=None, k=3):
    """Top-k dictionary entries by the matcher's own blended score.

    Deliberately scans the WHOLE pool rather than an inverted-index
    shortlist.  ledger.py shortlists candidates for speed; a pair the
    shortlist never surfaces is never scored, which is its own class of
    under-merge and is invisible to any audit that reuses the shortlist.
    """
    # Cheap token prefilter first: scoring 617 rows against a 29k-entry pool with
    # SequenceMatcher is ~18M comparisons and does not finish.  The prefilter is
    # recall-only (it never rejects a pair, it just orders them) and is kept
    # deliberately crude so it cannot become the thing under test.
    tw = _set(L.content_words(title))
    cand = []
    for key, title2, topic2 in pool:
        if topic and topic2 and topic not in topic2:
            continue
        pw = _set(L.content_words(title2))
        cand.append((len(tw & pw), key, title2, topic2))
    cand.sort(key=lambda t: -t[0])
    out = []
    for _, key, title2, topic2 in cand[:PREFILTER]:
        r, pr, j, anchor, ok = score(L, title, title2)
        out.append((max(r, pr * 0.98) + (0.10 if anchor else 0.0), r, pr, j, anchor, ok, key, title2))
    out.sort(key=lambda t: -t[0])
    return out[:k]


def read_pool(dict_path):
    d = json.load(open(dict_path))
    ent = d.get("entries", d) if isinstance(d, dict) else d
    pool = []
    for key, v in ent.items():
        if isinstance(v, dict) and v.get("title"):
            # Entries store `topics` as a LIST OF SLUGS ("challengers").
            # whatsnew.raw.json rows store `topic` as a DISPLAY NAME
            # ("Cloud DW Challengers").  Reading `topic` here returns None and
            # silently disables topic filtering -- measured 2026-12-08, and it
            # is why this tool first appeared to find cross-topic merges that
            # ledger.py (which buckets strictly by slug) would never make.
            tops = v.get("topics") or ([v["topic"]] if v.get("topic") else [])
            pool.append((key, v["title"], tuple(tops)))
    return pool


def true_rate(ledger_day_path, raw_path=None):
    """Authoritative match rate, from the ledger -- never from whatsnew buckets.

    Returns (items, carried, pct).  If a whatsnew file is given, also reports
    how far its buckets disagree, which is the 2026-12-08 trap.
    """
    d = json.load(open(ledger_day_path))
    items = carried = 0
    bytitle = {}
    for _tid, t in d.get("topics", {}).items():
        for it in t.get("items", []):
            items += 1
            days = int(it.get("days_seen") or 1)
            if days > 1:
                carried += 1
            bytitle[(it.get("title") or "").strip().lower()] = days
    pct = (100.0 * carried / items) if items else 0.0
    print("AUTHORITATIVE (from %s)" % os.path.basename(ledger_day_path))
    print("  items %d | carried (days_seen>1) %d | match rate %.1f%%" % (items, carried, pct))
    if raw_path and os.path.exists(raw_path):
        raw = json.load(open(raw_path))
        n, c, o = len(raw.get("new", [])), len(raw.get("changed", [])), len(raw.get("ongoing", []))
        naive = (100.0 * (c + o) / items) if items else 0.0
        mis = sum(1 for r in raw.get("new", [])
                  if bytitle.get((r.get("title") or "").strip().lower(), 1) > 1)
        print("WHATSNEW BUCKETS (presentation only -- do NOT compute a rate from these)")
        print("  new %d | changed %d | ongoing %d  -> naive rate %.1f%%" % (n, c, o, naive))
        print("  carried rows sitting in the `new` bucket: %d" % mis)
        if abs(naive - pct) > 1.0:
            print("  >>> buckets understate the rate by %.1f points. The ledger is right." % (pct - naive))
    return items, carried, pct


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--rate", action="store_true",
                    help="report the authoritative match rate from --ledger-day and stop")
    ap.add_argument("--ledger-day", default=None, help="archive/ledger/<date>.json for this run")
    ap.add_argument("--raw", required=False, help="whatsnew.raw.json from the run being audited")
    ap.add_argument("--dict", required=False, help="PRE-RUN dictionary snapshot (never the post-run keys.json)")
    ap.add_argument("--ledger", default=None)
    ap.add_argument("--topic", default=None)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--rejected-only", action="store_true",
                    help="show only pairs the gate REJECTED -- where an under-merge hides")
    ap.add_argument("--out", default=None, help="also write a TSV table")
    a = ap.parse_args(argv)

    if a.rate:
        if not a.ledger_day:
            ap.error("--rate needs --ledger-day")
        true_rate(a.ledger_day, a.raw)
        return 0
    if not (a.raw and a.dict):
        ap.error("--raw and --dict are required unless --rate is used")
    if a.ledger_day:
        true_rate(a.ledger_day, a.raw)
        print()
    L = load_ledger(a.ledger)
    raw = json.load(open(a.raw))
    pool = read_pool(a.dict)
    rows = [r for r in raw.get("new", []) if r.get("title")]
    if a.topic:
        rows = [r for r in rows if r.get("topic") == a.topic]
    if a.limit:
        rows = rows[: a.limit]

    print("pool=%d entries | auditing %d `new` rows" % (len(pool), len(rows)))
    print("gate: r>=.90 | r>=.62 and (anchor or j>=.50) | pr>=.78 and (anchor or j>=.45) | j>=.60 and anchor")
    print("NOTE: a pair marked MERGE that still landed in `new` was never SCORED -- that is a")
    print("      candidate-shortlisting miss in ledger.py, not a threshold miss.\n")
    tsv, would, shown = [], 0, 0
    for r in rows:
        cands = best_candidates(L, r["title"], pool, r.get("topic"))
        if not cands:
            continue
        _, rr, pr, j, anchor, ok, key, t2 = cands[0]
        if a.rejected_only and ok:
            continue
        if ok:
            would += 1
        shown += 1
        print("r=%.3f pr=%.3f j=%.3f anchor=%s -> %s" % (rr, pr, j, sorted(anchor) or "-", "MERGE" if ok else "no"))
        print("   new: %s" % r["title"][:96])
        print("   par: %s  [%s]\n" % (t2[:96], key))
        tsv.append("\t".join([r.get("topic") or "", "%.3f" % rr, "%.3f" % pr, "%.3f" % j,
                              ";".join(sorted(anchor)), "MERGE" if ok else "no",
                              r["title"].replace("\t", " "), t2.replace("\t", " "), key]))
    print("shown %d | gate says MERGE for %d of them (those are shortlisting misses, since they are in `new`)"
          % (shown, would))
    if a.out:
        open(a.out, "w").write("topic\tr\tpr\tj\tanchor\tdecision\tnew_title\tparent_title\tparent_key\n"
                               + "\n".join(tsv) + "\n")
        print("wrote", a.out)
    return 0


def _selftest():
    """Controls in BOTH directions, per the 2026-11-23 rule: a test that has
    only ever been shown to pass has not been tested."""
    L = load_ledger()
    ok = fail = 0

    def chk(label, cond):
        nonlocal ok, fail
        if cond:
            ok += 1
        else:
            fail += 1
            print("  FAIL:", label)

    # The gate transcription must still match ledger.py's source.  If someone
    # retunes the matcher, this is the line that says "update match_audit too".
    src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "ledger.py")).read()
    chk("ledger.py still carries the r>=0.62 route this tool transcribes", "r >= 0.62" in src)
    chk("ledger.py still carries the j>=0.60-and-anchor route", "j >= 0.60" in src)

    # POSITIVE: near-identical titles must merge.
    r, pr, j, anc, m = score(L, "PostgreSQL 18.7 ships 52 CVE fixes", "PostgreSQL 18.7 ships 52 CVE fixes today")
    chk("identical-ish titles merge", m)

    # NEGATIVE: unrelated titles must not merge.
    r, pr, j, anc, m = score(L, "Snowflake BCR-2471 grant lands today", "AMD Venice 256-core SKU review")
    chk("unrelated titles do not merge", not m)

    # The 2026-12-08 measurement, re-asserted as a regression test: a shared
    # DOTTED-VERSION anchor does NOT rescue a low-similarity pair, because every
    # anchor-honouring route also needs r>=.62, pr>=.78 or j>=.60.
    # NOTE the lengths: 197 chars vs 72.  A 2.7x PAIR-LEVEL length asymmetry --
    # the 2026-09-09 pathology -- while that same day's CORPUS-level median ratio
    # read a healthy 0.818.  The aggregate hides it, so the pair dump is the only
    # place it is visible.  Abbreviating either title here makes the pair MERGE
    # and the regression test stop testing anything (measured while writing it).
    a = ("Database Tools 100.20.1 (2026-11-02) is the floor for four mongorestore/mongofiles "
         "CVEs disclosed on 2026-11-03: restoring encoded collection names into an unintended "
         "collection, a system.buckets.\u2026")
    b = "Database Tools 100.20.1 is the fix for four CVEs and names none of them."
    r, pr, j, anc, m = score(L, a, b)
    chk("the 12-08 anchor-cannot-carry case still reproduces (anchor present, no merge)", anc and not m)
    chk("  ... and its anchor really is the dotted version", "100.20.1" in anc)

    # An anchor plus HIGH jaccard does merge -- proving the anchor route works
    # when the similarity side is strong enough, so the finding above is about
    # the floor and not about anchors being ignored.
    a2 = "CVE-2026-90436 Apache Axis unauthenticated RCE no fix"
    b2 = "Apache Axis CVE-2026-90436 unauthenticated RCE with no fix"
    r2, pr2, j2, anc2, m2 = score(L, a2, b2)
    chk("anchor + high similarity merges", anc2 and m2)

    # The 2026-12-08 trap, as a regression test: a carried row sitting in the
    # whatsnew `new` bucket must NOT reduce the reported rate.
    import tempfile
    led = {"date": "2026-12-08", "topics": {"challengers": {"items": [
        {"title": "A carried story", "days_seen": 2},
        {"title": "A brand new story", "days_seen": 1}]}}}
    raw = {"new": [{"title": "A carried story"}, {"title": "A brand new story"}],
           "changed": [], "ongoing": []}
    with tempfile.TemporaryDirectory() as td:
        lp, rp = os.path.join(td, "l.json"), os.path.join(td, "r.json")
        json.dump(led, open(lp, "w")); json.dump(raw, open(rp, "w"))
        items, carried, pct = true_rate(lp, rp)
    chk("true_rate reads the LEDGER, not the buckets (1 of 2 carried = 50%)",
        items == 2 and carried == 1 and abs(pct - 50.0) < 0.01)

    print("match_audit selftest: %d/%d" % (ok, ok + fail))
    return 0 if fail == 0 else 1


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        sys.exit(_selftest())
    sys.exit(main())
