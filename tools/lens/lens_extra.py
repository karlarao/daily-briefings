#!/usr/bin/env python3
"""Lens build guards that were written in past runs but never landed on main.

Every function here was developed in a session whose branch was not merged, so
each has been RE-DERIVED from scratch at least once (see CLAUDE.md: the
"STILL not on main" notes of 09-10 .. 09-16, and the 10-04 rule that a run must
IMPORT and CALL what yesterday's note claims exists).  They live beside
lens_guard.py so a build gets them for free.

House rule inherited from the 2026-10-05 finding: a guard that cannot fail is
worse than no guard, and a helper that raises must never fall through to a
default that looks like a result.  Everything here raises LensBuildError; none
of it returns a reassuring empty set on error.
"""
from __future__ import annotations
import json, re
from lens_guard import LensBuildError


# ---------------------------------------------------------------------------
# 1. povContent["meta"] — the SEVENTH identity site.
#    Shape is FLAT: {chair: {viewid: "<string>"}}.  A guard written against the
#    plausible nested shape {viewid: {"meta": ...}} matched nothing, raised
#    nothing, and let edition 068 ship "edition 067" left-rail labels on every
#    chair (2026-09-20 finding).  Hence the "changed nothing -> raise".
# ---------------------------------------------------------------------------
_POV_RE = re.compile(
    r'(<script type="application/json" id="povContent">)(.*?)(</script>)', re.S)


def rewrite_pov_meta(html: str, navmeta: dict, *, require: int = 1) -> str:
    """Drive every povContent meta string from one navmeta dict.

    navmeta maps viewid -> the meta text every chair should show.  Raises if the
    block is missing, unparseable, flat-shape-violating, or if NOTHING changed.
    """
    m = _POV_RE.search(html)
    if not m:
        raise LensBuildError("povContent block not found")
    try:
        blob = json.loads(m.group(2))
    except Exception as exc:
        raise LensBuildError(f"povContent is not valid JSON: {exc!r}") from exc
    meta = blob.get("meta")
    if not isinstance(meta, dict) or not meta:
        raise LensBuildError("povContent['meta'] missing or not a dict")

    # A viewid that exists in NO chair is a typo, and writing it would silently
    # ADD a dead key while still reporting "changed" -- i.e. the guard passes
    # having rewritten nothing real. Reject it before touching data. (Found
    # 2026-11-01 in an independent re-implementation of this function; folded
    # back here 2026-11-02 so the stronger check is the only one that survives.)
    known = set()
    for views in meta.values():
        if isinstance(views, dict):
            known |= set(views)
    unknown = sorted(v for v in navmeta if v not in known)
    if unknown:
        raise LensBuildError(
            f"unknown povContent meta viewid(s) {unknown}; known: {sorted(known)}")

    changed, seen = 0, 0
    for chair, views in meta.items():
        if not isinstance(views, dict):
            raise LensBuildError(
                f"povContent['meta'][{chair!r}] is {type(views).__name__}, "
                "expected dict — the FLAT {chair:{viewid:str}} shape")
        for vid, cur in list(views.items()):
            if not isinstance(cur, str):
                raise LensBuildError(
                    f"povContent['meta'][{chair!r}][{vid!r}] is "
                    f"{type(cur).__name__}, expected str")
            seen += 1
            if vid in navmeta and cur != navmeta[vid]:
                views[vid] = navmeta[vid]
                changed += 1
    if seen == 0:
        raise LensBuildError("povContent['meta'] held no viewid entries")
    if changed < require:
        raise LensBuildError(
            f"rewrite_pov_meta changed {changed} of {seen} entries "
            f"(required >= {require}) — a check that matches nothing is not a check")
    out = m.group(1) + json.dumps(blob, ensure_ascii=False) + m.group(3)
    return html[:m.start()] + out + html[m.end():]


# ---------------------------------------------------------------------------
# 2. Closing tags.  strip_host_wrapper() removes trailing </body></html> pairs
#    unconditionally, so a page staged from STORED source comes out with zero;
#    a builder that appends directly to stored source gets two (2026-09-19 and
#    2026-09-20 findings — the published 069 parent carried two).  Browsers
#    ignore the extra, so it is invisible until someone counts.
# ---------------------------------------------------------------------------
def normalize_closing_tags(html: str) -> str:
    """Collapse to exactly one trailing </body></html>, then assert it. Idempotent."""
    out = re.sub(r"(?:\s*</body>\s*</html>\s*)+$", "\n", html).rstrip() + "\n</body></html>\n"
    nb, nh = out.count("</body>"), out.count("</html>")
    if (nb, nh) != (1, 1):
        raise LensBuildError(
            f"after normalize: {nb} </body> and {nh} </html>, expected 1 and 1")
    return out


