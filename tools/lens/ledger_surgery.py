#!/usr/bin/env python3
"""Edition 060 ledger surgery.

Two jobs, in this order:

1. CORRECT then FOLD. The 09-10 note predicted events[] would regrow duplicates
   and that a post-hoc matcher is a treadmill. It regrew — but the JDK 27 group
   shows *why* a date-keyed fold could never catch it: one row carries the wrong
   date (2026-09-14; GA is 2026-09-15), and another calls a non-LTS release
   "LTS". A date-keyed matcher cannot merge rows that disagree about the date,
   so the correction has to come first.

2. BUILD-TIME KEY REUSE (the durable fix). `reuse_key` is called before a new
   row is given a slug: if a parent row on the same date is clearly the same
   story, the parent's key is reused, so the duplicate never enters the ledger
   and merge_parent has nothing to carry forward twice.

Both folds keep the 09-10 guards: quantity conflict and hard-identifier
disjointness veto a merge outright.
"""
from __future__ import annotations

import difflib
import re

WORD = re.compile(r"[a-z0-9][a-z0-9.+_-]{1,}")
CVEISH = re.compile(r"\b(?:cve|ghsa)-[0-9][0-9a-z-]{3,}\b", re.I)
QTY = re.compile(r"\b(\d+(?:\.\d+)?)\s?(tb|gb|pb|x|%|ms|tpmc|cvss)\b", re.I)
STOP = {"the", "and", "for", "with", "from", "into", "that", "this", "are",
        "was", "now", "new", "has", "have", "its", "per", "not", "still",
        "all", "one", "two", "but", "you", "your", "will", "than", "then",
        "every", "each", "both", "when", "what", "who", "how", "day", "days"}


def toks(s: str) -> set:
    return {w for w in WORD.findall(s.lower()) if w not in STOP and len(w) > 2}


def anchors(s: str) -> set:
    low = s.lower()
    out = {m.group(0) for m in CVEISH.finditer(low)}
    out |= set(re.findall(r"\b\d+\.\d+(?:\.\d+)?\b", low))
    out |= {w for w in WORD.findall(low) if any(c.isdigit() for c in w) and len(w) > 2}
    return out


def hard_ids(s: str) -> set:
    return {m.group(0).lower() for m in CVEISH.finditer(s)}


def quantity_conflict(a: str, b: str) -> bool:
    """Same unit, different value => never fold (TPC-H 1TB vs 3TB)."""
    qa = {(v, u.lower()) for v, u in QTY.findall(a)}
    qb = {(v, u.lower()) for v, u in QTY.findall(b)}
    for u in {u for _, u in qa} & {u for _, u in qb}:
        va = {v for v, uu in qa if uu == u}
        vb = {v for v, uu in qb if uu == u}
        if va and vb and not (va & vb):
            return True
    return False


def id_disjoint(a: str, b: str) -> bool:
    ia, ib = hard_ids(a), hard_ids(b)
    return bool(ia) and bool(ib) and not (ia & ib)


def jac(a: set, b: set) -> float:
    return len(a & b) / len(a | b) if a and b else 0.0


def _blocked(a: str, b: str) -> bool:
    return quantity_conflict(a, b) or id_disjoint(a, b)


def same_story(a: str, b: str, route: str) -> bool:
    """ADVISORY ONLY — never use this to merge rows unattended.

    Measured on the real events board (see fold_map.py), this returns False for
    genuine duplicates far more often than it returns True, because each
    duplicate is an independently-worded re-summary. Loosening it to catch them
    makes it merge distinct same-date deadlines instead. It is retained to rank
    candidates for a human, not to decide.

    route='anchor' for events/benchmarks; 'similarity' for patch (09-10 rule:
    the anchor route is far too eager on security rows, where every row shares
    'cve', 'kev', 'cvss').
    """
    if _blocked(a, b):
        return False
    ta, tb = toks(a), toks(b)
    j = jac(ta, tb)
    r = difflib.SequenceMatcher(None, a.lower(), b.lower()).ratio()
    if route == "anchor":
        shared = len(anchors(a) & anchors(b))
        return (shared >= 2 and j >= 0.35) or r >= 0.72
    return r >= 0.78 and j >= 0.45


