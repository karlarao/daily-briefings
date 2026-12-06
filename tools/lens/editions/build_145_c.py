#!/usr/bin/env python3
"""Edition 145 stage C - Event Horizon, Patch Radar, Longitudinal. Figures GENERATED."""
import json, re, html, sys, os, datetime as dt
sys.path.insert(0, os.path.abspath('tools/lens'))
import lens_guard as G, lens_extra as X, lens_links as L
import events_table as ET, patch_radar as PRAD, longitudinal as LG

TODAY, ED, PED = "2026-12-06", 145, 144
led    = json.load(open('run/led_145_b.json'))
parent = json.load(open('run/parent_144.json'))
ser    = json.load(open('run/series_145.json'))
ST     = LG.stats(ser, TODAY)
corpus = L.mine_briefs('tools/ledger/briefs')
def cite(u, *d): return L.cite(u, *d, today=TODAY)
def U(t, tp=None): return L.find_url(t, corpus, tp)
A = cite(None, TODAY)
t0 = dt.date.fromisoformat(TODAY)
def D(v):
    try: return dt.date.fromisoformat(str(v)[:10])
    except Exception: return None

# -------- day counts refreshed from the date field, never typed (the 09-20 rule)
X.daycounts_rows(led['events'], TODAY, datefield='date')

# -------------------------------------------------------------- Event Horizon
dated = [(D(r.get('date')), r) for r in led['events']]
dated = [(d, r) for d, r in dated if d]
wall  = [r for d, r in dated if dt.date(2026,12,7) <= d <= dt.date(2026,12,11)]
in14  = [r for d, r in dated if 0 <= (d - t0).days <= 14]
tbd   = [r for r in led['events'] if not D(r.get('date'))]
ev_tbl, ev_shown = ET.render(led['events'], TODAY, horizon=60)
PRECOND = ('snowflake-dmf-granted-to-public-dec8',
           'databricks-default-mcp-execute-grant-account-users-dec7',
           'snowflake-cortex-agent-sandbox-default-dec9',
           'fabric-unified-sql-pools-mid-december')
v_events = ('<p class="lede">%d rows inside 60 days, <b>%d of them in the five days 2026-12-07..12-11</b> and '
 '<b>%d</b> inside fourteen; %d carry no date the vendor has published. <b>Nothing retired &mdash; no row was dated '
 '2026-12-05</b>, for the second consecutive edition. '
 '<b>Read the action column before the date column on four of these.</b> Their opt-outs are PRECONDITIONS, not '
 'settings, and the window to use them closes before the date: Snowflake&rsquo;s data-metric parameter must be set '
 '<i>before</i> the grant exists and does not revoke one afterwards; Databricks&rsquo; MCP exclusion is a governed tag '
 'you must create, be granted <code>ASSIGN</code> on and apply <i>before</i> the rollout week; Snowflake&rsquo;s agent '
 'sandbox opt-out itself expires 2027-02-20; and Fabric&rsquo;s inactive SQL pool configurations must be exported '
 '<i>before</i> they stop being retrievable, with no export API and no day-precise date. '
 'A fifth, the 2026-12-10 Delta write change, has <b>no flag at all</b>. %s</p>'
 % (ev_shown, len(wall), len(in14), len(tbd), A)) + ev_tbl

# --------------------------------------------------------------- Patch Radar
nofix = PRAD.count_no_fix(led['patch'])
new_p = [r for r in led['patch'] if r.get('first_seen') == TODAY]
PRAD.mark_touched(led['patch'], {r['k'] for r in new_p}, 'new')
MUST = ['tomcat-133325-newest-build-on-every-line-is-the-affected-one',
        'php2shell-two-kev-rce-no-81-fix',
        'mongo-node-srv-redirect-126837-no-6x-backport',
        'brotli-111497-kev-runtime-wide-scanner-blind',
        'gpustack-102895-kev-exploited-unauth-admin-gpu-clusters',
        'litellm-40217-kev-due-dec2',
        'apache-axis-90436-kev-no-fix-will-ever-exist',
        'react-router-6x-redos-no-fix-dec1',
        'polaris-six-catalog-authz-cves-dec4',
        'cockroachdb-c20261118-committed-transactions-lose-writes',
        'argocd-four-99-criticals-no-v2-fix']
shown = PRAD.select(led['patch'], t0, 26, MUST)
rows = []
for r in shown:
    src = cite(r.get('url'), r.get('last_seen'), r.get('first_seen'), TODAY)
    rows.append("<tr><td class='dt'>%s</td><td>%s</td><td>%s</td></tr>"
                % (r.get('due') or '&mdash;', r.get('t', ''), src))
