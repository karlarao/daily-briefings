#!/usr/bin/env python3
"""Edition 144 section generation + assembly. cite() is called inline by each row
generator (the 09-15 mechanism that keeps guard 5 green)."""
import json, re, html, sys, os, datetime, collections
sys.path.insert(0, os.path.abspath('tools/lens'))
import lens_guard as G, lens_extra as X, lens_links as L
import events_table as ET, patch_radar as PRAD, longitudinal as LG

TODAY, ED, PED, PDATE = "2026-12-05", 144, 143, "2026-12-04"
TD = datetime.date.fromisoformat(TODAY)
led    = json.load(open('run/ledger_144.json'))
parent = json.load(open('run/parent_143.json'))
series = json.load(open('run/series_144.json'))
ST     = LG.stats(series, TODAY)
corr   = json.load(open('run/corr_keys.json'))
corpus = L.mine_briefs('tools/ledger/briefs')
src    = open('lens/index.html', encoding='utf-8').read()
print("mined links:", len(corpus))

def cite(url, *dates): return L.cite(url, *dates, today=TODAY)
def U(title, topics=None): return L.find_url(title, corpus, topics)
def T(t): return re.sub(r'<[^>]+>', '', html.unescape(str(t or '')))
A = cite(None, TODAY)

# ------------------------------------------------------------------ v-events
LANES = {'gha':'DevOps','eks':'DevOps','aks':'DevOps','k8s':'DevOps','dependabot':'DevOps','argocd':'DevOps',
         'databricks':'Databricks','delta':'Databricks','snowflake':'Snowflake','snowsight':'Snowflake',
         'oracle':'Oracle','redshift':'Redshift','fabric':'Fabric','bigquery':'BigQuery','bq':'BigQuery',
         'iceberg':'Formats','parquet':'Formats','react-native':'Mobile','cocoapods':'Mobile','apple':'Mobile',
         'play':'Mobile','android':'Mobile','openai':'AI Daily','gemini':'AI Daily','nextjs':'Frontend',
         'yugabyte':'OLTP','postgres':'OLTP','node':'App Dev','mongodb':'MongoDB','duckdb':'Challengers',
         'azure':'App Dev','nist':'Oracle','eu-ai-act':'DevOps'}
lane = {}; act = {}
for r in led['events']:
    k = r['k']
    lane[k] = next((v for p, v in LANES.items() if k.startswith(p) or p in k), 'Cross-lane')
    act[k] = r.get('act') or ''
ev_html, ev_shown = ET.render(led['events'], TODAY, horizon=60, lane_of=lane, act_of=act)

by_date = collections.Counter(str(r['date'])[:10] for r in led['events'] if r.get('date'))
wall = {d: n for d, n in by_date.items() if "2026-12-07" <= d <= "2026-12-11"}
inside14 = sum(n for d, n in by_date.items() if d <= (TD + datetime.timedelta(days=14)).isoformat())
peak_n = max(by_date.values()) if by_date else 0
peak_ds = sorted(d for d, n in by_date.items() if n == peak_n)