# ---------------------------------------------------------------------------
# 3. No parent identity string anywhere in the output.
#    rewrite_identity() + assert_identity_consistent() cover the sites they know.
#    This is the catch-all for the ones nobody listed yet.  It must NOT fire on
#    legitimate historical prose — "CORRECTION (ed. 064)", "carried from 083",
#    "vs edition 083" are backward references and are correct (2026-09-18 and
#    2026-10-04 findings).  Positive controls below use STRINGS, not ints: the
#    10-05 run passed int 83 and got a TypeError out of re.escape on all three
#    "ok raise" lines, i.e. three false passes (a control that raises for the
#    wrong reason reports the guard healthy while testing nothing).
# ---------------------------------------------------------------------------
# "against" and "compared with" join the vocabulary 2026-10-06: the Since-
# yesterday lede legitimately reads "This edition against edition 084", which
# is a backward reference, not a claim to be 084.
# 2026-10-15: a DIRECTIONAL qualifier may be separated from the value by INLINE
# MARKUP. assert_not_parent_identity fired on a CORRECT Since-yesterday line
# reading "Diff against <b>edition 092 / 2026-10-14</b>": "against" was already
# in the vocabulary, but `lead.rstrip()` ended in "<b>", so the anchored pattern
# could not see it. A tag does not change whether a reference is qualified, and
# bolding the edition number is the obvious thing to write, so the blind spot
# would recur.
#
# The tolerance is deliberately NOT extended to the bare nouns "edition"/"ed.".
# First cut allowed tags after every alternative and the module's own self-test
# caught it within the minute: `<span class="lbl">Edition</span><span
# class="val">083</span>` -- the split-span RUNBAR, the single identity site the
# 2026-09-18 note records as unfindable by a contiguous regex -- stopped raising,
# because "Edition" plus markup read as a backward reference. It is the opposite:
# a directional word ("against", "vs", "since") qualifies what follows it across
# markup, while a bare label followed by markup and a number IS the assertion.
# So the noun route still requires the value to sit immediately after it.
# 2026-10-19: FIFTH predicate gap, and the fifth time the TEXT was right and the
# PREDICATE was wrong. The set matched "carried forward from" (passive) but not
# "carry forward from" -- which is the natural phrasing when the subject is
# plural and present-tense, and it is exactly how the scope disclosure the spec
# requires reads: "Claim Watch, Mirror ... carry forward from edition 096
# unrevised". The guard failed four chair Reads over correct content, which is
# the 2026-10-18 failure mode (a guard that fails on correct content trains you
# to bypass guards). Widened to the whole verb family; still anchored to a
# direction phrase immediately before the number, so a bare noun cannot pass.
_BACKREF = re.compile(
    r"(?:(?:carr(?:y|ies|ied|ying) (?:forward )?from|vs\.?|versus|against|compared (?:with|to)|"
    r"relative to|since)(?:\s*</?(?:b|i|em|strong|span|code)[^>]*>)*"
    r"|ed\.|edition)\s*$", re.I)


_LEDGER_BLOCK = re.compile(
    r'<script type="application/json" id="lensLedger">.*?</script>', re.S)


def assert_not_parent_identity(html: str, parent_ed: str, parent_date: str,
                               *, strip_ledger: bool = True,
                               check_date: bool = False) -> None:
    """Refuse a page that still asserts the PARENT's edition or date as its own.

    The embedded ledger is excluded by default: it is a data island holding many
    dated rows, including retired ones that legitimately carry the parent's date.
    A date inside it is data, not an identity assertion -- and leaving it in made
    the guard fire on its own `retired_events` list.

    `check_date` is OFF by default, and that is a deliberate scoping decision
    rather than a weakening (2026-10-06). A lens edition REPORTS dates for a
    living: the Longitudinal table has a row for the parent's date, and a
    correction legitimately says "published 2026-10-05". A blanket scan for the
    parent date therefore collides with correct content every time, and a guard
    that cries wolf is a guard people start bypassing. The parent DATE's genuine
    identity positions -- title, masthead sub, GEN, DSLUG, runbar generated --
    are each driven from one source and read back by
    `lens_guard.assert_identity_consistent`, which compares the rendered value
    against the intended one instead of hunting for a string. What is left here
    is the parent EDITION, which has no legitimate non-identity use outside a
    backward reference, and those are whitelisted above.
    """
    if strip_ledger:
        html = _LEDGER_BLOCK.sub("", html)
    if not isinstance(parent_ed, str) or not isinstance(parent_date, str):
        raise LensBuildError(
            "parent_ed and parent_date must be STRINGS (e.g. '084', not 84) — "
            "an int silently makes this guard a TypeError instead of a check")
    hits = []
    for pat in (rf"[Ee]dition\s+{re.escape(parent_ed)}\b",
                rf"\bED\s*=\s*\"{re.escape(parent_ed)}\"",
                # The runbar puts the label and the value in SEPARATE spans, so
                # "Edition 084" never appears contiguously and the pattern above
                # cannot see it -- the structural blind spot the 2026-09-18 note
                # describes. A positive control for the bare value caught this
                # guard missing it on 2026-10-06.
                rf"<span class=\"val\">{re.escape(parent_ed)}</span>",
                ) + ((re.escape(parent_date),) if check_date else ()):
        for m in re.finditer(pat, html):
            lead = html[max(0, m.start() - 48):m.start()]
            if _BACKREF.search(lead.rstrip()):
                continue                      # legitimate backward reference
            hits.append((m.group(0), lead[-40:].replace("\n", " ")))
    if hits:
        raise LensBuildError(
            f"{len(hits)} unqualified parent-identity assertion(s) survive: {hits[:5]}")


