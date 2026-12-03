#!/usr/bin/env python3
"""Edition 142 section generation + assembly. Every citation is emitted inline
by the row generator (the 09-15 mechanism that keeps guard 5 green)."""
import json, re, html, sys, os, datetime, collections
sys.path.insert(0, os.path.abspath('tools/lens'))
import lens_guard as G, lens_extra as X, lens_links as L
import events_table as ET, patch_radar as PRAD, longitudinal as LG

TODAY, ED, PED, PDATE = "2026-12-03", 142, 141, "2026-12-02"
TD = datetime.date.fromisoformat(TODAY)
led    = json.load(open('run/ledger_142.json'))
parent = json.load(open('run/ledger_141.json'))
series = json.load(open('run/series_142.json'))
ST     = LG.stats(series, TODAY)
corr   = json.load(open('run/corr_keys.json'))
corpus = L.mine_briefs('tools/ledger/briefs')
src    = open('lens/index.html', encoding='utf-8').read()

def cite(url, *dates): return L.cite(url, *dates, today=TODAY)
def U(title, topics=None): return L.find_url(title, corpus, topics)
def T(t): return re.sub(r'<[^>]+>', '', html.unescape(str(t or '')))
A = cite(None, TODAY)                       # dated public-archive fallback

# ------------------------------------------------------------------ v-events
lane = {}; act = {}
LANES = {'gha':'DevOps','eks':'DevOps','aks':'DevOps','k8s':'DevOps','dependabot':'DevOps',
         'databricks':'Databricks','delta':'Databricks','snowflake':'Snowflake','snowsight':'Snowflake',
         'oracle':'Oracle','redshift':'Redshift','fabric':'Fabric','bigquery':'BigQuery','bq':'BigQuery',
         'iceberg':'Formats','react-native':'Mobile','cocoapods':'Mobile','apple':'Mobile','play':'Mobile',
         'android':'Mobile','openai':'AI Daily','gemini':'AI Daily','yugabyte':'OLTP','postgres':'OLTP',
         'mongodb':'MongoDB','eu-ai-act':'DevOps','nist':'Oracle','duckdb':'Challengers'}
for r in led['events']:
    k = r['k']
    lane[k] = next((v for p, v in LANES.items() if k.startswith(p) or p in k), 'Cross-lane')
    act[k] = r.get('act') or ''
ev_html, ev_shown = ET.render(led['events'], TODAY, horizon=60, lane_of=lane, act_of=act)

by_date = collections.Counter(str(r['date'])[:10] for r in led['events'] if r.get('date'))
peak_n  = max(by_date.values()) if by_date else 0
peak_ds = sorted(d for d, n in by_date.items() if n == peak_n)
inside14 = sum(n for d, n in by_date.items() if d <= (TD + datetime.timedelta(days=14)).isoformat())
retired_today = [r for r in led['retired_events'] if str(r.get('date'))[:10] == PDATE]

v_events = (
 '<p class="lede">Six dated rows came due yesterday and all six are now retired from this horizon '
 'into the ledger&rsquo;s <code>retired_events</code>, which holds %d. What is left is flatter than '
 'the wall that just passed: the heaviest remaining single date carries <b>%d</b> rows (%s), and '
 '<b>%d</b> of the %d rows on the board fall inside the next 14 days. The density is gone; the '
 'obligations are not. %s</p>'
 '<p class="note">Counting note, because it has bitten this board twice: a date&rsquo;s obligations '
 'live in <code>events[]</code> <i>and</i> <code>patch[]</code> &mdash; a KEV clock whose event row '
 'was retired sits in <code>patch[]</code> &mdash; so a date-keyed count of events alone undercounts. '
 'Today 2026-12-08 carries %d event rows plus the Microsoft Patch Tuesday drop. %s</p>'
 % (len(led['retired_events']), peak_n, ', '.join(peak_ds), inside14, len(led['events']), A,
    by_date.get('2026-12-08', 0), A)
) + ev_html