v_events = (
 '<p class="lede">The horizon is at its densest since this view was built. <b>%d</b> dated rows fall in the five '
 'days from 2026-12-07 to 2026-12-11 (%s), <b>%d</b> of the %d rows on the board fall inside the next 14 days, and '
 'the heaviest single date carries <b>%d</b> (%s). Three new rows joined today and <b>nothing retired</b> &mdash; no '
 'row was dated 2026-12-04, so the wall ahead has not started shedding. %s</p>'
 '<p class="note">Counting note, unchanged and still load-bearing: a date&rsquo;s obligations live in '
 '<code>events[]</code> <i>and</i> <code>patch[]</code>, so a date-keyed count of events alone undercounts. '
 '2026-12-07 carries %d event rows plus two CISA KEV clocks that sit in <code>patch[]</code> '
 '(Azure API Management and PingIDM), and 2026-12-15 carries %d event rows plus the Next.js security release and the '
 'December Oracle CSPU. %s</p>'
 '<p class="note"><b>Read the &ldquo;what to do with it&rdquo; column before the date column.</b> Four of this '
 'week&rsquo;s rows have opt-outs that are PRECONDITIONS rather than settings &mdash; Databricks&rsquo; MCP grant '
 '(tag it first), Snowflake&rsquo;s data-metric grant (set the parameter before the grant exists), '
 'Snowflake&rsquo;s agent sandbox (the opt-out itself expires 2027-02-20) and Fabric&rsquo;s inactive SQL pool '
 'configs (export them before they stop being retrievable). On each of those, waiting until the date removes the '
 'cheap route. %s</p>'
 % (sum(wall.values()), ', '.join('%s&times;%d' % (d[5:], n) for d, n in sorted(wall.items())),
    inside14, len(led['events']), peak_n, ', '.join(peak_ds), A,
    by_date.get('2026-12-07', 0), by_date.get('2026-12-15', 0), A, A)
) + ev_html

# ------------------------------------------------------------------- v-patch
must = ['azure-apim-139934-kev-rotate-every-secret-dec7',
        'cockroachdb-c20261118-committed-transactions-lose-writes',
        'trino-storage-141540-no-fix-ever-repo-archived-404',
        'nextjs-dec15-eight-highs-with-no-patched-version-yet',
        'litellm-40217-kev-due-dec2',
        'apache-axis-90436-kev-no-fix-will-ever-exist',
        'apache-roller-129448-unauth-deser-xmlrpc-kev',
        'puppet-115731-kev-report-deser-rce-three-identities',
        'tomcat-133325-newest-build-on-every-line-is-the-affected-one',
        'gpustack-102895-kev-exploited-unauth-admin-gpu-clusters',
        'mongodb-126837-node-driver-6x-no-fix-mongoose-ceiling',
        'brotli-111497-kev-runtime-wide-scanner-blind']
shown = PRAD.select(led['patch'], TD, 26, must)
PRAD.assert_must_show(shown, must)
nofix = PRAD.count_no_fix(led['patch'])

rows = []
for r in shown:
    u = r.get('url') or U(T(r['t'])[:120])
    rows.append('<tr><td class="k"><code>%s</code></td><td class="due">%s</td><td class="t">%s %s</td></tr>'
                % (r['k'], r.get('due', '&mdash;'), X.clip_html(str(r['t']), 1500),
                   cite(u, r.get('last_seen'), r.get('first_seen'))))
v_patch = (
 '<p class="lede">The no-reachable-fix register closes at <b>%d</b> of %d tracked rows, up from %d, and the five '
 'keys that joined were verified by set difference rather than arithmetic: <b>three new rows</b> (CockroachDB&rsquo;s '
 'two lost-write advisories, the permanently unpatchable <code>trino-storage</code> connector, and ten unpatched '
 'Next.js vulnerabilities whose fix does not exist yet) and <b>two existing rows that corrections pushed into the '
 'register</b> (LiteLLM, where no fixed build is installable on Python 3.9; MongoDB&rsquo;s Node driver, where four '
 'of five CVEs are fixed only on 7.x). None left. %s</p>'
 '<p class="note"><b>Today the register has at least seven distinct shapes, and &ldquo;upgrade to the fixed '
 'version&rdquo; resolves to an action in none of them.</b> The project will never ship (Apache Axis: one artifact, '
 'from 2006, and the fault arrives in a SOAP <i>fault</i> response to your own outbound call). The repository is '
 'archived and 404s (<code>trino-storage</code>). The fix is licence-gated (Puppet Enterprise; Spring '
 'Security&rsquo;s 6.x and 5.x branches). The fix is announced but unpublished 22 days on (Tomcat&rsquo;s Critical, '
 'with TLS 1.2 as the vendor&rsquo;s own interim remediation). <b>The KEV-named fix is itself short</b> &mdash; '
 'Roller 6.1.6 against the real floor 6.1.8, and GPUStack&rsquo;s 2.2.0 against 2.3.1. No fix exists on your major '
 'at all (MongoDB Node 6.x, react-router 6.x, Argo CD 2.x, CockroachDB v24.1/v24.3). And the fix needs an '
 'interpreter or major-version upgrade that is a project rather than a patch. %s</p>'
 '<p class="note">Showing the %d most actionable of %d; the rest stay in the embedded ledger. %s</p>'
 % (nofix, len(led['patch']), PRAD.count_no_fix(parent['patch']), A, A, len(shown), len(led['patch']), A)
 + '<table class="radar"><thead><tr><th>Key</th><th>Due / status</th>'
   '<th>What it is and what to do</th></tr></thead><tbody>' + ''.join(rows) + '</tbody></table>')

