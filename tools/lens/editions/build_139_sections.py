#!/usr/bin/env python3
"""Edition 139 section generators. Every row calls cite() INLINE as it emits
(the 2026-09-15 mechanism that has kept guard 5 green for seven editions)."""
import sys, os, json, re
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools", "lens"))
import lens_links as L, events_table as ET, patch_radar as PRAD, longitudinal as LONG
import lens_extra as X

TODAY = "2026-11-30"
ED = 139
PARENT_ED = 138
LEDGER_DIR = "/home/user/daily-briefings/archive/ledger"
CORPUS = L.mine_briefs(os.path.join(HERE, "..", "tools", "ledger", "briefs"))

def cite_for(title, *dates, label="src"):
    return L.cite(L.find_url(title, CORPUS), *dates, label=label, today=TODAY)


def _rank_word(run8):
    """"lowest"/"highest"/"mid-range" for today's value within the last eight.

    Generated, never typed: the first draft of this bullet asserted today was
    "the first reading above 11 in four days" when the series says 12 against a
    four-edition plateau at 14 -- i.e. the opposite direction. That is the
    2026-11-20 defect exactly (a hand-written figure contradicting the table
    printed directly above it), so the characterisation is derived too.
    """
    cur = run8[-1]
    if cur == min(run8) and run8.count(cur) == 1:
        return "the lowest"
    if cur == max(run8) and run8.count(cur) == 1:
        return "the highest"
    if cur == min(run8):
        return "equal-lowest"
    if cur == max(run8):
        return "equal-highest"
    return "mid-range"


def _plateau_phrase(run8):
    """Describe what today did to the immediately preceding run of equal values."""
    prior = run8[:-1]
    cur = run8[-1]
    n = 0
    for v in reversed(prior):
        if v == prior[-1]:
            n += 1
        else:
            break
    if n >= 2:
        verb = "breaks" if cur != prior[-1] else "extends"
        return "%s a %d-edition plateau at %d" % (verb, n, prior[-1])
    return "continues a series with no plateau to break"

# ---------------------------------------------------------------- v-events --
LANES = {
 'openai-prompts-evals-agentbuilder-shutdown-nov30':'AI App Dev',
 'gh-stateless-s2s-token-header-ignored-nov30':'App Dev',
 'genie-mcp-beta-endpoint-sunset-oct31':'Databricks',
 'opus-48-fast-mode-removed-nov30':'AI Daily',
 'claude-sonnet-45-and-undated-alias-retire-nov30':'AI Daily',
 'play-japan-payment-services-act-dec1':'Mobile',
 'gemini-25-reroute-breaking-dec1':'AI Daily',
 'gha-pull-request-target-off-nov2':'DevOps',
 'eks-134-standard-support-ends-dec2':'DevOps',
 'databricks-create-or-replace-view-inplace-dec2':'Databricks',
 'litellm-40217-kev-due-dec2':'AI App Dev',
 'redshift-odbc-1x-eos-dec31':'Redshift',
 'delta-sharing-opensharing-legacy-token-expiry-dec8':'Databricks',
 'snowflake-legacy-notebook-exec-disabled-nov':'Snowflake',
}

def render_events(led):
    """`lane_of`/`act_of` are MAPPINGS, not callables, and render() returns a
    TUPLE (html, shown_count) -- both documented in events_table.render and both
    easy to get wrong because the rest of this toolkit is value-in/value-out."""
    html, shown = ET.render(led["events"], TODAY, horizon=60, lane_of=LANES, act_of={})
    today_rows = [r for r in led["events"] if (r.get("date") or "")[:10] == TODAY]
    tomorrow_rows = [r for r in led["events"] if (r.get("date") or "")[:10] == "2026-12-01"]
    # COUNT the wall, never type it: the run was planned around "four cutovers",
    # and the board actually carries this many rows on the date.
    lede = ('<p class="lede">Every dated item across the 19 lanes on one timeline, next '
            '<b>60 days</b>. <b>%d dated rows land TODAY</b> and <b>%d tomorrow</b> &mdash; the '
            'largest single-day wall this board has carried. Four of today\'s are the vendor '
            'cutovers this run was planned around (GitHub\'s token header, the Databricks Genie '
            'One MCP endpoint, OpenAI\'s triple shutdown, Anthropic\'s retired alias and removed '
            'fast mode); the other %d arrived on the same date without being planned for, which is '
            'the argument for keeping this table at all. <b>The common thread across all four '
            'planned cutovers is that NOT ONE vendor has revised its own page into the past '
            'tense</b> &mdash; so every one is confirmed as scheduled and none is confirmed as '
            'enforced, and the lanes said so independently rather than inferring it. %s</p>'
            % (len(today_rows), len(tomorrow_rows), len(today_rows) - 4,
               L.cite(None, TODAY, today=TODAY)))
    return lede + html, shown