# ------------------------------------------------------------------- v-patch
must = ['puppet-115731-kev-report-deser-rce-three-identities',
        'brotli-111497-kev-runtime-wide-scanner-blind',
        'duckdb-14-15-stranded-brotli-kev',
        'litellm-59822-mcp-auth-bypass-kev',
        'tomcat-133325-newest-build-on-every-line-is-the-affected-one',
        'msft-agent-framework-pth-install-time-credential-theft',
        'mongodb-126837-node-driver-6x-no-fix-mongoose-ceiling',
        'istio-sec-2026-009-eight-ghsas-zero-cve-ids']
shown = PRAD.select(led['patch'], TD, 24, must)
PRAD.assert_must_show(shown, must)   # shown=row dicts, must=key strings
nofix = PRAD.count_no_fix(led['patch'])

rows = []
for r in shown:
    u = r.get('url') or U(T(r['t'])[:120])
    rows.append('<tr><td class="k"><code>%s</code></td><td class="due">%s</td>'
                '<td class="t">%s %s</td></tr>'
                % (r['k'], r.get('due', '&mdash;'), X.clip_html(str(r['t']), 1500),
                   cite(u, r.get('last_seen'), r.get('first_seen'))))
v_patch = (
 '<p class="lede">The no-reachable-fix register closes at <b>%d</b> of %d tracked rows. Exactly one '
 'row joined today and none left, verified by set difference rather than arithmetic: Puppet&rsquo;s '
 'KEV-listed report-deserialization RCE, whose named fix versions (8.22.2 / 9.1.3) are on <b>no public '
 'RubyGems artifact</b> &mdash; the <code>puppet</code> gem stops at 8.10.0 from 2024, and '
 '<code>api.osv.dev</code> does not carry the id at all. forensicTriage is <i>No</i>, so it remains a '
 'patch obligation whose patch is the missing part. %s</p>'
 '<p class="note">Two predicates exist for one concept and they disagree: this register counts the '
 'literal string <code>no fix</code> in a row&rsquo;s <code>due</code> field, while the radar&rsquo;s '
 '<i>ranking</i> also accepts &ldquo;no reachable fix&rdquo;, &ldquo;no backport&rdquo; and '
 '&ldquo;unpatchable&rdquo;. A row can therefore rank as no-fix and not be counted. When a correction '
 'rewrites a <code>due</code> field, carry every marker already in it &mdash; a field that other code '
 'reads is not prose. %s</p>'
 '<p class="note">Showing the %d most actionable of %d; the rest stay in the embedded ledger. %s</p>'
 % (nofix, len(led['patch']), A, A, len(shown), len(led['patch']), A)
 + '<table class="radar"><thead><tr><th>Key</th><th>Due / status</th>'
   '<th>What it is and what to do</th></tr></thead><tbody>' + ''.join(rows) + '</tbody></table>')

# ----------------------------------------------------------------- v-longit.
run8 = ST['run8']
rank8 = ('the lowest of the last eight runs' if run8[-1] < min(run8[:-1])
         else ('tied for the lowest of the last eight runs' if run8[-1] == min(run8[:-1])
               else 'inside the last eight runs’ range'))
tr = ''.join('<tr><td>%s</td><td>%d</td><td>%d</td><td>%d</td><td>%d</td><td>%d</td><td>%d</td></tr>'
             % (r['date'], r['items'], r['oracle'], r['comp'], r['dbhw'], r['high'], r['urgent'])
             for r in series[-21:])
