#!/usr/bin/env python3
"""Edition 139 assembly: splice sections, rewrite every identity site, guard, write."""
import sys, os, json, re
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "tools", "lens"))
import lens_guard as G, lens_extra as X, lens_links as L
import build_139_sections as B, read_139 as R

TODAY, ED, PARENT_ED = "2026-11-30", "139", "138"
GEN = "2026-11-30 09:35 EST"
led = json.load(open(os.path.join(HERE, "ledger_139.json")))
parent = G.load_ledger(open(os.path.join(HERE, "index.html"), encoding="utf-8").read())
html = open(os.path.join(HERE, "index.html"), encoding="utf-8").read()

# ---- guard 4: host wrapper -------------------------------------------
html = G.strip_host_wrapper(html)

# ---- Since yesterday --------------------------------------------------
def render_wn():
    pk = {r["k"] for r in parent["patch"]}
    new_patch = [r for r in led["patch"] if r["k"] not in pk]
    out = ['<p class="lede">Diff of this edition\'s embedded ledger against edition %s. %s</p>'
           % (PARENT_ED, L.cite(None, TODAY, today=TODAY))]
    out.append("<h3>&#128312; New on the board</h3><ul>")
    for r in new_patch:
        out.append("<li>%s %s</li>" % (re.sub(r"\s+", " ", r["t"])[:600],
                   L.cite(r.get("url"), TODAY, today=TODAY)))
    out.append("</ul>")
    out.append("<h3>&#128314; Movement</h3><ul>")
    for txt in [
      "<b>A carried reading was backwards and is corrected: tzdb 2026f is current and its Cuba change "
      "took effect 2026-11-01</b>, so the row's &ldquo;Cuba closed on NONE&rdquo; is retired. Every "
      "engine still on 2026e returns wrong <code>America/Havana</code> times <b>now</b>, and the first "
      "engine measured carrying 2026f is Aurora PostgreSQL 18.6.2.",
      "<b>Tomcat CVE-2026-133325 sharpened from &ldquo;no fix released&rdquo; to &ldquo;no "
      "<code>[VOTE]</code> called at all&rdquo;</b> on day 11. The prior row said a tag was planned for "
      "2026-12-01; <code>dev@tomcat.apache.org</code> for November holds 1,876 threads and none of them "
      "proposes 11.0.30, 10.1.63 or 9.0.125.",
      "<b>Three of today's findings CONFIRMED rows rather than correcting them</b>, which is worth as "
      "much as a correction: the Snowflake Legacy Notebook row already carried 2027-05-31 (its slug "
      "still reads <code>...-nov</code> &mdash; read the field), Fabric Runtime 1.3 was already undated "
      "after yesterday's fix, and the GPUStack floor already read &ldquo;2.3.1, NOT 2.2.2&rdquo;.",
      "<b>Countdowns: 37 rewritten, 94 declined.</b> The declines are the point &mdash; prose like "
      "&ldquo;47 days behind community&rdquo; is not a countdown to the row's own date, and the "
      "adjacency rule is what separates them mechanically.",
    ]:
        out.append("<li>%s %s</li>" % (txt, L.cite(None, TODAY, today=TODAY)))
    out.append("</ul>")
    out.append("<h3>&#10160; Still standing</h3><ul>")
    for txt in [
      "<b>Oracle Secure Backup's KEV entry is 32 days past its CISA date</b> and still filed under "
      "&ldquo;PHP Group / PHP&rdquo;, with NVD's 316 CPEs naming no Oracle product &mdash; a "
      "vendor- or CPE-driven sweep of a vulnerable estate returns clean. Oracle closed the alert on "
      "2026-11-06, so the affected-product list is now final.",
      "<b>GPUStack's KEV clock is 18 days past due</b> with <code>forensicTriage: Yes</code>, and the "
      "same box carries a Critical CVSS 9.0 with no CVE id that OSV cannot see &mdash; 19 of its 22 "
      "published advisories are absent from OSV.",
      "<b>Apache Axis 1.x remains the board's cleanest no-reachable-fix row</b>: the ASF does not "
      "expect to ship an Axis 1.x release fixing it, and Maven Central holds exactly one version, 1.4, "
      "last updated 2006-04-23.",
    ]:
        out.append("<li>%s %s</li>" % (txt, L.cite(None, TODAY, today=TODAY)))
    out.append("</ul>")
    out.append('<p>Rows dropped off the board: <b>0</b> &mdash; nine dated rows land TODAY and their '
               'dates have not yet passed, so the retirement pass belongs to edition 140. %s</p>'
               % L.cite(None, TODAY, today=TODAY))
    return "\n".join(out), len(new_patch)