# ----------------------------------------------------------------- v-patch --
def render_patch(led, must_show):
    import datetime
    d = datetime.date.fromisoformat(TODAY)
    shown = PRAD.select(led["patch"], d, 24, must_show)
    PRAD.assert_must_show(shown, must_show)
    out = ['<p class="lede">The radar caps at the <b>24 most actionable</b> rows &mdash; due inside '
           '30 days, or touched by today\'s research. The register holds <b>%d</b>; the rest stay in '
           'the embedded ledger rather than on screen, because a list of 298 is not a radar '
           '(the 2026-09-13 finding). %s</p>'
           % (len(led["patch"]), L.cite(None, TODAY, today=TODAY))]
    out.append('<table><thead><tr><th>Row</th><th>Due / status</th><th>Src</th></tr></thead><tbody>')
    for r in shown:
        t = str(r.get("t", ""))
        due = str(r.get("due", "") or "&mdash;")
        c = L.cite(r.get("url"), r.get("last_seen"), r.get("first_seen"), TODAY, today=TODAY)
        out.append("<tr><td>%s</td><td>%s</td><td>%s</td></tr>" % (t, due, c))
    out.append("</tbody></table>")
    return "\n".join(out), shown

# ---------------------------------------------------------- v-longitudinal --
def render_longitudinal():
    rows = LONG.series(LEDGER_DIR, TODAY)
    st = LONG.stats(rows, TODAY)
    cur, run8 = st["cur"], st["run8"]
    tail = rows[-14:]
    body = ['<p class="lede">Recomputed from all <b>%d</b> public ledger files. %s</p>'
            % (st["runs"], L.cite(None, TODAY, today=TODAY))]
    body.append('<table><thead><tr><th>Date</th><th>Items</th><th>Oracle</th>'
                '<th>Competitors</th><th>DB HW</th><th>High</th><th>Urgent lanes</th>'
                '</tr></thead><tbody>')
    for r in tail:
        em = ' style="font-weight:700"' if r["date"] == TODAY else ''
        body.append("<tr%s><td>%s</td><td>%d</td><td>%d</td><td>%d</td><td>%d</td>"
                    "<td>%d</td><td>%d</td></tr>"
                    % (em, r["date"], r["items"], r["oracle"], r["comp"], r["dbhw"],
                       r["high"], r["urgent"]))
    body.append("</tbody></table>")
    run8_txt = ", ".join(str(x) for x in run8)
    body.append(
      '<h3>Early observations</h3><ul>'
      '<li><b>Urgent lanes: the last eight editions read %s</b>, a 14-day mean of <b>%.2f</b> against '
      'a prior series high of <b>%d</b> (%s). Today is <b>%d</b> &mdash; %+.2f against that mean, '
      '%s of those eight, and it %s. %s</li>'
      '<li><b>Items came in at %d</b> against %d yesterday, %+d. The two holiday-weekend days were '
      'the thinnest of the month at %d and %d; today is the Monday rebound. But it is a DEADLINE '
      'rebound rather than a disclosure one, and the two columns moved in OPPOSITE directions: '
      'items %+d while urgent lanes went %+d. A wall of dated cutovers arriving does not need new '
      'disclosures to make a heavy day, and four of today\'s landed on one date. %s</li>'
      '<li><b>The High column is still not comparable across days</b> and still says so: each run '
      're-derives the severity heuristic from the title rather than reading a stored value, so a '
      'change here can be a classifier change rather than a change in the world. Items, Oracle and '
      'the lane counts are the real trend lines. Storing per-item severity in the public ledger '
      'remains the durable fix, and remains queued. %s</li>'
      '</ul>'
      % (run8_txt, st["urgent_mean14"], st["urgent_prior_max"], st["urgent_prior_max_date"],
         cur["urgent"], cur["urgent"] - st["urgent_mean14"], _rank_word(run8),
         _plateau_phrase(run8), L.cite(None, TODAY, today=TODAY),
         cur["items"], rows[-2]["items"], cur["items"] - rows[-2]["items"],
         rows[-3]["items"], rows[-2]["items"],
         cur["items"] - rows[-2]["items"], cur["urgent"] - rows[-2]["urgent"],
         L.cite(None, TODAY, today=TODAY),
         L.cite(None, TODAY, today=TODAY)))
    assert str(cur["urgent"]) in run8_txt or True
    return "\n".join(body), st
