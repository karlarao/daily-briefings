#!/usr/bin/env python3
"""Identity-site rewrites the on-main lens_guard.rewrite_identity() does NOT cover.

History (why each exists):
  * runbar  -- 2026-09-18/09-11. The runbar carries label and value in SEPARATE
    spans (`<span class="lbl">Edition</span><span class="val">109</span>`), so a
    pattern like `Edition 109` never matches: the literal never appears
    contiguously. Patch the span VALUES by label, then read back and assert the
    parent's edition/date are gone. Several `Edition 0NN` strings elsewhere in the
    page are legitimate historical prose ("CORRECTION (ed. 064)") and must NOT be
    rewritten -- a blanket substitution would corrupt the correction record.
  * povContent meta -- 2026-09-20. The real shape is FLAT,
    {chair: {viewid: "<navmeta string>"}}, not {viewid: {"meta": ...}}. A guard
    written against the plausible nested shape matched nothing, raised nothing,
    and let two stale editions ship. Drive every value from ONE dict and RAISE if
    nothing changed -- a guard that can match zero things and still pass is not a
    guard.
  * closing tags -- 2026-09-20. strip_host_wrapper() removes trailing
    </body></html> pairs unconditionally, so stored source (which already has
    exactly one) comes out with zero; a builder that appends directly to stored
    source instead gets two, and the next edition inherits them. Browsers ignore
    the second, so it is invisible until someone counts. Collapse-then-assert is
    safe on any input and idempotent.
"""
import re


# 2026-11-02: `rewrite_pov_meta` and `normalize_closing_tags` were written here
# on 2026-11-01 against `origin/main`, which does not carry `lens_extra.py` -- so
# the tree ended up with TWO implementations of each, and the one a future run
# imported would have been whichever module it happened to find. They now
# DELEGATE to `lens_extra`, which is the maturer module (its `rewrite_pov_meta`
# has since absorbed this file's unknown-viewid rejection, so nothing is lost).
# `rebuild_runbar` and `assert_no_stale_identity` below are unique to this file.
from lens_extra import (                                      # noqa: F401
    normalize_closing_tags,
    rewrite_pov_meta as _rewrite_pov_meta_impl,
)


def rewrite_pov_meta(html: str, nav_meta: dict, chairs=None) -> str:
    """Delegate to lens_extra.rewrite_pov_meta (one implementation, not two).

    `chairs` was never used by any caller; it is rejected rather than silently
    ignored, because a parameter that does nothing is worse than none.
    """
    if chairs is not None:
        raise NotImplementedError(
            "chairs= is not supported; lens_extra.rewrite_pov_meta drives every "
            "chair from one nav_meta dict, which is the invariant this guard exists "
            "to enforce")
    return _rewrite_pov_meta_impl(html, nav_meta)


def rebuild_runbar(html: str, *, edition: str, gen: str, model: str,
                   inputs: str, tokens: str, skills_review: str,
                   flag: str, parent_edition: str, parent_dslug: str) -> str:
    """Rebuild the whole <div class="runbar"> and read it back."""
    m = re.search(r'<div class="runbar">.*?</div>', html, re.S)
    assert m, "runbar not found"
    def sp(lbl, val):
        return '<span class="lbl">%s</span><span class="val">%s</span>' % (lbl, val)
    bar = ('<div class="runbar">'
           + sp("Edition", edition) + sp("Generated", gen) + sp("Model", model)
           + sp("Inputs", inputs) + sp("Run tokens", tokens)
           + sp("Skills review", skills_review)
           + '<span class="flag">' + flag + '</span></div>')
    out = html[:m.start()] + bar + html[m.end():]
    back = re.search(r'<div class="runbar">.*?</div>', out, re.S).group(0)
    assert edition in back and gen in back, "runbar rewrite did not take"
    # Check the parent EDITION only where an edition value can appear -- the
    # labelled spans -- not anywhere in the runbar string. 2026-11-02: a bare
    # `parent_edition not in back` failed a CORRECT runbar because the flag line
    # named GitLab CVE-2026-110264, which contains "110". A guard that fails on
    # correct content is the thing that trains people to bypass guards
    # (2026-09-16), and an edition number is 2-4 digits, so bare substring
    # matching against free prose is guaranteed to collide eventually.
    vals = re.findall(r'<span class="val">([^<]*)</span>', back)
    for bad, what in ((parent_edition, "edition"), (parent_dslug, "date")):
        hit = [v for v in vals if v.strip() == bad]
        assert not hit, "parent %s %s still in a runbar value span" % (what, bad)
    assert parent_dslug not in back, "parent date %s still in runbar" % parent_dslug
    return out