def _selftest_assert_not_parent_identity() -> str:
    """Positive AND negative controls, with strings. Returns 'N/N'."""
    ok = tot = 0
    must_raise = [
        '<span class="val">083</span> Edition 083 here',
        'GEN="x", ED="083", DSLUG="2026-10-04"',
        '<span class="lbl">Edition</span><span class="val">083</span>',
    ]
    # the parent DATE is only an identity assertion under check_date; both the
    # raising and the non-raising side are tested so the scoping cannot rot.
    date_cases = [
        ('<title>Oracle Competitive Lens — 2026-10-04</title>', True, True),
        ('<title>Oracle Competitive Lens — 2026-10-04</title>', False, False),
        ('<td><code>2026-10-04</code></td> published 2026-10-04', True, True),
        ('<td><code>2026-10-04</code></td> published 2026-10-04', False, False),
    ]
    must_pass = [
        'carried from 083', 'carried forward from 083', 'vs edition 083',
        'vs. edition 083', 'CORRECTION (ed. 083)', 'unchanged since 2026-10-04',
        'Edition 085 · Generated 2026-10-06', 'versus edition 083',
    ]
    for s in must_raise:
        tot += 1
        try:
            assert_not_parent_identity(s, "083", "2026-10-04")
        except LensBuildError:
            ok += 1
    for s in must_pass:
        tot += 1
        try:
            assert_not_parent_identity(s, "083", "2026-10-04"); ok += 1
        except LensBuildError:
            pass
    for s, flag, want in date_cases:
        tot += 1
        try:
            assert_not_parent_identity(s, "083", "2026-10-04", check_date=flag)
            got = False
        except LensBuildError:
            got = True
        if got == want:
            ok += 1
    tot += 1                                   # the int-vs-str guard itself
    try:
        assert_not_parent_identity("x", 83, "2026-10-04")   # type: ignore[arg-type]
    except LensBuildError:
        ok += 1
    return f"{ok}/{tot}"


# ---------------------------------------------------------------------------
# 4. Structure: every NAV id has a <section>, every <section> has a NAV entry,
#    and no section carries its own inline panel-head (which renders
#    "undefined" in the global head plus a duplicate below).
# ---------------------------------------------------------------------------
def assert_structure(html: str, expect_sections: int | None = None) -> int:
    sec_ids = re.findall(r'<section class="view[^"]*"\s+id="([^"]+)"', html)
    if not sec_ids:
        sec_ids = re.findall(r'<section[^>]*\bid="(v-[^"]+)"', html)
    nav_ids = re.findall(r'\bid:\s*"(v-[^"]+)"', html)
    if not sec_ids:
        raise LensBuildError("no <section> ids found — selector drift")
    if not nav_ids:
        raise LensBuildError("no NAV ids found — selector drift")
    missing = [i for i in nav_ids if i not in sec_ids]
    orphan = [i for i in sec_ids if i not in nav_ids]
    if missing:
        raise LensBuildError(f"NAV ids with no section (renders empty panel): {missing}")
    if orphan:
        raise LensBuildError(f"sections with no NAV entry (unreachable): {orphan}")
    inline = re.findall(r'<section[^>]*\bid="(v-[^"]+)"[^>]*>\s*(?:<[^>]+>\s*)?'
                        r'<div class="panel-head"', html)
    if inline:
        raise LensBuildError(f"sections carrying an inline panel-head: {inline}")
    for sid in sec_ids:
        m = re.search(r'<section[^>]*\bid="%s"([^>]*)>' % re.escape(sid), html)
        attrs = m.group(1) if m else ""
        for need in ("data-title", "data-eyebrow", "data-chips"):
            if need not in attrs:
                raise LensBuildError(f"section {sid} missing {need}")
    if expect_sections is not None and len(sec_ids) != expect_sections:
        raise LensBuildError(
            f"{len(sec_ids)} sections, expected {expect_sections}")
    return len(sec_ids)


# ---------------------------------------------------------------------------
# 4b. Markup-integrity guard.
#
#     THE HOLE THIS FILLS (2026-11-23).  An edition-132 build truncated row
#     prose to a character count and so cut INSIDE HTML tags, shipping
#     `<span class`, `<a href="https://d` and `</c` into table cells.
#     `assert_table_shape` passed (the column counts were right) and guard 5
#     passed (the citations were present) -- NEITHER validates markup
#     integrity, and the only thing that caught it was the per-section size
#     delta (92,453 bytes against the parent).
#
#     Two checks, both cheap:
#       * `<` and `>` must balance inside each generated section;
#       * no `<tag...` may sit immediately before `</td>`, `</th>`, `</li>`
#         or `</p>`, which is what a mid-tag cut looks like.
#
#     FALSE POSITIVE TO EXPECT when checking by hand instead: a fragment like
#     `<a href="https://d` is a legitimate prefix of any URL beginning with
#     "d", so an ad-hoc grep for it is noisier than this guard.  The guard
#     only fires when such a fragment is UNTERMINATED at a cell boundary.
# ---------------------------------------------------------------------------
_TRUNC_RE = re.compile(r"<[a-zA-Z/][^<>]{0,60}(?=</t[dh]>|</li>|</p>)")


def section_bodies(html: str) -> dict:
    """{section id: inner html} for every <section id="v-..."> in the page."""
    out = {}
    for m in re.finditer(r'<section[^>]*\bid="(v-[^"]+)"[^>]*>', html):
        sid, start = m.group(1), m.end()
        end = html.find("</section>", start)
        out[sid] = html[start:end if end != -1 else len(html)]
    return out