def fold(rows: list, datekey: str, route: str) -> tuple[list, int]:
    """Fold rows sharing a date. Survivor keeps the longest title and absorbs
    the losers' keys into aliases[] so prior-edition diffs still resolve."""
    out, folded = [], 0
    by_date: dict = {}
    for r in rows:
        by_date.setdefault(r.get(datekey) or "", []).append(r)
    for _d, group in by_date.items():
        kept: list = []
        for r in group:
            hit = None
            for k in kept:
                if same_story(r["t"], k["t"], route):
                    hit = k
                    break
            if hit is None:
                kept.append(dict(r))
                continue
            folded += 1
            al = hit.setdefault("aliases", [])
            for a in [r["k"]] + list(r.get("aliases") or []):
                if a not in al and a != hit["k"]:
                    al.append(a)
            if len(r["t"]) > len(hit["t"]):
                hit["t"] = r["t"]
            if not hit.get("url") and r.get("url"):
                hit["url"] = r["url"]
        out.extend(kept)
    out.sort(key=lambda r: (r.get(datekey) or "zzzz", r["k"]))
    return out, folded


# 2026-12-13 (edition 152): the advisory was keying on EXACT `datekey` equality,
# which silently stopped working as `patch[].due` drifted from a date into prose.
# Measured on the edition-151 board: 266 of 331 patch rows carry prose in `due`,
# and only 23 of those share a byte-identical value, so the advisory was
# effectively blind on 243 of 331 rows (73%) -- it peered against nothing and
# printed nothing, which reads exactly like "no duplicates found".
#
# This is the SECOND guard that one field's drift disabled on the same morning:
# tools/ledger/obligations_from_board.py had the identical defect (76% of rows
# invisible) and took the identical fix. Neither failed loudly. The general
# lesson is in CLAUDE.md: a generated check is only as good as the field it
# reads still being shaped like what it was named -- and when a field drifts,
# look for every tool that keys on it, not just the one that surfaced.
_ISO_ANY = re.compile(r"\b(20\d\d-\d\d-\d\d)\b")


def _loose_date(v):
    """The first ISO date in `v`, whether `v` IS a date or merely contains one.

    Returns None when there is no ISO-shaped substring, so a row with a prose
    `due` that names no date still peers against nothing -- which is correct,
    not a regression: it has no date to be a same-date duplicate of.
    """
    s = str(v or "")
    m = _ISO_ANY.search(s)
    return m.group(1) if m else None


def reuse_key(new_row: dict, parent_rows: list, datekey: str, route: str,
              same_as: str | None = None, warn=print):
    """Build-time key reuse.

    HARD-WON CORRECTION (2026-09-11, same day it was written): the first version
    of this delegated the decision to `same_story`, which is the very matcher the
    measurements in fold_map.py prove cannot separate a true duplicate from two
    distinct same-date events. It therefore fired zero times and let a FIFTH
    "PostgreSQL 14 EOL" row onto a board from which four had just been folded.

    Similarity cannot establish identity here. So:

      * `same_as` is the real mechanism — the author declares the parent key.
      * The matcher is kept only as an ADVISORY: it never silently reuses a key,
        it prints the same-date candidates so a duplicate is visible at build
        time instead of discovered an edition later. Silence is the bug; a noisy
        list a human skims is the fix.
    """
    if same_as:
        if not any(p["k"] == same_as for p in parent_rows):
            raise SystemExit(f"reuse_key: same_as={same_as!r} is not a parent row")
        return same_as

    d = _loose_date(new_row.get(datekey))
    peers = [p for p in parent_rows
             if _loose_date(p.get(datekey)) == d] if d else []
    if peers:
        warn(f"  [reuse_key] {len(peers)} existing row(s) already dated {d} — "
             f"confirm none is the same story as {new_row['k']!r}:")
        for p in peers:
            warn(f"      {p['k']:52} {p['t'][:74]}")
    return new_row["k"]