WN, n_new = render_wn()

# ---- sections ---------------------------------------------------------
MUST = ['tomcat-133325-newest-build-on-every-line-is-the-affected-one',
        'arrow-rs-bloom-filters-plaintext-in-encrypted-parquet',
        'litellm-40217-kev-due-dec2',
        'gpustack-102895-kev-exploited-unauth-admin-gpu-clusters',
        'tzdata-2026c-stale-wrong-local-times-no-fix']
EVENTS, n_events = B.render_events(led)
PATCH, shown = B.render_patch(led, MUST)
LONGI, st = B.render_longitudinal()

SHARED = {"v-events": EVENTS, "v-patch": PATCH, "v-longitudinal": LONGI, "v-wn": WN}
NSEC = len(X.section_bodies(html))
html = G.splice_sections(html, SHARED, expect=NSEC)

# ---- chair-flipped bodies + povContent -------------------------------
m = re.search(r'(<script type="application/json" id="povContent">)(.*?)(</script>)', html, re.S)
pov = json.loads(m.group(2))
NAVMETA = "edition %s &middot; nine cutovers, one date" % ED
CHIPS_READ = ("edition %s &middot; %s &middot; %d dated rows land today"
              % (ED, TODAY, len([r for r in led["events"] if (r.get("date") or "")[:10] == TODAY])))
changed = 0
for chair, body in R.CHAIRS.items():
    c = pov["content"][chair]["v-read"]
    c["h"] = body
    c["e"] = "PINNED &middot; EDITION %s" % ED
    c["c"] = CHIPS_READ
    pov["meta"][chair]["v-read"] = NAVMETA
    pov["meta"][chair]["v-wn"] = "edition %s &middot; vs edition %s" % (ED, PARENT_ED)
    changed += 1
assert changed == 4
# the flipped v-read shell must carry ORACLE's body (2026-09-09: an empty shell
# renders a blank panel on first paint, before setPov() runs)
blob = json.dumps(pov, ensure_ascii=False)
assert "edition %s" % PARENT_ED not in NAVMETA
html = html[:m.start(2)] + blob + html[m.end(2):]

# ---- identity: all seven sites ---------------------------------------
html = G.rewrite_identity(html, ED, TODAY, GEN)
CHIPS = {
  "v-read":        CHIPS_READ,
  "v-wn":          "vs edition %s &middot; %d new row%s" % (PARENT_ED, n_new, "" if n_new == 1 else "s"),
  "v-events":      "%d dated &middot; %d land today" % (n_events, len([r for r in led["events"] if (r.get("date") or "")[:10] == TODAY])),
  "v-patch":       "%d tracked &middot; %d shown" % (len(led["patch"]), len(shown)),
  "v-longitudinal":"%d runs &middot; %d urgent lanes" % (st["runs"], st["cur"]["urgent"]),
  "v-claims":      "%d tracked &middot; carried from %s" % (len(led["claims"]), PARENT_ED),
  "v-mirror":      "%d own claims &middot; carried from %s" % (len(led["ownclaims"]), PARENT_ED),
  "v-gaps":        "%d open &middot; carried from %s" % (len(led["gaps"]), PARENT_ED),
  "v-promises":    "%d rows &middot; carried from %s" % (len(led["promises"]), PARENT_ED),
  "v-bench":       "%d audited &middot; carried from %s" % (len(led["benchmarks"]), PARENT_ED),
  "v-build":       "%d bets &middot; carried from %s" % (len(led["buildbets"]), PARENT_ED),
  "v-skills":      "%d bets &middot; re-rank 2027-01-01" % len(led["skills"]),
  "v-questions":   "carried from %s &middot; unrevised" % PARENT_ED,
  "v-perf":        "carried from %s &middot; unrevised" % PARENT_ED,
  "v-dossiers":    "8 vendors &middot; carried from %s" % PARENT_ED,
}
NAV = dict(CHIPS); NAV["v-read"] = NAVMETA
NAV["v-wn"] = "vs edition %s &middot; %d new row%s" % (PARENT_ED, n_new, "" if n_new == 1 else "s")
html = G.refresh_nav(html, NAV)

