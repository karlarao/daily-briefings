#!/usr/bin/env python3
"""Edition 139 markup repairs, applied to the LEDGER before any section renders.

Build-order rule (2026-09-14): corrections go into the ledger BEFORE section
generation, never into the assembled HTML afterwards -- otherwise the rendered
table is generated from the pre-fix ledger and still carries the old value.

THREE repairs, all tag-only.  Not one word of authored prose changes; that is
the constraint the fold-map notes keep insisting on, and it is why these were
hand-read instead of regex-repaired.

1. patch/thp-madv-collapse-dirty-folio-68086.t -- a NESTED <b> whose outer tag
   never closes (10 open, 9 close), so everything after it renders bold in the
   one place this row does render.  Repair: delete the redundant INNER <b>,
   keeping the existing close as the outer one.  Nested <b> is meaningless in
   HTML, so removing it changes nothing a reader sees except the bug.

2+3. retired_events/{apple-os-27-ga-sep14, istio-gcp-registry-scream-test-sep15}
   -- both exactly 200 chars and both cut mid-markup by the `r["t"][:200]` byte
   slice in corrections_064.py's retirement step.  Repair: re-clip with
   `lens_extra.clip_html`, which never cuts inside a tag or entity and closes
   what is left open.  The slice itself is fixed at source so the next
   retirement cannot recreate this.

NOT repaired, deliberately: 9 further rows nest a tag inside itself but are
BALANCED, so they render correctly.  Un-nesting them means editing authored
prose for zero reader-visible gain, and the 2026-11-29 measurement is the
cautionary tale -- a naive `'<b>'` count called 8 rows broken when 7 of them
open with `<b class="corr">` and were fine all along.  They are allow-listed in
`assert_ledger_markup` so the guard can run green over a known board, which is
not the same as pretending they are clean.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lens_extra as X

# (list, key, field) triples that nest-but-balance: carried, not defects that render wrong.
NESTED_OK = {
    ("benchmarks", "tpch-3000gb-hpe-dl525-gen13-epyc-9586f-price-perf-flat", "t"),
    ("events", "genie-mcp-beta-endpoint-sunset-oct31", "t"),
    ("events", "azure-gpv1-storage-retirement-oct13", "t"),
    ("patch", "pg-28-cves-aug13", "t"),
    ("patch", "mongodb-82-no-fixed-version", "t"),
    ("patch", "struts-ognl-kev-oct11-and-104711-no-fix", "t"),
    ("patch", "mysql-80-server-absent-from-oct-2026-cpu", "t"),
    ("retired_events", "duckdb-14-eol-nov17", "t"),
    ("retired_events", "chromium-125350-kev-due-nov24", "t"),
}

CLIP_ROWS = [("retired_events", "apple-os-27-ga-sep14"),
             ("retired_events", "istio-gcp-registry-scream-test-sep15")]


def _row(led, name, key):
    for r in led.get(name, []):
        if isinstance(r, dict) and r.get("k") == key:
            return r
    raise KeyError("%s/%s not on the board" % (name, key))


def apply(led: dict) -> list:
    """Mutate `led` in place. Returns a list of (what, detail) for the report."""
    done = []

    # --- 1. the one row whose markup renders wrong -----------------------
    r = _row(led, "patch", "thp-madv-collapse-dirty-folio-68086")
    before = r["t"]
    bad = ("<b>WORSENED 2026-11-14: <code>kernel.org</code> now lists "
           "<b>Linux 7.2 as end of life, 7.2.15 being its final release</b>")
    good = ("<b>WORSENED 2026-11-14: <code>kernel.org</code> now lists "
            "Linux 7.2 as end of life, 7.2.15 being its final release</b>")
    assert bad in before, "thp row no longer carries the known defect -- re-read it"
    r["t"] = before.replace(bad, good, 1)
    assert len(r["t"]) == len(before) - 3, "repair must remove exactly '<b>'"
    # words are untouched: compare with all tags stripped
    import re
    strip = lambda s: re.sub(r"<[^<>]*>", "", s)
    assert strip(r["t"]) == strip(before), "prose changed -- refuse"
    done.append(("patch/thp-madv-collapse-dirty-folio-68086",
                 "deleted a redundant nested <b>; 10/9 -> 1 open 1 close in that clause"))

    # --- 2+3. the two 200-char truncation casualties ---------------------
    for name, key in CLIP_ROWS:
        r = _row(led, name, key)
        before = r["t"]
        if X.ledger_markup_defects({name: [r]}):
            r["t"] = X.clip_html(before, 200)
            assert not X.ledger_markup_defects({name: [r]}), (name, key)
            done.append(("%s/%s" % (name, key),
                         "re-clipped tag-aware: %d -> %d chars, markup now balanced"
                         % (len(before), len(r["t"]))))

    # --- the guard this run switched on ---------------------------------
    X.assert_ledger_markup(led, allow=NESTED_OK)
    done.append(("assert_ledger_markup",
                 "green with %d nested-but-balanced rows allow-listed" % len(NESTED_OK)))
    return done


if __name__ == "__main__":
    import json
    import lens_guard as G
    html = open(sys.argv[1] if len(sys.argv) > 1 else "lens/index.html", encoding="utf-8").read()
    led = G.load_ledger(html)
    for what, detail in apply(led):
        print("  %-62s %s" % (what, detail))