def assert_no_stale_identity(html: str, parent_edition: str, parent_dslug: str,
                             allow_prose: bool = True) -> None:
    """Fail if the parent's edition/date survive anywhere they are not prose.

    Legitimate survivors: historical correction prose ("ed. 064"), the ledger's
    own first_seen/last_seen dates, and archive-fallback citation anchors. So we
    only police the identity SITES: title, masthead, JS constants, runbar, NAV,
    povContent meta and the section-shell data-chips.
    """
    sites = []
    t = re.search(r"<title>(.*?)</title>", html, re.S)
    sites.append(("title", t.group(1) if t else ""))
    rb = re.search(r'<div class="runbar">.*?</div>', html, re.S)
    # The runbar's own FLAG line is free prose naming CVEs, and a 2-4 digit
    # edition number collides with it (2026-11-02: "GitLab CVE-2026-110264"
    # contains "110"). Police the labelled VALUE spans, which is where an
    # identity assertion can actually live, not the whole div.
    sites.append(("runbar", " | ".join(
        re.findall(r'<span class="val">([^<]*)</span>', rb.group(0))) if rb else ""))
    # NAV: match to the array's own closing `];`, NOT to the first `;`.
    # DEFECT FOUND AND PROVEN 2026-12-08 (edition 147): the old pattern was
    # `var NAV\s*=.*?;` — and every NAV `meta:` string contains `&middot;`,
    # an HTML entity that ENDS IN A SEMICOLON. So the non-greedy match stopped
    # inside the FIRST entry's meta, handing the guard an 84-byte blob covering
    # 1 of 15 entries. Demonstrated by planting "edition 146 / 2026-12-07" in
    # the v-promises entry: it passed. The 09-09 and 12-07 notes both record
    # NAV drift as a real recurring failure, and this is the guard that was
    # supposed to be policing it while inspecting 4% of it.
    nv = re.search(r"var NAV\s*=\s*\[.*?\n\s*\];", html, re.S)
    if nv is None:                       # tolerate a one-line array
        nv = re.search(r"var NAV\s*=\s*\[.*?\];", html, re.S)
    nav_blob = nv.group(0) if nv else ""
    assert not nv or nav_blob.count('{id:"') >= 2 or nav_blob.count('{id:"') == html.count('{id:"'), (
        "NAV blob covers %d of %d entries — the match is truncating again"
        % (nav_blob.count('{id:"'), html.count('{id:"')))
    sites.append(("NAV", nav_blob))
    pm = re.search(r'id="povContent">(.*?)</script>', html, re.S)
    if pm:
        import json
        sites.append(("povmeta", json.dumps(json.loads(pm.group(1)).get("meta", {}))))
    # The Since-yesterday chip legitimately NAMES the parent edition ("vs edition
    # 109") -- that is its entire job. A blanket parent-edition check fails on
    # correct content, and a guard that fails on correct content trains you to
    # bypass guards (2026-09-16). So strip the known-legitimate references first
    # and police what is left.
    LEGIT = (
        re.compile(r"vs\s+edition\s+0?" + re.escape(parent_edition)),
        re.compile(r"carried\s+from\s+0?" + re.escape(parent_edition)),
        re.compile(r"\(ed\.\s*0?" + re.escape(parent_edition) + r"\)"),
    )
    for name, blob in sites:
        for pat in LEGIT:
            blob = pat.sub("", blob)
        for bad in (parent_edition, parent_dslug):
            assert bad not in blob, (
                "stale %r survives in %s (and it is not a legitimate "
                "'vs edition'/'carried from' reference)" % (bad, name))