def assert_markup_sane(html: str, sids) -> bool:
    """Fail on a truncated tag inside any of `sids`.

    Pass the sections this build GENERATED; inherited sections are the
    parent's problem and a carried defect would fail every future build.
    """
    want = set(sids)
    bad = []
    for sid, body in section_bodies(html).items():
        if sid not in want:
            continue
        opens, closes = body.count("<"), body.count(">")
        if opens != closes:
            bad.append("%s: %d '<' vs %d '>'" % (sid, opens, closes))
        for frag in _TRUNC_RE.findall(body):
            bad.append("%s: truncated tag %r" % (sid, frag))
    if bad:
        raise LensBuildError("MARKUP NOT SANE:\n  " + "\n  ".join(bad))
    return True


def _selftest_assert_markup_sane() -> str:
    good = ('<section class="view" id="v-x" data-title="x" data-eyebrow="x" '
            'data-chips="x"><table><tr><td>fine <a href="https://docs.example/'
            'a">src</a></td></tr></table></section>')
    assert assert_markup_sane(good, {"v-x"}) is True
    ok = 0
    for bad in (
        # mid-tag cut before a cell close -- the real edition-132 shapes
        '<section id="v-x"><table><tr><td>text <span class</td></tr></table></section>',
        '<section id="v-x"><table><tr><td>text <a href="https://d</td></tr></table></section>',
        '<section id="v-x"><p>text <em</p></section>',
        '<section id="v-x"><ul><li>text <b class="x"</li></ul></section>',
        # a stray unmatched '<' -- note the balance check is a COUNT, not a
        # parse, so it catches a stray bracket and not a never-closed tag
        '<section id="v-x"><td>a < b</td></section>',
    ):
        try:
            assert_markup_sane(bad, {"v-x"})
        except LensBuildError:
            ok += 1
    # a section NOT in sids must be ignored even when broken
    assert assert_markup_sane(
        '<section id="v-y"><td>text <span class</td></section>', {"v-x"}) is True
    # a legitimate URL prefix that IS terminated must pass
    assert assert_markup_sane(
        '<section id="v-x"><td><a href="https://d.example/p">s</a></td></section>',
        {"v-x"}) is True
    total = 1 + ok + 2
    assert ok == 5, "expected 5 raises, got %d" % ok
    return "assert_markup_sane: %d/%d" % (total, 8)


# ---------------------------------------------------------------------------
# 5. Day-count drift detector.  A row's stated day count lives in BOTH its
#    `due`/date prose and its `t` prose; a repair that edits one leaves the
#    other.  The 10-05 run found 9 stale counts its own hand pass missed, and
#    the fix that worked was to drive the repair FROM THIS DETECTOR'S OUTPUT
#    rather than from a hand list — the detector already knows row, field,
#    stated and actual.  Returns a list of dicts; it does NOT repair.
# ---------------------------------------------------------------------------
_DAYS_RE = re.compile(r"(\d{1,4})\s*(?:d\b|days?\b)", re.I)


def daycounts_rows(rows: list, today: str, *, datefield: str = "date",
                   exempt: set | None = None) -> list:
    """Find rows whose stated 'N days' disagrees with |today - row date|."""
    from datetime import date as _d
    exempt = exempt or set()
    y, mo, dd = (int(x) for x in today.split("-"))
    t0 = _d(y, mo, dd)
    out = []
    for r in rows:
        if not isinstance(r, dict) or r.get("k") in exempt:
            continue
        ds = r.get(datefield) or r.get("due") or r.get("announced") or ""
        m = re.search(r"\d{4}-\d{2}-\d{2}", str(ds))
        if not m:
            continue
        ry, rm, rd = (int(x) for x in m.group(0).split("-"))
        actual = abs((t0 - _d(ry, rm, rd)).days)
        for field in ("due", "t", "v", "date"):
            val = r.get(field)
            if not isinstance(val, str):
                continue
            for dm in _DAYS_RE.finditer(val):
                stated = int(dm.group(1))
                if stated != actual and stated < 2000:   # 2026 is a year, not a count
                    out.append({"k": r.get("k"), "field": field,
                                "stated": stated, "actual": actual,
                                "date": m.group(0), "text": val[:90]})
    return out


# ---------------------------------------------------------------------------
# 6. Identifier probe — the companion `reuse_key` needs and does not have.
#    Measured 2026-10-06: reuse_key's similarity route returned "no peer" for
#    FIVE of eight drafted patch rows that were already on the board
#    (nextjs-og-imageresponse-rce-94545, apple-coregraphics-86950-exploited,
#    fastify-4x-authbypass-no-fix, pgbouncer-scram-nonce-preauth-crash-19888,
#    and a vLLM sibling).  The date route has the mirror defect: it cannot see
#    a same-story row filed under a different date, which is how the 10-12
#    macos-14 brownout nearly got a fresh slug beside the 10-05 and 11-02 rows
#    for the same migration.
#
#    So: never trust a bare "no peer".  Probe by HARD identifier (CVE/GHSA id)
#    and by product noun across the whole section, ignoring dates, first.
# ---------------------------------------------------------------------------
# Bounded on purpose. An unbounded r"(?:CVE|GHSA)[-\w]+" also matches the bare
# word "CVEs", so every parent row mentioning "28 CVEs" collides with every
# other one — 26 false hits on first use, 2026-10-06. The 2026-10-05 note
# warned about exactly this ("bound it to CVE-\\d{4}-\\d+") and it was
# reintroduced anyway; the guard raising is what surfaced it.
_ID_RE = re.compile(r"(?:CVE-\d{4}-\d{4,}|GHSA-[0-9a-z]{4}-[0-9a-z]{4}-[0-9a-z]{4})", re.I)