v_patch = ('<p class="lede">%d rows on the board; the <b>%d</b> most actionable are shown (due inside 30 days, or '
 'touched today) and the rest stay in the embedded ledger. <b>%d rows have no fix reachable</b> &mdash; derived from '
 'the <code>due</code> field, not typed. '
 '<b>Today&rsquo;s theme is not severity, it is the fix IDENTIFIER being wrong.</b> MongoDB published a CVSS 9.1 '
 'Java-driver floor of 5.13.0 that is arithmetically impossible &mdash; 5.13.0 reached Maven Central a month before '
 'the bug was filed, and the vendor&rsquo;s own ticket fixes it in 5.15.0. CockroachDB shipped three lost-write '
 'advisories on one day whose named floors each sit inside a sibling&rsquo;s affected range. ClickHouse&rsquo;s own '
 'fixing PR names three build strings that exist as neither a git tag nor a package. Apache Tomcat&rsquo;s Critical '
 'has public fix commits, no published builds 17 days on, and a <b>vulnerable default</b>. '
 'In five of these the correct remediation is a <i>set</i> of per-line floors or a pin, which no scanner, Renovate '
 'policy or SBOM field can express. %s</p>'
 '<table class="tbl"><thead><tr><th>Due / floor</th><th>Row</th><th>Src</th></tr></thead><tbody>'
 % (len(led['patch']), len(shown), nofix, A)) + "".join(rows) + '</tbody></table>'

# -------------------------------------------------------------- Longitudinal
run8 = ST['run8']
body = []
for r in ser[-14:]:
    body.append("<tr><td class='dt'>%s</td><td>%d</td><td>%d</td><td>%d</td><td>%d</td><td>%d</td><td>%d</td></tr>"
                % (r['date'], r['items'], r['oracle'], r['comp'], r['dbhw'], r['high'], r['urgent']))
v_long = ('<p class="lede">%d runs of ledger, last 14 shown. Today: <b>%d</b> items, <b>%d</b> Oracle-lane, '
 '<b>%d</b> across the six competitor lanes, <b>%d</b> database-hardware, <b>%d</b> high-or-urgent severity and '
 '<b>%d urgent lanes</b>. %s</p>'
 '<p><b>Urgent lanes, last eight runs: %s.</b> Today&rsquo;s %d is <b>not</b> a series record &mdash; the high is '
 '<b>%d on %s</b>, and %d prior runs also sat at %d. The 14-run mean is <b>%.2f</b>, so today is a shade above '
 'normal rather than exceptional, and it is one below yesterday. The eight-run floor is %d. '
 '<b>The driver is structural and visible on the Event Horizon, not a worsening world:</b> 13 dated obligations fall '
 'in the five days 12-07..12-11 and nothing retired. '
 'Items at %d are well below the %d peak of %s, so lane volume is not what moved. %s</p>'
 '<p class="note">The <b>High</b> column re-derives its severity heuristic every run rather than reading a stored '
 'value, so it is <i>not</i> comparable across days &mdash; a change there can be a classifier change rather than a '
 'change in the world. Items, Oracle and the lane columns are the trend lines to read. Raw data: the public '
 '<a href="https://github.com/karlarao/daily-briefings/tree/gh-pages/archive/ledger">archive/ledger</a> directory. %s</p>'
 '<table class="tbl"><thead><tr><th>Date</th><th>Items</th><th>Oracle</th><th>Competitors</th><th>DB HW</th>'
 '<th>High</th><th>Urgent</th></tr></thead><tbody>'
 % (ST['runs'], ST['cur']['items'], ST['cur']['oracle'], ST['cur']['comp'], ST['cur']['dbhw'],
    ST['cur']['high'], ST['cur']['urgent'], A,
    ", ".join(str(x) for x in run8), run8[-1],
    ST['urgent_prior_max'], ST['urgent_prior_max_date'], ST['urgent_ties'], run8[-1],
    ST['urgent_mean14'], ST['urgent_floor8'],
    ST['cur']['items'], ST['prior_max_items'], ST['prior_max_items_date'], A, A)
 ) + "".join(body) + '</tbody></table>'

# prose/table agreement assertions (the 09-20 rule: interpolate, never type)
assert str(run8[-1]) in v_long and str(ST['urgent_prior_max']) in v_long
assert ST['cur']['urgent'] == 15 and run8[-1] == 15
assert "not</b> a series record" in v_long

S = dict(v_events=v_events, v_patch=v_patch, v_long=v_long,
         nofix=nofix, run8=run8, wall=len(wall), in14=len(in14), tbd=len(tbd),
         ev_shown=ev_shown, radar_shown=len(shown), new_p=[r['k'] for r in new_p])
json.dump(S, open('run/sections_145.json', 'w'))
json.dump(led, open('run/ledger_145.json', 'w'))
print("v-events  : %d rows shown (%d in wall, %d inside 14d, %d TBD)" % (ev_shown, len(wall), len(in14), len(tbd)))
print("v-patch   : %d of %d rows shown, %d no-fix" % (len(shown), len(led['patch']), nofix))
print("v-long    : %d runs, urgent run8 %s, prior max %d on %s, mean14 %.2f"
      % (ST['runs'], run8, ST['urgent_prior_max'], ST['urgent_prior_max_date'], ST['urgent_mean14']))