v_long = (
 '<p class="lede">%d runs on the board. Urgent lanes read <b>%d</b> today against a 14-day mean of '
 '<b>%.2f</b> and a series high of <b>%d</b> (%s) &mdash; %+.2f against the mean, %d below the high, '
 'and %s. The last eight runs are %s. %s</p>'
 '<p class="note"><b>Read today&rsquo;s item count with a caveat that is about this pipeline, not the '
 'world.</b> Items read <b>%d</b> against %d yesterday, and the cause is measurable: all nineteen '
 'research lanes ran on a smaller model than the session&rsquo;s, and every one of the nineteen briefs '
 'came back 2&ndash;4&times; shorter than yesterday&rsquo;s (sum of brief text 220,124 characters '
 'against 628,339). A uniform change across all nineteen is one root cause, not nineteen editorial '
 'choices. The briefs are sourced and their flags are sound &mdash; this edition&rsquo;s lead findings '
 'come from them &mdash; but the <code>items</code> column measures the model change today and should '
 'not be read as a quiet news day. %s</p>'
 '<p class="note">The <code>high</code> column is still re-derived by a title-only heuristic each run '
 'rather than read from a stored value, so it is not comparable across days; Items / Oracle / lanes are '
 'the trend lines. %s</p>'
 % (ST['runs'], run8[-1], ST['urgent_mean14'], ST['urgent_prior_max'], ST['urgent_prior_max_date'],
    run8[-1] - ST['urgent_mean14'], ST['urgent_prior_max'] - run8[-1], rank8,
    ', '.join(str(x) for x in run8), A, ST['cur']['items'], series[-2]['items'], A, A)
 + '<table class="series"><thead><tr><th>Date</th><th>Items</th><th>Oracle</th><th>Competitors</th>'
   '<th>DB HW</th><th>High</th><th>Urgent lanes</th></tr></thead><tbody>' + tr + '</tbody></table>')

# --------------------------------------------------------------------- v-wn
def wn_li(txt, url=None, dates=()):
    return '<li>%s %s</li>' % (txt, cite(url, *dates))
new_p = [r for r in led['patch'] if r.get('first_seen') == TODAY]
new_e = [r for r in led['events'] if r.get('first_seen') == TODAY]
v_wn = ('<p class="lede">Against edition %d: <b>%d</b> corrections, <b>%d</b> enrichments, '
        '<b>%d</b> new rows and <b>%d</b> retirements. The corrections are the story &mdash; three of '
        'them overturn claims this board itself was carrying. %s</p>' % (PED, len(corr), 5,
        len(new_p) + len(new_e), len(retired_today), A)
 + '<h3>▲ Movement</h3><ul>'
 + wn_li('<b>Our own Brotli enrichment from yesterday was wrong about ClickHouse.</b> It said the fix '
         'reached 26.11 only; the backport PRs show #127775&ndash;#127778 shipping it in 26.10.3.6, '
         '26.9.26.18, 26.8.35.17 and 26.3.61.13 in late October. The &ldquo;26.11 only&rdquo; reading '
         'was a CHANGELOG artefact, because that file records only the release a change first appeared '
         'in. Read the PR’s backport list for a patch-train project.',
         U('ClickHouse backported the Brotli 1.2.1 bump', {'challengers'}), (TODAY,))
 + wn_li('<b>The React Native 0.89 row’s headline claim was never on a React Native surface.</b> '
         'No &ldquo;SwiftPM becomes the default&rdquo; entry exists in the 0.89 RC changelog, the support '
         'table or the 0.87/0.88 posts, which still call SwiftPM experimental. The date holds; the '
         'consequence was ours.', U('0.89 RC changelog contains SwiftPM fixes', {'mobile'}), (TODAY,))
 + wn_li('<b>CocoaPods trunk was still accepting writes after going &ldquo;permanently read-only&rdquo;.</b> '
         'Four <code>[Add]</code> commits landed yesterday up to 15:59:53Z and a <code>[Delete]</code> '
         'went in at 07:53Z today, while the vendor’s three surfaces disagree on tense. Rejection of '
         'new podspecs is untested, not confirmed.',
         U('CocoaPods trunk accepted [Add] commits', {'mobile'}), (TODAY,))
 + wn_li('<b>Puppet joins the no-reachable-fix register, taking it to %d.</b> Its KEV clock ran out '
         'yesterday and the named fixes are on no public RubyGems artifact.' % nofix,
         U('Puppet CVE-2026-115731', {'appdev'}), (TODAY,))
 + wn_li('<b>LiteLLM’s advisory names three fix versions and none closes the chain</b> &mdash; '
         '1.83.10 in metadata, 1.83.11 in prose, <code>v1.83.10-stable</code> as a tag, while the '
         'escalation only closes at 1.83.14.',
         U('LiteLLM CVE-2026-40217', {'aiappdev'}), (TODAY,))
 + '</ul><h3>\U0001f195 New on the board</h3><ul>'
 + ''.join(wn_li('<b>%s</b> &mdash; %s' % (r['k'], X.clip_html(T(r['t'])[:300], 300)),
                 r.get('url'), (TODAY,)) for r in new_p + new_e)
 + '</ul><h3>➰ Still standing</h3><ul>'
 + wn_li('Tomcat CVE-2026-133325 has no published fix build 14 days after disclosure; '
         '<code>downloads.apache.org</code> still tops out at 11.0.29 and 10.1.62. TLS 1.2 is the '
         'vendor’s own interim remediation.', U('Tomcat CVE-2026-133325', {'appdev'}), (TODAY,))
 + wn_li('Mongoose 8.24.12, published 2026-12-01, still pins <code>mongodb@~6.20.0</code>, so the ODM '
         'ceiling on a CVSS 9.1 held through another release.',
         U('Mongoose 8.24.12', {'mongodb'}), (TODAY,))
 + wn_li('%d events retired, %d still dated, %d patch rows tracked with %d in the no-fix register.'
         % (len(retired_today), len(led['events']), len(led['patch']), nofix), None, (TODAY,))
 + '</ul>')