# A CVE's NUMERIC TAIL, as it appears inside a kebab key: `apache-axis-90436-...`.
# Why this exists (measured 2026-11-25): _ID_RE matches only a FULL
# `CVE-YYYY-NNNNN` string, and this board routinely writes the id into the KEY as
# a bare tail while the row's prose never spells it out. Nine rows on the
# edition-133 board were in that shape, including two of the board's flagship
# no-reachable-fix cases -- `apache-axis-90436-kev-no-fix-will-ever-exist` (a LIVE
# KEV entry whose text names no id at all) and
# `spring-security-59273-no-oss-fix-6x-5x` (the Critical) -- plus
# `postgres-mcp-85620`, `edk2-pxe-97631`, `pinot-73322`. For every one of those the
# id route was STRUCTURALLY blind: a future edition drafting `CVE-2026-90436` gets
# "no peer" and mints a duplicate. That is not hypothetical -- the Roller pair
# (`...unauth-deser-xmlrpc-kev` + `...kev-overdue-triage`) is exactly that outcome,
# and it WAS catchable by full id, so the probe simply had not been run.
#
# Deliberately ONE-DIRECTIONAL and >=5 digits. The new row must carry a real full
# id; we then look for its tail in parent keys. Matching bare-tail against
# bare-tail both ways would collide with the version numbers this board also puts
# in keys (`parquet-java-1180`, `litellm-1107`, `mysql-8412`, `rust-1980` are all
# 4-digit versions, not CVE tails), which is the same over-match the 2026-10-06
# note recorded when `_ID_RE` was left unbounded and "CVEs" collided 26 ways.
_TAIL_RE = re.compile(r"(?:^|-)(\d{5,7})(?=-|$)")


def id_tails(ids) -> set:
    """Numeric tails (>=5 digits) of full CVE ids, for matching against keys."""
    out = set()
    for i in ids:
        m = re.match(r"CVE-\d{4}-(\d{5,7})$", i, re.I)
        if m:
            out.add(m.group(1))
    return out


def probe_identifiers(new_row: dict, parent_rows: list, *, nouns: list | None = None) -> list:
    """Return parent rows sharing a hard id (or a given product noun) with new_row.

    Date-agnostic and similarity-agnostic on purpose: this is the check that
    catches what the other two routes structurally cannot.  Since 2026-11-25 it
    also matches a full id in `new_row` against its NUMERIC TAIL in a parent KEY,
    because that is how this board usually stores an id (see _TAIL_RE above).
    """
    blob = " ".join(str(new_row.get(f, "")) for f in ("k", "t", "due", "date"))
    ids = {i.upper() for i in _ID_RE.findall(blob)}
    tails = id_tails(ids)
    nouns = [n.lower() for n in (nouns or [])]
    hits = []
    for r in parent_rows:
        pb = " ".join(str(r.get(f, "")) for f in ("k", "t", "due", "date"))
        pids = {i.upper() for i in _ID_RE.findall(pb)}
        ptails = set(_TAIL_RE.findall(str(r.get("k", ""))))
        # WORD-BOUNDARY the noun route (2026-11-25). A bare substring test makes
        # any noun that is a substring of a common word collide: probing "roller"
        # for the Apache Roller duplicate returned argocd-, nvidia-infra-
        # controller- and ingress-nginx- rows, because "roller" sits inside
        # "controller". Three of four hits were noise, which is survivable under
        # the standing "read the hits, never count them" rule and pointless to
        # keep. Boundaries still match multi-word and hyphenated nouns
        # ("spring security", "parquet-java").
        if ((ids & pids) or (tails & ptails)
                or any(re.search(r"\b%s\b" % re.escape(n), pb, re.I) for n in nouns)):
            hits.append(r)
    return hits


def _selftest_probe_identifiers() -> str:
    """Controls in BOTH directions -- the 2026-11-23 rule."""
    parent = [
        # the real edition-133 shape: id only in the key, prose never names it
        {"k": "apache-axis-90436-kev-no-fix-will-ever-exist",
         "t": "An inbound SOAP Fault makes Axis load the named class."},
        {"k": "spring-security-59273-no-oss-fix-6x-5x",
         "t": "A Critical pre-auth SpEL RCE whose OSS fix exists only on 7.0/7.1."},
        # 4-digit VERSION numbers in keys, which must never match a CVE tail
        {"k": "parquet-java-1180-corruption", "t": "parquet-java 1.18.0 corruption."},
        {"k": "mysql-8412-cspu-docker-image-only", "t": "MySQL 8.4.12 docker only."},
        # a row that DOES spell its id out, for the original full-id route
        {"k": "roller-dup", "t": "Apache Roller CVE-2026-129448 unauth deser."},
    ]
    cases = [
        # (new row, expected hit keys)
        ({"k": "axis-90436-redraft", "t": "Apache Axis CVE-2026-90436 is in KEV."},
         ["apache-axis-90436-kev-no-fix-will-ever-exist"]),
        ({"k": "spring-sec-redraft", "t": "Spring Security CVE-2026-59273, Critical."},
         ["spring-security-59273-no-oss-fix-6x-5x"]),
        ({"k": "roller-redraft", "t": "Roller CVE-2026-129448 overdue."},
         ["roller-dup"]),
        # must NOT match a version-numbered key: 1180 is 4 digits, below the floor
        ({"k": "pq-redraft", "t": "parquet CVE-2026-1180 hypothetical."}, []),
        # must NOT match on an unrelated tail
        ({"k": "other", "t": "Unrelated CVE-2026-77777 thing."}, []),
        # no id at all -> no id-route hits
        ({"k": "noid", "t": "A release with no identifier."}, []),
    ]
    ok = 0
    for row, want in cases:
        got = [h["k"] for h in probe_identifiers(row, parent)]
        if got == want:
            ok += 1
        else:
            print("  FAIL %r -> %r want %r" % (row["k"], got, want))
    # and the noun route must still work
    got = [h["k"] for h in probe_identifiers({"k": "x", "t": "y"}, parent, nouns=["mysql"])]
    ok += 1 if got == ["mysql-8412-cspu-docker-image-only"] else 0
    if got != ["mysql-8412-cspu-docker-image-only"]:
        print("  FAIL noun route -> %r" % got)
    # ...and must NOT match a noun that is merely a substring of another word
    coll = [{"k": "a-controller-row", "t": "An ingress controller issue."},
            {"k": "roller-row", "t": "Apache Roller deserialization."}]
    got = [h["k"] for h in probe_identifiers({"k": "x", "t": "y"}, coll, nouns=["roller"])]
    ok += 1 if got == ["roller-row"] else 0
    if got != ["roller-row"]:
        print("  FAIL noun boundary -> %r" % got)
    return "%d/%d" % (ok, len(cases) + 2)