# ---- the SEVENTH identity site: each <section> shell's own data-chips.
# First paint reads the shell attribute BEFORE setPov() runs, and splice leaves
# it alone, so it drifts silently (2026-09-14). Measured on the 138 parent:
# three shells still read "carried from 119" -- twenty editions stale -- which
# is exactly why every shell is now driven from the SAME dict as the nav
# instead of being hand-maintained.
shell_fixed = []
for vid, chip in CHIPS.items():
    pat = re.compile(r'(id="%s"[^>]*?data-chips=")([^"]*)(")' % re.escape(vid))
    mm = pat.search(html)
    if not mm:
        continue
    if mm.group(2) != chip:
        shell_fixed.append((vid, mm.group(2), chip))
        html = html[:mm.start(2)] + chip + html[mm.end(2):]
assert shell_fixed, "no shell data-chips changed -- a guard that matches nothing is not a guard"
print("  section-shell data-chips rewritten: %d" % len(shell_fixed))
for vid, before, after in shell_fixed:
    print("     %-16s %-46s -> %s" % (vid, before[:44], after[:60]))
# NARROW, not broad (the 2026-11-29 lesson, which this check violated on its
# first run): "vs edition 138" is CORRECT because 138 is the diff baseline, so a
# bare "edition 138" pattern rejects right content. Only the shapes that
# genuinely mean stale identity are refused.
stale_shells = re.findall(
    r'data-chips="[^"]*(?:from 119|from 137|edition 139 &middot; 2026-11-29'
    r'|PINNED &middot; EDITION 138)[^"]*"', html)
assert not stale_shells, stale_shells
# and a POSITIVE assertion that this edition's number actually arrived
assert re.search(r'data-chips="edition 139 &middot; 2026-11-30', html), "v-read chip missing 139"
# runbar: rebuilt wholesale, because the label and value live in SEPARATE spans
# so no contiguous "Edition 138" literal exists for a regex to find (2026-09-18)
RUNBAR = (
 '<span class="lbl">Edition</span><span class="val">%s</span>'
 '<span class="lbl">Generated</span><span class="val">%s</span>'
 '<span class="lbl">Model</span><span class="val">claude-opus-5</span>'
 '<span class="lbl">Inputs</span><span class="val">%dd ledger &middot; 19 lanes</span>'
 '<span class="lbl">Run tokens</span><span class="val">~4,585k</span>'
 '<span class="lbl">Skills review</span><span class="val">2027-01-01</span>'
 % (ED, GEN, st["runs"]))
mb = re.search(r'(<div class="runbar">)(.*?)(<span class="flag")', html, re.S)
assert mb, "runbar not found"
html = html[:mb.end(1)] + RUNBAR + html[mb.start(3):]
rb = re.search(r'<div class="runbar">(.*?)<span class="flag"', html, re.S).group(1)
assert PARENT_ED not in rb and "2026-11-29" not in rb, "stale runbar"
assert ED in rb and GEN in rb
# povContent meta/e/c staleness -- narrow patterns only (the 11-29 lesson: a
# guard that rejects "vs edition 138" rejects CORRECT text, because 138 is the
# diff baseline)
for pat in ("PINNED &middot; EDITION %s" % PARENT_ED,
            "edition %s &middot; the three-day wall" % PARENT_ED,
            "edition %s &middot; 2026-11-29" % PARENT_ED):
    assert pat not in html, "stale povContent identity: %s" % pat
assert ("edition %s" % ED) in html

led = G.stamp_ledger_identity(led, TODAY, int(ED))
html = G.write_ledger(html, led)
G.assert_ledger_identity(html, TODAY, int(ED))
html = X.normalize_closing_tags(html)

out = os.path.join(HERE, "lens_139.html")
open(out, "w", encoding="utf-8").write(html)
print("wrote %s (%d bytes)" % (out, len(html)))
print("new patch rows: %d | events shown: %d | patch shown: %d | runs: %d"
      % (n_new, n_events, len(shown), st["runs"]))