def assert_alias_safe(new_rows: list, parent_rows: list, label: str) -> None:
    """09-10 replacement for assert_no_regression: a fold legitimately shrinks a
    section, so assert no parent key was LOST — it must still be present as a
    key or inside some survivor's aliases[].

    SCOPE, and it bit on 2026-11-11: this guard is SECTION-SCOPED. It cannot see
    a RETIREMENT, which moves a row from `events` to `retired_events` — a
    legitimate CROSS-section move that looks identical to a vanished key. The
    edition-120 build retired six past-dated events and the guard reported
    "6 parent keys vanished", naming exactly those six. The guard is right about
    its contract and wrong about the intent, so do NOT skip it:

        # sections that never retire -> section-scoped, as written
        for sec in ("patch", "claims", "ownclaims", "promises", "gaps",
                    "benchmarks", "buildbets", "skills"):
            assert_alias_safe(new[sec], parent[sec], "alias-safe/" + sec)

        # events participate in retirement -> check the UNION, both directions
        union = new["events"] + new["retired_events"]
        assert_alias_safe(union, parent["events"],         "alias-safe/events+retired")
        assert_alias_safe(union, parent["retired_events"], "alias-safe/retired+events")

    Both directions matter: the first proves nothing left the horizon without a
    home, the second proves the retired list itself was not truncated.
    

    DIRECTION PIN (2026-11-12): run this UNION-for-retiring-sections and FORWARD
    ONLY. The 11-11 note's "in both directions" is wrong -- backwards it asserts
    every NEW key was already in the parent, false for any genuinely new row. It
    only looked right on 11-11 because nothing was added to `events` that day; on
    11-12 it failed on a row added on purpose. A guard that passes because the
    edition was empty in the relevant direction has not been tested.
    """
    # 2026-10-14: TYPE CHECK FIRST. The containment check below treats "a row"
    # as "anything in the list", so a bare key STRING appended where a row dict
    # belonged satisfies it and the row's title/date/url are silently gone
    # (edition 090 shipped two such strings in retired_events; found 10-13 by
    # eye, not by a guard). A guard that iterates rows must assert each one is a
    # dict before trusting any field of it.
    for name, rows in (("new", new_rows), ("parent", parent_rows)):
        bad = [(i, x) for i, x in enumerate(rows) if not isinstance(x, dict)]
        if bad:
            raise SystemExit(
                f"{label}: {len(bad)} non-dict {name} row(s) "
                f"at {[i for i, _ in bad][:5]} -> {[x for _, x in bad][:3]!r}")
        nok = [i for i, x in enumerate(rows) if not x.get("k")]
        if nok:
            raise SystemExit(
                f"{label}: {len(nok)} {name} row(s) with no key at {nok[:5]}")

    have = set()
    for r in new_rows:
        have.add(r["k"])
        have.update(r.get("aliases") or [])
    missing = [p["k"] for p in parent_rows if p["k"] not in have]
    if missing:
        raise SystemExit(f"{label}: {len(missing)} parent keys vanished: {missing[:5]}")