def assert_probed(new_rows: list, parent_rows: list, noun_map: dict) -> dict:
    """Probe every drafted row and REFUSE a silent empty result.

    noun_map maps a drafted row's key -> the product nouns to probe for.  A key
    missing from noun_map raises: deciding 'this row needs no probe' has to be
    explicit, because the whole failure mode here is a check that quietly
    matched nothing and was read as 'genuinely new'.
    """
    missing = [r["k"] for r in new_rows if r["k"] not in noun_map]
    if missing:
        raise LensBuildError(
            "no probe nouns declared for: %s — an undeclared row is an "
            "unprobed row" % missing)
    return {r["k"]: [h["k"] for h in probe_identifiers(r, parent_rows,
                                                       nouns=noun_map[r["k"]])]
            for r in new_rows}


if __name__ == "__main__":
    # EVERY selftest in this module must be reachable from here.  The 11-19
    # run found `patch_radar.py --selftest` printing nothing and exiting 0
    # because its functions were only reachable by import -- a selftest
    # invocation that cannot fail reports health for a check it never ran.
    print("assert_not_parent_identity self-test:",
          _selftest_assert_not_parent_identity())
    print(_selftest_assert_markup_sane())
    print("probe_identifiers self-test:", _selftest_probe_identifiers())

def fill(tpl: str, cites: list, label: str = "") -> str:
    """Substitute ``%s`` placeholders LEFT TO RIGHT, asserting the count matches.

    WHY THIS EXISTS (2026-11-29, edition 138 -- the FIFTH recurrence)
    ----------------------------------------------------------------
    %-formatting an HTML block that embeds cite() output has now failed on this
    board on 2026-09-17, 09-18 (three times in one build), 09-20, and again
    today. Two independent causes, one symptom:

      1. A literal ``%`` in ledger prose ("5% Core Technology Commission",
         "a >95% win rate", "55% off the series peak") is read as a conversion
         specifier and raises, or worse consumes the wrong operand.
      2. Counting ``%s`` across a 20-line HTML literal is error-prone, and the
         failure surfaces as `TypeError: not enough arguments for format
         string` on the line that CONCATENATES, not the line that miscounted.

    The 2026-09-18 note already prescribed "build HTML blocks by concatenation
    with explicit str()", which is right but easy to forget under time
    pressure. This is the enforcement: it cannot miscount silently, it never
    interprets any other ``%`` sequence, and its error names the block.

    >>> fill("<p>a %s b %s</p>", ["X", "Y"], "demo")
    '<p>a X b Y</p>'
    >>> fill("100% done %s", ["X"], "literal-percent")
    '100% done X'
    """
    n = tpl.count("%s")
    if n != len(cites):
        raise LensBuildError(
            "fill(%s): template has %d '%%s' placeholders but %d citations were "
            "passed -- count them, do not adjust one to match the other"
            % (label or "?", n, len(cites)))
    out = tpl
    for c in cites:
        out = out.replace("%s", str(c), 1)
    return out


def _selftest_fill() -> str:
    """6 cases, including the two shapes that have actually broken builds."""
    ok = 0
    assert fill("a %s b %s", ["1", "2"], "t") == "a 1 b 2"; ok += 1
    # a literal % must survive untouched -- the 09-17 / 09-20 failure
    assert fill("35% faster %s", ["s"], "t") == "35% faster s"; ok += 1
    assert fill("5% Core Technology Commission %s", ["s"], "t").endswith("s"); ok += 1
    # no placeholders, no citations
    assert fill("plain", [], "t") == "plain"; ok += 1
    for bad in (([], 1), (["a", "b"], 1)):
        cites, nph = bad
        try:
            fill("x %s" * nph, cites, "t")
        except LensBuildError:
            ok += 1
        else:
            raise AssertionError("fill accepted a count mismatch: %r" % (cites,))
    return "fill selftest: %d/6 PASS" % ok


# ---------------------------------------------------------------- 2026-11-30 --
_TAGS = ("b", "i", "code", "span", "a", "em", "strong")