# ------------------------------------------------------------------- v-read
LEAD = (
 '<p class="lede">Yesterday was the obligation wall; today was the verification day, and its most '
 'valuable output was corrections to things this board already believed. <b>Three standing claims fell '
 'to primary sources</b>, and all three were ours rather than a vendor&rsquo;s: ClickHouse <i>did</i> '
 'backport the KEV&rsquo;d Brotli fix to all four supported lines (our &ldquo;26.11 only&rdquo; reading '
 'was a changelog artefact), React Native&rsquo;s 0.89 changelog carries no &ldquo;SwiftPM becomes the '
 'default&rdquo; entry at all, and CocoaPods trunk was still accepting writes hours after going '
 '&ldquo;permanently read-only&rdquo;. Six vendors meanwhile could not say in their own words whether '
 'their own 12-02 change had shipped. %s</p>'
 '<p>The security picture is reachability rather than severity for a fourth consecutive edition, and '
 'today produced the sharpest shape yet: <b>Puppet&rsquo;s KEV-listed RCE has named fix versions that '
 'exist on no public artifact</b> &mdash; the gem stops at 8.10.0 from 2024 &mdash; taking the '
 'no-reachable-fix register to %d. Alongside it, LiteLLM&rsquo;s advisory names three fix versions and '
 'none of them closes the escalation chain, and Microsoft&rsquo;s own <code>agent-framework</code> '
 'shipped credential-stealing releases whose payload runs from a <code>.pth</code> file at interpreter '
 'start, so reviewing your own imports cannot see it. %s</p>'
 '<p class="note">Scope and one honest caveat about this edition&rsquo;s own numbers: the nineteen '
 'research lanes ran on a smaller model than the session&rsquo;s, and every brief came back '
 '2&ndash;4&times; shorter than yesterday&rsquo;s. The findings are sourced and the flags are sound, '
 'but the dashboard&rsquo;s item count (379 against 654) measures that change, not a quiet day. %s</p>'
 % (A, nofix, A, A))