# ----------------------------------------------------------- v-longitudinal
run8 = ST['run8']
rank8 = ('the highest of the last eight runs' if run8[-1] > max(run8[:-1])
         else ('tied for the highest of the last eight runs' if run8[-1] == max(run8[:-1])
               else 'inside the last eight runs’ range'))
tr = ''.join('<tr><td>%s</td><td>%d</td><td>%d</td><td>%d</td><td>%d</td><td>%d</td><td>%d</td></tr>'
             % (r['date'], r['items'], r['oracle'], r['comp'], r['dbhw'], r['high'], r['urgent'])
             for r in series[-21:])
v_long = (
 '<p class="lede">%d runs on the board. Urgent lanes read <b>%d</b> today against a 14-day mean of <b>%.2f</b> '
 '&mdash; %+.2f against the mean, and %s. <b>It is NOT a series record:</b> the high is <b>%d</b> on %s, so today '
 'sits %d below it, and %d prior runs have matched or beaten the 14-day mean. The last eight runs are %s. '
 '<b>Every figure in this paragraph is interpolated from the table below rather than typed</b>, because this view '
 'has twice shipped prose that contradicted the data directly above it. %s</p>'
 '<p class="note">Items read <b>%d</b> against %d yesterday and %d the day before, so the pipeline is behaving '
 'normally and today&rsquo;s urgent count is about the world rather than about the run. What makes it 16 is '
 'structural and visible in the Event Horizon: a five-day wall of vendor cutovers from 12-07 to 12-11, plus a '
 'no-reachable-fix register at %d. Sixteen flags cover <b>14 distinct stories</b> &mdash; GPUStack&rsquo;s KEV entry '
 'is shared by AI Hardware and AI App Dev, and the 12-10 Delta write changes by Databricks and Open Formats. %s</p>'
 '<p class="note">The <code>high</code> column is still re-derived by a title-only heuristic each run rather than '
 'read from a stored value, so it is not comparable across days; Items / Oracle / lanes are the trend lines. %s</p>'
 % (ST['runs'], run8[-1], ST['urgent_mean14'], run8[-1] - ST['urgent_mean14'], rank8,
    ST['urgent_prior_max'], ST['urgent_prior_max_date'], ST['urgent_prior_max'] - run8[-1],
    ST['urgent_ties'], ', '.join(str(x) for x in run8), A,
    ST['cur']['items'], series[-2]['items'], series[-3]['items'], nofix, A, A)
 + '<table class="series"><thead><tr><th>Date</th><th>Items</th><th>Oracle</th><th>Competitors</th>'
   '<th>DB HW</th><th>High</th><th>Urgent lanes</th></tr></thead><tbody>' + tr + '</tbody></table>')

json.dump({"v_events": v_events, "v_patch": v_patch, "v_long": v_long,
           "nofix": nofix, "shown": len(shown), "run8": run8,
           "inside14": inside14, "wall": sum(wall.values())},
          open('run/sections_144.json', 'w'), ensure_ascii=False)
print("v-events %d bytes | v-patch %d | v-longitudinal %d" % (len(v_events), len(v_patch), len(v_long)))
print("no-fix %d | radar shows %d of %d | wall rows %d | inside14 %d" % (nofix, len(shown), len(led['patch']), sum(wall.values()), inside14))