def ledger_markup_defects(ledger: dict, tags=_TAGS) -> list:
    r"""Rows whose PROSE FIELDS carry unbalanced or nested inline markup.

    WHY THIS EXISTS (2026-11-30, edition 139)
    -----------------------------------------
    `assert_markup_sane` checks SECTION BODIES.  The embedded ledger's prose is
    not a section body, so every authored `t` field in claims[]/patch[]/events[]
    has always been outside every guard -- and inheritance carries a defect
    there forward for as long as nobody counts.

    It also exists because of HOW the defect was counted on 2026-11-29.  That
    run measured balance with `v.count('<b>') != v.count('</b>')` and reported
    "eight ledger rows carry unbalanced <b> tags".  Re-measured here with a
    matcher that knows an opening tag may carry ATTRIBUTES, **seven of those
    eight were false positives**: the rows open with `<b class="corr">`, which a
    literal `'<b>'` count cannot see, so a correctly-closed row reads as having
    one more close than open.  Exactly one was real.

    LESSON, and the reason this is a function and not a one-off script: a guard
    written with the wrong matcher does not merely miss defects, it MANUFACTURES
    a repair backlog -- and a hand-repair of authored prose is the single most
    destructive thing this build does (the fold-map notes say so repeatedly).
    Seven unnecessary edits to authored text is a worse outcome than the one
    defect.  Count with a matcher that models the markup.

    Returns [(listname, key, field, opens, closes, maxdepth)] for fields that
    are unbalanced OR nest a tag inside itself (nested <b> is meaningless in
    HTML and is the shape the real defect took).
    """
    import re
    bad = []
    pats = {t: (re.compile(r"<%s(?:\s[^>]*)?>" % t, re.I), re.compile(r"</%s\s*>" % t, re.I))
            for t in tags}
    both = {t: re.compile(r"<%s(?:\s[^>]*)?>|</%s\s*>" % (t, t), re.I) for t in tags}
    for name, rows in sorted(ledger.items()):
        if not isinstance(rows, list):
            continue
        for row in rows:
            if not isinstance(row, dict):
                continue
            for field, val in row.items():
                if not isinstance(val, str) or "<" not in val:
                    continue
                for t in tags:
                    o = len(pats[t][0].findall(val))
                    c = len(pats[t][1].findall(val))
                    if not o and not c:
                        continue
                    depth = mx = 0
                    for m in both[t].finditer(val):
                        depth += -1 if m.group(0).startswith("</") else 1
                        mx = max(mx, depth)
                    if o != c or mx > 1:
                        bad.append((name, row.get("k"), field, o, c, mx))
    return bad


def assert_ledger_markup(ledger: dict, allow: set | None = None, tags=_TAGS) -> int:
    """Raise if any ledger prose field has unbalanced/nested inline markup.

    `allow` is a set of (listname, key, field) tuples for defects knowingly
    carried -- it exists so this guard can be switched on over an inherited
    board without a blind regex repair, NOT as a permanent exemption.
    """
    allow = allow or set()
    bad = [b for b in ledger_markup_defects(ledger, tags) if (b[0], b[1], b[2]) not in allow]
    if bad:
        lines = ["%s/%s.%s: open=%d close=%d maxdepth=%d" % b for b in bad]
        raise AssertionError("ledger prose markup defects (%d):\n  %s"
                             % (len(bad), "\n  ".join(lines)))
    return len(ledger_markup_defects(ledger, tags))


def _selftest_ledger_markup() -> str:
    ok = 0
    # the 2026-11-29 false-positive shape: attributes on the opening tag
    led = {"patch": [{"k": "a", "t": '<b class="corr">CORRECTED</b> fine'}]}
    assert ledger_markup_defects(led) == [], "attributed open tag must not flag"
    assert assert_ledger_markup(led) == 0
    ok += 2
    # the one genuine shape: nested <b>, outer never closed
    led = {"patch": [{"k": "b", "t": '<b>outer <b>inner</b>'}]}
    d = ledger_markup_defects(led)
    assert len(d) == 1 and d[0][:3] == ("patch", "b", "t"), d
    assert d[0][3:] == (2, 1, 2), d
    ok += 2
    # nested but BALANCED is still a defect (nested <b> is meaningless)
    led = {"patch": [{"k": "c", "t": '<b>a <b>b</b></b>'}]}
    assert len(ledger_markup_defects(led)) == 1, "balanced nesting must flag"
    ok += 1
    # the repair this run applied: drop the inner tag -> clean
    led = {"patch": [{"k": "b", "t": '<b>outer inner</b>'}]}
    assert ledger_markup_defects(led) == []
    ok += 1
    # allow-list suppresses a known carried defect, and only that one
    led = {"patch": [{"k": "b", "t": '<b>x <b>y</b>'}, {"k": "z", "t": '<i>q'}]}
    try:
        assert_ledger_markup(led, allow={("patch", "b", "t")})
        raise SystemExit("should have raised for z")
    except AssertionError as e:
        assert "z" in str(e) and "patch/b" not in str(e), str(e)
    ok += 1
    # non-string and non-list fields are ignored, not crashed on
    assert ledger_markup_defects({"edition": 139, "x": [1, "s", None]}) == []
    ok += 1
    return "ledger_markup selftest: %d/%d PASS" % (ok, ok)