# --------------------------------------------------------------------- tests --
# WHY THIS EXISTS (2026-12-09, edition 148)
# ----------------------------------------
# This module holds the two load-bearing dedupe guards (quantity conflict and
# hard-identifier disjointness), the ADVISORY-only `same_story`, and
# `assert_alias_safe` -- whose contract has been corrected twice (11-11 scope,
# 11-12 direction).  It had NO SELFTEST, so `python3 ledger_surgery.py
# --selftest` printed nothing and exited 0: the morning sweep read silence as
# health, which is exactly how `lens_identity.assert_no_stale_identity` stayed
# inert until 2026-12-08.
#
# Every documented finding below is pinned as a test, with controls in BOTH
# directions (2026-11-23): the clean case must pass AND the poisoned case must
# be refused.  The cases are not synthetic inventions -- each is the measured
# pair from the dated note that produced the rule, so a future retune that
# breaks one is told which finding it is overturning.
def _selftest():
    ok = 0

    def chk(cond, label):
        nonlocal ok
        assert cond, "FAIL: " + label
        ok += 1

    # --- guard 1: quantity conflict (2026-09-10). Dell TPC-H 1TB vs 3TB: same
    # vendor, same month, near-identical wording, genuinely different runs.
    A = "Dell PowerEdge TPC-H 1TB result posted at 1.2M QphH"
    B = "Dell PowerEdge TPC-H 3TB result posted at 1.2M QphH"
    chk(quantity_conflict(A, B), "1TB vs 3TB is a quantity conflict")
    chk(not quantity_conflict(A, A), "identical text is not a conflict")
    chk(not quantity_conflict(A, "Dell PowerEdge TPC-H result posted"),
        "no unit on one side is not a conflict")
    chk(not same_story(A, B, "anchor"), "quantity conflict blocks the anchor route")

    # --- guard 2: hard-identifier disjointness (2026-09-10). A JFrog KEV row
    # must not fold into a Kestra one just because both say CVE and KEV.
    C = "JFrog Artifactory CVE-2026-82329 added to CISA KEV, due in 5 days"
    D = "Kestra CVE-2026-71319 added to CISA KEV, due in 5 days"
    chk(id_disjoint(C, D), "different CVE ids are disjoint")
    chk(not id_disjoint(C, C), "the same CVE id is not disjoint")
    chk(not id_disjoint(C, "KEV adds an entry with no id named"),
        "an id on only one side is not disjoint")
    chk(not same_story(C, D, "similarity"), "id disjointness blocks the similarity route")

    # --- same_story is ADVISORY and its documented asymmetry must hold.
    # Measured 2026-09-11: true duplicates often score LOWER than same-date
    # pairs that must never merge, so this returns False on real duplicates a
    # lot.  Pinning that keeps a future "fix" from loosening it into a merger.
    J1 = "JDK 27 reaches general availability"
    J2 = "Java 27 ships on 15 September as a non-LTS release"
    chk(not same_story(J1, J2, "anchor"),
        "same_story declines an independently-worded true duplicate (09-11)")
    chk(same_story("Oracle CSPU ships 11 database patches",
                   "Oracle CSPU ships 11 database patches today", "anchor"),
        "same_story accepts a near-identical restatement")
    # the 09-10 route split: the anchor route is too eager on security rows
    chk(not same_story("Snowflake CVSS 9.1 cve-2026-11111 kev",
                       "Fabric CVSS 9.1 cve-2026-22222 kev", "similarity"),
        "two different CVEs sharing only cve/kev/cvss vocabulary never fold (09-10)")

    # MEASURED WHILE WRITING THIS TEST, and it is the 09-11 finding in miniature:
    # "Oracle CSPU ships" against "Oracle CSPU ships 11 database patches today"
    # -- a plain TRUNCATION of one sentence -- scores r=0.567 with ZERO shared
    # anchors ("11" is two characters, below the anchor floor) and does NOT fold.
    # A guard tuned to catch that would merge distinct same-date deadlines, which
    # is the trade fold_map.py measured and refused. Pinned as a decline.
    chk(not same_story("Oracle CSPU ships",
                       "Oracle CSPU ships 11 database patches today", "anchor"),
        "a truncation of the same sentence still declines at r=0.567 (09-11)")

    # --- fold(): survivor keeps the LONGEST title and absorbs loser keys.
    rows = [{"k": "a", "date": "2026-12-15", "t": "Oracle CSPU ships 11 database patches"},
            {"k": "b", "date": "2026-12-15", "t": "Oracle CSPU ships 11 database patches today"},
            {"k": "c", "date": "2026-12-16", "t": "Kubernetes v1.38 GA"}]
    out, n = fold(rows, "date", "anchor")
    chk(n == 1, "fold folded exactly one pair")
    chk(len(out) == 2, "fold left two survivors")
    surv = [r for r in out if r["date"] == "2026-12-15"][0]
    chk(surv["t"].endswith("today"), "survivor kept the LONGER title")
    chk(set(surv["aliases"]) == {"a"} or set(surv["aliases"]) == {"b"},
        "the loser's key is preserved in aliases[]")
    # a fold must never cross dates, however similar the rows
    xd = [{"k": "x", "date": "2026-12-10", "t": "Fabric Runtime 2.0 becomes the default"},
          {"k": "y", "date": "2026-12-11", "t": "Fabric Runtime 2.0 becomes the default"}]
    chk(fold(xd, "date", "anchor")[1] == 0, "fold never merges across dates")

    # --- reuse_key: `same_as` is the mechanism; the matcher is advisory only.
    parent = [{"k": "oracle-cspu-dec-15", "date": "2026-12-15", "t": "Oracle CSPU"},
              {"k": "iceberg-113-freeze", "date": "2026-12-15", "t": "Iceberg freeze"}]
    draft = {"k": "oracle-december-cspu-new-slug", "date": "2026-12-15", "t": "Oracle CSPU ships"}
    said = []
    got = reuse_key(draft, parent, "date", "anchor", warn=said.append)
    chk(got == draft["k"], "reuse_key NEVER silently reuses a key (09-11 correction)")
    chk(any("2 existing row(s)" in s for s in said),
        "reuse_key printed the same-date peers as an advisory")
    chk(all("oracle-cspu-dec-15" in s or "already dated" in s or "iceberg" in s
            for s in said), "the advisory names the candidate keys")
    chk(reuse_key(draft, parent, "date", "anchor", same_as="oracle-cspu-dec-15",
                  warn=said.append) == "oracle-cspu-dec-15",
        "an explicit same_as is honoured")
    try:
        reuse_key(draft, parent, "date", "anchor", same_as="not-a-parent-key")
    except SystemExit as exc:
        chk("not a parent row" in str(exc), "same_as against a non-existent key is refused")
    else:                                              # pragma: no cover
        raise AssertionError("reuse_key accepted a same_as that is not on the board")
    # a draft on a date with no peers must stay silent, not warn emptily
    quiet = []
    reuse_key({"k": "z", "date": "2027-03-01", "t": "x"}, parent, "date", "anchor",
              warn=quiet.append)
    chk(not quiet, "no peers on that date -> no advisory noise")

    # --- assert_alias_safe. FORWARD ONLY (11-12 direction pin) and
    # SECTION-SCOPED (11-11 scope note). Both corrections are pinned here.
    P = [{"k": "p1", "t": "one"}, {"k": "p2", "t": "two"}]
    assert_alias_safe([{"k": "p1", "t": "one"}, {"k": "p2", "t": "two"}], P, "identity")
    ok += 1
    assert_alias_safe([{"k": "p1", "t": "one", "aliases": ["p2"]}], P, "folded")
    ok += 1
    # a genuinely NEW row must not fail it -- the 11-12 defect was asserting the
    # reverse direction, which fails on any edition that adds a row.
    assert_alias_safe([{"k": "p1"}, {"k": "p2"}, {"k": "brand-new"}], P, "added")
    ok += 1
    try:
        assert_alias_safe([{"k": "p1", "t": "one"}], P, "poison/vanished")
    except SystemExit as exc:
        chk("vanished" in str(exc) and "p2" in str(exc),
            "a dropped parent key is caught AND named")
    else:                                              # pragma: no cover
        raise AssertionError("POISON NOT CAUGHT — a parent key vanished silently")
    # 2026-10-14: a bare key STRING where a row dict belonged satisfies a naive
    # containment check while the row's title/date/url are silently gone.
    try:
        assert_alias_safe(["p1", {"k": "p2"}], P, "poison/bare-string")
    except SystemExit as exc:
        chk("non-dict" in str(exc), "a bare string row is refused (10-14)")
    else:                                              # pragma: no cover
        raise AssertionError("POISON NOT CAUGHT — a bare string passed as a row")
    try:
        assert_alias_safe([{"t": "no key here"}], P, "poison/keyless")
    except SystemExit as exc:
        chk("no key" in str(exc), "a keyless row dict is refused")
    else:                                              # pragma: no cover
        raise AssertionError("POISON NOT CAUGHT — a keyless row passed")

    # --- tokenisation: STOP words must not create false overlap, and a dotted
    # version must register as an anchor (it is what the 09-08 anchor route
    # exists for).
    chk("2.0.1" in anchors("DuckDB 2.0.1 is the only patched build"),
        "a dotted version is an anchor")
    chk("cve-2026-40217" in hard_ids("LiteLLM CVE-2026-40217 is in KEV"),
        "a CVE id is a hard identifier, lowercased")
    chk(not (toks("the and for with from") & {"the", "and", "for"}),
        "stop words are dropped before scoring")
    chk(jac(set(), set()) == 0.0, "jaccard of empty sets is 0, not a ZeroDivisionError")

    print("ledger_surgery selftest: %d/%d PASS" % (ok, ok))


if __name__ == "__main__":
    import sys
    if "--selftest" in sys.argv:
        _selftest()
    else:
        print(__doc__.splitlines()[0] if __doc__ else "ledger_surgery")
        print("usage: ledger_surgery.py --selftest")