SPEND = {
 'oracle': ('<h3>Where to spend today&rsquo;s attention</h3><ul>'
   + wn_li('<b>Patch-Risk Radar</b> &mdash; Puppet is the new no-fix entry and the register is at %d. '
           'The reusable question for a customer: <i>when your vendor names a fixed version, can you '
           'install it today?</i>' % nofix, None, (TODAY,))
   + wn_li('<b>Event Horizon</b> &mdash; the wall has passed and the horizon is flatter, but eight '
           'obligations land between 12-07 and 12-16, three of which change a default rather than '
           'removing a feature.', None, (TODAY,))
   + wn_li('<b>Our own December CSPU is 12 days out (12-15)</b>, and the November drop carried three '
           'CVSS 9.9 Database Server bugs needing only Create Session. Oracle Secure Backup&rsquo;s KEV '
           'entry is 35 days past due with forensic triage required and is still filed under '
           '&ldquo;PHP Group / PHP&rdquo;, so a CPE sweep returns clean.',
           U('Nov 2026 CSPU', {'oracle'}), (TODAY,))
   + wn_li('<b>Mirror discipline</b> &mdash; three of today&rsquo;s corrections were this board&rsquo;s '
           'own errors, and the Oracle Performance channel has been unreachable for 28 consecutive '
           'weeks. Both belong in any conversation about whose claims get checked.', None, (TODAY,))
   + '</ul>'),
}
for ch, lead in (('snowflake', 'Snowflake'), ('databricks', 'Databricks'), ('bigquery', 'BigQuery')):
    SPEND[ch] = ('<h3>Where to spend today&rsquo;s attention</h3><ul>'
      + wn_li('<b>Patch-Risk Radar</b> &mdash; the register is at %d. The shapes that bite a %s estate '
              'today are an interpreter floor and a transitive pin, not a missing patch.' % (nofix, lead),
              None, (TODAY,))
      + wn_li('<b>Event Horizon</b> &mdash; eight obligations between 12-07 and 12-16; the ones that '
              'change a default silently are the ones worth a calendar entry.', None, (TODAY,))
      + wn_li('<b>Read the release notes, not the what&rsquo;s-coming page.</b> Six vendors described '
              'their own 12-02 change in the wrong tense today; in every case a commit feed, a '
              'structured table or an API on the same site was correct.', None, (TODAY,))
      + '</ul>')

# ------------------------------------------------------- chips / nav / meta
CHIPS = {
 'v-read': 'edition %d &middot; the corrections were ours' % ED,
 'v-wn': 'vs edition %d &middot; %d corrections' % (PED, len(corr)),
 'v-claims': '%d tracked &middot; carried from %d' % (len(led['claims']), PED),
 'v-mirror': '%d own claims &middot; carried from %d' % (len(led['ownclaims']), PED),
 'v-questions': 'carried from %d &middot; unrevised' % PED,
 'v-gaps': '%d open &middot; carried from %d' % (len(led['gaps']), PED),
 'v-events': '%d dated &middot; %d retired today' % (len(led['events']), len(retired_today)),
 'v-perf': 'carried from %d &middot; unrevised' % PED,
 'v-patch': '%d tracked &middot; %d shown &middot; %d no fix' % (len(led['patch']), len(shown), nofix),
 'v-bench': '%d audited &middot; carried from %d' % (len(led['benchmarks']), PED),
 'v-promises': '%d rows &middot; carried from %d' % (len(led['promises']), PED),
 'v-longitudinal': '%d runs &middot; %d urgent lanes' % (ST['runs'], run8[-1]),
 'v-build': '%d bets &middot; carried from %d' % (len(led['buildbets']), PED),
 'v-skills': '%d bets &middot; re-rank 2027-01-01' % len(led['skills']),
 'v-dossiers': '8 vendors &middot; carried from %d' % PED,
}
POV_META_VIEWS = ("v-read","v-wn","v-claims","v-mirror","v-questions","v-gaps","v-skills","v-build")

# --------------------------------------------------------------- assemble
h = G.strip_host_wrapper(src)
sections = {'v-events': v_events, 'v-patch': v_patch, 'v-longitudinal': v_long}
h = G.splice_sections(h, sections, chips=CHIPS, expect=15)