def clip_html(s: str, n: int = 200) -> str:
    r"""Truncate an HTML fragment to <= n chars WITHOUT cutting a tag or entity.

    WHY THIS EXISTS (2026-11-30, edition 139)
    -----------------------------------------
    `corrections_064.py` retires an event with `r["t"][:200]`, a BYTE slice of
    markup.  Measured on the edition-138 board: 9 of 141 `retired_events` rows
    are exactly 200 chars, and two of those are damaged -- one cut inside
    `<code>istio-release.storage.googleapis.com<`, one left with an unclosed
    `<i>` because the slice landed just after the opening tag, which bolds /
    italicises everything after it wherever the row is rendered.

    The damage is currently invisible because `retired_events` is ledger-only
    history that no section renders.  That is exactly why it survived: an
    unrendered field is outside every visual check AND outside
    `assert_markup_sane`, which only looks at section bodies.  The same
    expression copied into a path that DOES render would ship a visibly broken
    row.  Fix the truncation, not the 9 rows.

    Clips at the last tag boundary at or before n, never inside `<...>` and
    never inside an `&entity;`, then closes whatever is still open in reverse
    order so the fragment is well-formed on its own.
    """
    import re
    if len(s) <= n:
        # NOT an early return (2026-11-30): a fragment can be at or under the
        # cap and STILL be unbalanced, because an earlier byte-slice truncation
        # already damaged it -- which is exactly the state the 9 `retired_events`
        # rows are in. Balancing is the whole point, so fall through to it.
        out = s
    else:
        cut = n
        lt, gt = s.rfind("<", 0, cut), s.rfind(">", 0, cut)
        if lt > gt:                  # inside a tag -> step back before it
            cut = lt
        amp = s.rfind("&", 0, cut)   # inside an entity -> step back before it
        if amp != -1 and ";" not in s[amp:cut] and cut - amp <= 10:
            cut = amp
        out = s[:cut].rstrip()
    open_tags = []
    for m in re.finditer(r"<(/?)([a-zA-Z][a-zA-Z0-9]*)(?:\s[^>]*)?>", out):
        closing, tag = m.group(1), m.group(2).lower()
        if tag in ("br", "hr", "img", "input", "meta", "link"):
            continue
        if closing:
            if open_tags and open_tags[-1] == tag:
                open_tags.pop()
            elif tag in open_tags:
                open_tags.remove(tag)
        else:
            open_tags.append(tag)
    for tag in reversed(open_tags):
        out += "</%s>" % tag
    return out


def _selftest_clip_html() -> str:
    ok = 0
    assert clip_html("short", 200) == "short"                      # under the cap
    ok += 1
    # never cut inside a tag: the real istio shape, where the 200th char lands
    # mid-ELEMENT.  Closing the element is correct and keeps more content than
    # dropping it; what must never happen is a half-written tag.
    s = "a" * 190 + "<code>istio-release.storage.googleapis.com</code>"
    r = clip_html(s, 200)
    assert ledger_markup_defects({"x": [{"k": "t", "t": r}]}) == [], r[-40:]
    assert r.rfind("<") < r.rfind(">"), r[-40:]
    # and when the cut lands INSIDE the opening tag itself, step back before it
    r2 = clip_html("b" * 193 + "<code>xyz</code>", 196)
    assert r2 == "b" * 193, r2
    ok += 3
    # close what is left open: the real apple shape
    s = "x <i>Not a real tail that keeps going for a while longer"
    r = clip_html(s, 12)
    assert r.endswith("</i>"), r
    assert r.count("<i>") == 1 and r.count("</i>") == 1, r
    ok += 2
    # nesting closes in reverse order
    s = "<b>bold <i>ital and then a great deal more text here</i></b>"
    r = clip_html(s, 20)
    assert r.endswith("</i></b>"), r
    ok += 1
    # a tag that closed before the cut is not re-closed
    s = "<b>bb</b> then plenty more prose to push past the limit"
    r = clip_html(s, 25)
    assert r.count("</b>") == 1, r
    ok += 1
    # never cut inside an entity
    s = "y" * 196 + "&mdash; tail"
    r = clip_html(s, 200)
    assert "&" not in r, r[-20:]
    ok += 1
    # void tags are not closed
    r = clip_html("<br>" + "z" * 300, 20)
    assert "</br>" not in r
    ok += 1
    # output is always well-formed by the balance guard's own matcher
    for n in (5, 12, 20, 50, 199, 200):
        r = clip_html("<b>a <i>b</i> c</b> " + "q" * 400, n)
        assert ledger_markup_defects({"x": [{"k": "t", "t": r}]}) == [], (n, r)
    ok += 1
    # a fragment UNDER the cap but already damaged by a prior byte slice is
    # still balanced (the real apple-os-27-ga-sep14 shape, 200 chars exactly)
    dmg = "x" * 190 + "<i>Not a "
    assert len(dmg) <= 200
    r = clip_html(dmg, 200)
    # whitespace is NOT stripped on the under-cap path -- that path is
    # byte-faithful and only appends the missing close tag
    assert r == "x" * 190 + "<i>Not a </i>", r
    assert ledger_markup_defects({"x": [{"k": "t", "t": r}]}) == []
    ok += 2
    # an UNDAMAGED fragment under the cap is returned byte-identical
    for clean in ("plain text", "<b>bold</b> tail", "a &mdash; b", ""):
        assert clip_html(clean, 200) == clean, clean
    ok += 1
    return "clip_html selftest: %d/%d PASS" % (ok, ok)