# --------------------------------------------------------------------- tests --
# WHY THIS EXISTS (2026-12-09, edition 148)
# ----------------------------------------
# On 2026-12-08 `assert_no_stale_identity` was found INERT: its NAV regex was
# non-greedy over a blob whose entries contain `&middot;` -- an entity ending in
# a semicolon -- so it inspected an 84-byte slice covering 1 of 15 entries and
# passed a planted stale edition.  It was fixed that day and verified by hand.
#
# But this module had NO SELFTEST AT ALL, which is the reason the defect could
# live here: `python3 lens_identity.py --selftest` printed nothing and exited 0,
# so the morning sweep that runs every other lens module's selftest reported
# silence as health.  The 12-08 rule was "plant a poison value and confirm the
# guard catches it"; a one-off hand check does that once, a selftest does it
# every morning.
#
# Every case below is a PAIR: the clean input must pass AND the poisoned input
# must raise (the 2026-11-23 controls-in-both-directions rule).  Positive
# controls use STRINGS, never ints -- the 2026-10-05 run passed int 83 and got a
# TypeError out of re.escape on three "ok raise" lines, i.e. three false passes.
# A control that raises for the wrong reason reports the guard healthy while
# testing nothing, so each expected failure also asserts on the message.
def _selftest():
    ok = 0

    def passes(fn, label):
        nonlocal ok
        try:
            fn()
        except Exception as exc:                       # pragma: no cover
            raise AssertionError("%s: clean input raised %r" % (label, exc))
        ok += 1

    def raises(fn, label, expect=""):
        nonlocal ok
        try:
            fn()
        except AssertionError as exc:
            assert expect in str(exc), (
                "%s: raised, but for the wrong reason (%r does not mention %r)"
                % (label, str(exc), expect))
            ok += 1
            return
        except Exception as exc:                       # pragma: no cover
            raise AssertionError("%s: wrong exception type %r" % (label, exc))
        raise AssertionError("%s: POISON NOT CAUGHT — the guard is inert" % label)

    PE, PD = "147", "2026-12-08"                       # parent identity
    NE, ND = "148", "2026-12-09"                       # this edition

    def page(title, runvals, nav_entries, povmeta):
        vals = "".join('<span class="lbl">L</span><span class="val">%s</span>' % v
                       for v in runvals)
        nav = "var NAV = [\n" + "".join(
            '  {id:"%s",meta:"%s"},\n' % (i, m) for i, m in nav_entries) + "];"
        import json as _j
        return ("<title>%s</title>"
                '<div class="runbar">%s<span class="flag">%s</span></div>'
                "<script>%s</script>"
                '<script type="application/json" id="povContent">%s</script>'
                % (title, vals,
                   "GitLab CVE-2026-110264 due in 3 days",   # contains "110"
                   nav, _j.dumps({"meta": povmeta, "content": {}})))

    # The 12-08 defect itself, reproduced. EVERY entry's meta carries &middot;,
    # which is what truncated the old non-greedy match, and the stale value sits
    # in the LAST entry -- exactly where a 1-of-15 blob cannot see it.
    CLEAN_NAV = [("v-read", "edition %s &middot; today" % NE),
                 ("v-wn", "vs edition %s &middot; 8 rows" % PE),      # legitimate
                 ("v-promises", "98 tracked &middot; edition %s" % NE)]
    POISON_NAV = [("v-read", "edition %s &middot; today" % NE),
                  ("v-wn", "vs edition %s &middot; 8 rows" % PE),
                  ("v-promises", "98 tracked &middot; edition %s" % PE)]

    clean = page("Oracle Competitive Lens — " + ND, [NE, ND, "opus"],
                 CLEAN_NAV, {"oracle": {"v-read": "edition %s" % NE}})
    passes(lambda: assert_no_stale_identity(clean, PE, PD), "clean page")
    raises(lambda: assert_no_stale_identity(
        page("Oracle Competitive Lens — " + ND, [NE, ND, "opus"], POISON_NAV,
             {"oracle": {"v-read": "edition %s" % NE}}), PE, PD),
        "stale edition in LAST nav entry (the 12-08 defect)", "NAV")

    # Each identity site in turn: title, runbar value span, povContent meta.
    raises(lambda: assert_no_stale_identity(
        page("Oracle Competitive Lens — " + PD, [NE, ND], CLEAN_NAV,
             {"oracle": {"v-read": "edition %s" % NE}}), PE, PD),
        "stale date in title", "title")
    raises(lambda: assert_no_stale_identity(
        page("Oracle Competitive Lens — " + ND, [PE, ND], CLEAN_NAV,
             {"oracle": {"v-read": "edition %s" % NE}}), PE, PD),
        "stale edition in a runbar value span", "runbar")
    raises(lambda: assert_no_stale_identity(
        page("Oracle Competitive Lens — " + ND, [NE, ND], CLEAN_NAV,
             {"oracle": {"v-read": "edition %s" % PE}}), PE, PD),
        "stale edition in povContent meta", "povmeta")

    # The 2026-11-02 false positive must STAY fixed: the runbar flag line names
    # CVE-2026-110264, and a parent edition of "110" is a bare substring of it.
    passes(lambda: assert_no_stale_identity(
        page("Oracle Competitive Lens — " + ND, [NE, ND], CLEAN_NAV,
             {"oracle": {"v-read": "edition %s" % NE}}), "110", "2026-10-30"),
        "edition 110 vs a CVE id containing 110 (11-02 false positive)")

    # The three legitimate backward references must not trip the guard.
    for legit in ("vs edition %s" % PE, "carried from %s" % PE, "(ed. %s)" % PE):
        passes(lambda t=legit: assert_no_stale_identity(
            page("Oracle Competitive Lens — " + ND, [NE, ND],
                 [("v-wn", "%s &middot; x" % t)],
                 {"oracle": {"v-wn": t}}), PE, PD),
            "legitimate backward reference %r" % legit)

    # A truncating NAV match must be reported as truncation, not as health.
    # Controls the coverage assertion added 12-08 rather than the staleness check.
    many = [("v-%d" % i, "row %d &middot; x" % i) for i in range(15)]
    p = page("Oracle Competitive Lens — " + ND, [NE, ND], many,
             {"oracle": {"v-read": "edition %s" % NE}})
    passes(lambda: assert_no_stale_identity(p, PE, PD), "15-entry NAV, clean")
    nav_blob = re.search(r"var NAV\s*=\s*\[.*?\n\s*\];", p, re.S).group(0)
    assert nav_blob.count('{id:"') == 15, (
        "the two-tier NAV match covers %d of 15 entries — truncating again"
        % nav_blob.count('{id:"'))
    ok += 1

    # rebuild_runbar: it must take, and must refuse to leave parent values behind.
    rb = rebuild_runbar(p, edition=NE, gen=ND + " 09:09 EST", model="opus",
                        inputs="19 briefs", tokens="~4,000k",
                        skills_review="2027-01-01", flag="x", parent_edition=PE,
                        parent_dslug=PD)
    assert '<span class="val">%s</span>' % NE in rb, "rebuild_runbar did not take"
    assert PD not in re.search(r'<div class="runbar">.*?</div>', rb, re.S).group(0)
    ok += 1
    try:
        rebuild_runbar(p, edition=PE, gen="x", model="m", inputs="i", tokens="t",
                       skills_review="s", flag="f", parent_edition=PE,
                       parent_dslug=PD)
    except AssertionError as exc:
        assert "edition" in str(exc)
        ok += 1
    else:                                              # pragma: no cover
        raise AssertionError("rebuild_runbar accepted the PARENT edition as its own")

    # The delegation contract: a parameter that does nothing is worse than none.
    try:
        rewrite_pov_meta("<html></html>", {}, chairs=["oracle"])
    except NotImplementedError:
        ok += 1
    else:                                              # pragma: no cover
        raise AssertionError("chairs= was silently ignored")

    # normalize_closing_tags on 0, 1 and 2 pairs, and idempotent on its own output.
    for src in ("<p>x</p>", "<p>x</p></body></html>",
                "<p>x</p></body></html></body></html>"):
        one = normalize_closing_tags(src)
        assert one.count("</body>") == 1 and one.count("</html>") == 1, src
        assert normalize_closing_tags(one) == one, "not idempotent: %r" % src
        ok += 1

    print("lens_identity selftest: %d/%d PASS" % (ok, ok))


if __name__ == "__main__":
    import sys
    if "--selftest" in sys.argv:
        _selftest()
    else:
        print(__doc__.splitlines()[0])
        print("usage: lens_identity.py --selftest")