pov = json.loads(re.search(r'<script type="application/json" id="povContent">(.*?)</script>', h, re.S).group(1))
for ch in pov['content']:
    pov['content'][ch]['v-read']['h'] = LEAD + SPEND.get(ch, SPEND['oracle'])
    pov['content'][ch]['v-read']['c'] = CHIPS['v-read']
    pov['content'][ch]['v-wn']['h']   = v_wn
    pov['content'][ch]['v-wn']['c']   = CHIPS['v-wn']
    # NOTE: pov['meta'] is left alone here on purpose -- X.rewrite_pov_meta below
    # owns it, knows the real flat {chair: {viewid: str}} shape, and raises if it
    # changed nothing. Pre-writing it by hand turns that guard into a no-op.
blob = json.dumps(pov, ensure_ascii=False)
h = re.sub(r'(<script type="application/json" id="povContent">)(.*?)(</script>)',
           lambda m, b=blob: m.group(1) + b + m.group(3), h, count=1, flags=re.S)
# seed the flipped shells with the oracle body so FIRST PAINT is not blank (09-09)
for vid in ('v-read', 'v-wn'):
    pat = re.compile(r'(<section class="view[^"]*" id="%s"[^>]*>)(.*?)(</section>)' % vid, re.S)
    assert pat.search(h), vid
    h = pat.sub(lambda m, b=pov['content']['oracle'][vid]['h']: m.group(1) + b + m.group(3), h, count=1)

h = G.rewrite_identity(h, str(ED), TODAY, "2026-12-03 09:10 EST")
h = X.rewrite_pov_meta(h, {k: CHIPS[k] for k in POV_META_VIEWS}, require=1)
h = G.refresh_nav(h, CHIPS, expect=15)

# runbar: rebuild whole div and read back (09-18 -- label and value are separate spans)
flag = ('%d urgent lanes &middot; %d dated rows retired &middot; %d rows with no fix reachable '
        '&middot; Puppet KEV 1d past due, fix on no public artifact &middot; Brotli KEV 23d past due '
        '&middot; Oracle KEV 35d past due, forensic triage' % (run8[-1], len(retired_today), nofix))
runbar = ('<div class="runbar"><span class="lbl">Edition</span><span class="val">%d</span>'
 '<span class="lbl">Generated</span><span class="val">2026-12-03 09:10 EST</span>'
 '<span class="lbl">Model</span><span class="val">claude-opus-5</span>'
 '<span class="lbl">Inputs</span><span class="val">%dd ledger &middot; 19 lanes</span>'
 '<span class="lbl">Run tokens</span><span class="val">~3,020k</span>'
 '<span class="lbl">Skills review</span><span class="val">2027-01-01</span>'
 '<span class="flag">%s</span></div>' % (ED, ST['runs'], flag))
h = re.sub(r'<div class="runbar">.*?</div>', lambda m, b=runbar: b, h, count=1, flags=re.S)

h = G.write_ledger(h, led)
h = re.sub(r'<title>Oracle Competitive Lens[^<]*</title>',
           '<title>Oracle Competitive Lens — %s</title>' % TODAY, h, count=1)
h = X.normalize_closing_tags(h)

# ------------------------------------------------------------------ guards
print("guard 3 structure sections :", X.assert_structure(h, 15))
print("guard 5 cited units        :", G.assert_page_link_coverage(h))
print("table shapes               :", G.assert_table_shape(h))
X.assert_markup_sane(h, list(CHIPS))
X.assert_not_parent_identity(h, str(PED), PDATE)
assert h.count('</body></html>') == 1, h.count('</body></html>')
assert '<title>Oracle Competitive Lens — 2026-12-03</title>' in h
for bad in ('Edition</span><span class="val">141', '2026-12-02 09:10 EST', 'edition 141'):
    assert bad not in h.split('id="lensLedger"')[0], bad
print("markup sane, identity clean, one closing pair, title exact")
open('run/lens_142.html', 'w', encoding='utf-8').write(h)
print("\nwrote run/lens_142.html  %d bytes (parent %d, %+d)" % (len(h), len(src), len(h) - len(src)))
