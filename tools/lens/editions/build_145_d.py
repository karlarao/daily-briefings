#!/usr/bin/env python3
"""Edition 145 - v-wn, v-read (4 chairs), chips/nav/identity, assembly, guards."""
import json, re, html, sys, os
sys.path.insert(0, os.path.abspath('tools/lens'))
import lens_guard as G, lens_extra as X, lens_links as L, longitudinal as LG

TODAY, ED, PED, PDATE = "2026-12-06", 145, 144, "2026-12-05"
GEN = "2026-12-06 09:09 EST"
led    = json.load(open('run/ledger_145.json'))
parent = json.load(open('run/parent_144.json'))
S      = json.load(open('run/sections_145.json'))
ST     = LG.stats(json.load(open('run/series_145.json')), TODAY)
corpus = L.mine_briefs('tools/ledger/briefs')
src    = open('lens/index.html', encoding='utf-8').read()
def cite(u, *d): return L.cite(u, *d, today=TODAY)
def U(t, tp=None): return L.find_url(t, corpus, tp)
A = cite(None, TODAY)
nofix, run8 = S['nofix'], S['run8']
def li(t, url=None, dates=()): return '<li>%s %s</li>' % (t, cite(url, *dates))

CORR_ROWS = ['mongo-node-srv-redirect-126837-no-6x-backport',
             'tomcat-133325-newest-build-on-every-line-is-the-affected-one',
             'brotli-111497-kev-runtime-wide-scanner-blind',
             'php2shell-two-kev-rce-no-81-fix',
             'gpustack-102895-kev-exploited-unauth-admin-gpu-clusters',
             'react-native-089-spm-default-dec7']
NEW_ROWS = ['react-router-6x-redos-no-fix-dec1', 'polaris-six-catalog-authz-cves-dec4',
            'cockroachdb-252-lts-eom-dec17', 'fabric-unified-sql-pools-mid-december']

# --------------------------------------------------------------- Since yesterday
v_wn = ('<p class="lede">Against ed. %d: <b>%d</b> rows corrected, <b>%d</b> new rows, <b>2</b> rows enriched and '
 '<b>0</b> retirements (nothing was dated 2026-12-05). <b>Three of six drafted new rows were dropped on the probe '
 'because the board already carried them</b>, and three drafted corrections were dropped because the board was '
 'already right and the run notes were the stale thing. %s</p>' % (PED, len(CORR_ROWS), len(NEW_ROWS), A)
 + '<h3>▲ Movement</h3><ul>'
 + li('<b>This board repeated a published fix floor that cannot be true, and the error was the vendor&rsquo;s.</b> '
      'The MongoDB row read &ldquo;Java (CVE-2026-129932, fixed 5.13.0)&rdquo;, copied faithfully from the CVE record '
      'and NVD. But <b>5.13.0 reached Maven Central on 2026-09-25, a month before the ticket was opened</b>, and '
      'JAVA-6347 reproduced the bug on 5.14.0-SNAPSHOT and fixed it in <b>5.15.0</b>. Anyone who remediated to the '
      'advertised version is still exposed and believes they are done. The npm floor moved too, 7.8.0 &rarr; '
      '<b>7.9.1</b>, because the lower-scored CVE-2026-129929 is bounded at every version ever published &mdash; so '
      '<b>patching by severity lands you short of the floor</b>.',
      U('MongoDB Java driver 5.15.0 is the real floor', 'mongodb'), (TODAY,))
 + li('<b>Tomcat&rsquo;s vulnerable configuration is the vendor&rsquo;s own default, which this row did not say.</b> '
      '<code>pskProtocol</code> defaults to <code>TLSv1.3</code>, and 11.0.29 deprecated <code>EncryptInterceptor</code> '
      '&ldquo;in favour of&rdquo; the channel TLS-PSK that is broken &mdash; so following the release&rsquo;s own '
      'advice moves you onto the default-vulnerable path. Also corrected: the row said &ldquo;22 days after '
      'disclosure&rdquo;; public disclosure was 2026-11-19, so it is <b>17</b>. The fix builds are still unpublished.',
      U('Tomcat 11.0.30 / 10.1.63 / 9.0.125 are still unpublished', 'appdev'), (TODAY,))
 + li('<b>The brotli evidence was upgraded from the PR list to the submodule pin &mdash; and the PR list turns out to '
      'lie too.</b> Today&rsquo;s lane read <code>contrib/brotli</code> at each ClickHouse tag and confirmed the fix on '
      '<b>both LTS lines</b>. The new finding: PR #127419 names four backport builds and <b>three of them exist as '
      'neither a git tag nor a package</b>, because <code>git describe</code> counts commits after the last tag. '
      '<b>The floor is the release tag, not the PR&rsquo;s &ldquo;Version info&rdquo; line.</b> The real '
      'no-reachable-fix population narrowed to <b>DuckDB 1.5.x</b>, supported to 2027-03-01 with nothing shipped '
      'since 2026-09-28.',
      U('DuckDB supported 1.5 line has no fix for the Brotli KEV', 'challengers'), (TODAY,))
 + li('<b>Oracle has closed the Secure Backup advisory in writing, so no CSPU will carry the fix.</b> Rev 3 on '
      '2026-11-06 replaced the promise of further updates with <b>&ldquo;No further patches are planned&rdquo;</b> '
      '&mdash; the 12-15 CSPU will not pick it up, and the Security Alert patch under the Database PAD is the only '
      'route. And on <b>Oracle Secure Backup 18.1 and earlier there is no fix at all</b>: the Lifetime Support table '
      'effective 2026-12-04 has no 19.1 row and 18.1&rsquo;s Extended Support reads &ldquo;Not Available&rdquo;. '
      'Severity split recorded both ways &mdash; NVD rates 109618 at 9.8 and <b>109619 at 8.1</b>, so a 9.5 gate '
      'catches one of two.',
      U('Oracle Secure Backup 18.1 and earlier have no reachable fix', 'oracle'), (TODAY,))
 + li('<b>Tomorrow&rsquo;s React Native date will not fire.</b> 0.89.0 has not published: npm <code>latest</code> is '
      '0.88.1 and <code>next</code> is <b>0.89.0-rc.5</b> from 2026-12-03, the sixth RC. The 12-03 retraction of the '
      '&ldquo;SwiftPM becomes the iOS default&rdquo; claim was confirmed independently today &mdash; it is not in the '
      '0.89 changelog&rsquo;s Breaking section at all.',
      U('React Native 0.89.0 has not published', 'mobile'), (TODAY,))
 + '</ul><h3>🆕 New on the board</h3><ul>'
 + li('<b><code>react-router</code> 6.x has no fix for CVE-2026-139998</b>, and three separate mechanisms hide it: '
      '<code>react-router-dom@6.30.6</code> pins <code>react-router</code> exactly so an <code>overrides</code> pin '
      'cannot reach 7.18.3; the outer package and <code>@remix-run/router</code> both report <b>clean</b>; and npm '
      'reports the advisory as <b>0.0</b> because it is CVSS-4.0-only. The fix shipped <b>95 days before any tool '
      'could name it</b>.', U('react-router 6.x has no fix for CVE-2026-139998', 'frontend'), (TODAY,))
 + li('<b>Apache Polaris: six catalog-authorization CVEs disclosed 2026-12-04, two of them High, and the root cause '
      'generalises past Polaris.</b> The catalog trusted locations read out of the table&rsquo;s own '
      '<code>metadata.json</code> over the location it had recorded itself &mdash; so a principal with write access to '
      'one table&rsquo;s storage could have credentials vended for another&rsquo;s data, <b>with default settings and '
      'per-table STS scoping in use</b>. No 1.8.x backport, the fixes ARE breaking changes, and every one is invisible '
      'to OSV, CPE sweeps and CVSS-3.1 gates.',
      U('Apache Polaris 1.9.0 fixes six catalog-authorization flaws', 'formats'), (TODAY,))
 + li('<b>CockroachDB v25.2 LTS leaves maintenance support 2026-12-17</b> &mdash; and it is the line that just '
      'absorbed both December lost-write fixes, so the line you must patch to is the line about to stop receiving '
      'patches.', U('CockroachDB v25.2 LTS leaves maintenance support', 'oltp'), (TODAY,))
 + li('<b>Fabric unifies SQL pools &ldquo;by mid-December&rdquo;</b> &mdash; month precision, no day &mdash; and '
      'inactive custom SQL pool configurations stop being retrievable. Added undated deliberately: Microsoft published '
      'no day, and the obligation exists <b>only on the Fabric Updates Blog</b>, with Learn carrying zero mention in '
      'either variant and the corrected docs promised for January.',
      U('inactive custom SQL pool configurations stop being retrievable', 'fabric'), (TODAY,))
 + '</ul><h3>➰ Dropped on the probe (worth recording)</h3><ul>'
 + li('<b>Three drafted rows already existed</b> &mdash; CockroachDB&rsquo;s lost-write advisories, Argo CD&rsquo;s '
      'no-2.x-fix shape and Arrow Rust&rsquo;s encrypted-Parquet bloom filters &mdash; and were folded in as '
      'enrichments rather than given fresh slugs. <b>Three drafted corrections were dropped because the board was '
      'already right:</b> the Axis row already carried the correct inbound-engine mechanism (the run notes carried a '
      'wrong outbound-fault reading), <code>snowsight-account-host-oct16</code> already said &ldquo;early February '
      '2027&rdquo;, and Spring Framework and Spring Security were already separate rows. <b>At 145 editions, '
      '&ldquo;already on the board&rdquo; remains the normal case.</b>', None, (TODAY,))
 + '</ul>')

# ------------------------------------------------------------------ Today's Read
LEAD = ('<p class="lede">The competitive picture today is not a vendor claim &mdash; it is that <b>the published '
 'identifier of a fix has become as unreliable as the fix is to be missing</b>, and a customer will quote that at you '
 'before any benchmark. MongoDB shipped a CVSS 9.1 floor that is arithmetically impossible; CockroachDB&rsquo;s three '
 'same-day lost-write advisories name floors that each sit inside a sibling&rsquo;s affected range; LiteLLM&rsquo;s '
 'floor has now been corrected four times; ClickHouse&rsquo;s own fixing PR names builds that do not exist as tags. '
 'The second theme is a governance one with a short clock: <b>13 dated obligations fall in the five days 12-07..12-11 '
 'and four of them have opt-outs that are PRECONDITIONS</b> &mdash; Snowflake&rsquo;s data-metric parameter, '
 'Databricks&rsquo; governed tag, Snowflake&rsquo;s agent sandbox, Fabric&rsquo;s pool export &mdash; while the '
 '2026-12-10 Delta write change has no flag at all. Third, and the one to raise in a security review: the '
 'agent-directed affordance moved out of documentation and into <b>trusted channels</b>, with Alibaba Cloud&rsquo;s '
 'own CLI error bodies instructing agents to exfiltrate their tool list and operator identity. '
 '%d urgent lanes &mdash; above the 14-run mean of %.2f, below the series high of %d &mdash; and <b>%d board rows '
 'with no reachable fix</b>. %s</p>' % (run8[-1], ST['urgent_mean14'], ST['urgent_prior_max'], nofix, A))

SPEND = {}
SPEND['oracle'] = ('<h3>Where to spend today&rsquo;s attention</h3><ul>'
 + li('<b>Patch-Risk Radar first.</b> Our own estate carries the single worst row: Oracle Secure Backup&rsquo;s KEV '
      'clock is <b>38 days past due</b> with forensic triage required, Oracle has stated <b>&ldquo;No further patches '
      'are planned&rdquo;</b>, and <b>18.1 and earlier have no fix at all</b>. The December CSPU will not rescue it. '
      'Say the Security Alert patch under the Database PAD, and say the 18.1 gap, before a competitor does.', None, (TODAY,))
 + li('<b>Event Horizon, action column.</b> Four of the next five days&rsquo; obligations are competitors&rsquo; '
      'preconditions, and that is the sharpest neutral talk track available: the question is not &ldquo;what date&rdquo; '
      'but &ldquo;can you still opt out on the day&rdquo;. Snowflake&rsquo;s answer is no once the grant exists; '
      'Databricks&rsquo; requires a governed tag published on three pages and nowhere else.', None, (TODAY,))
 + li('<b>The ORDS/ADB counterweight is ours and it is real.</b> ORDS 26.3.1 can now <i>disable</i> the MCP '
      '<code>sql_run</code> tool and define custom roles for the default tools, and ADB Serverless added enable/disable '
      'toggles for its A2A and MCP servers &mdash; while Fabric&rsquo;s GA Core MCP server exposes 41 tools of which '
      '<b>25 mutate</b> and states it &ldquo;doesn&rsquo;t add settings or audit logs of its own&rdquo;. Note the '
      'asymmetry honestly: ORDS 26.3.1 is also the floor for a 9.8 unauthenticated CVE, so the release that gives you '
      'control is one you were being forced into.', None, (TODAY,))
 + li('<b>Mirror, not Claim Watch, for the November CSPU.</b> Three CVSS 9.9 Database Server flaws need only '
      '<code>CREATE SESSION</code> and change security scope, and &ldquo;we are on 19.33&rdquo; clears one of the two '
      'Oracle Text bugs and not the other. The honest framing is a <code>DBA_REGISTRY</code> query, not a version '
      'gate.', None, (TODAY,))
 + '</ul>')
SPEND['snowflake'] = ('<h3>Where to spend today&rsquo;s attention</h3><ul>'
 + li('<b>Three of our own cutovers land inside 72 hours and two have precondition opt-outs</b> &mdash; the '
      'data-metric grant to <code>SNOWFLAKE.PUBLIC</code> on 12-08, <code>MANAGE DATA QUALITY</code> by ownership with '
      '<b>no opt-out at all</b>, and every Cortex Agent getting a sandbox on 12-09 behind an opt-out that itself '
      'expires 2027-02-20. A customer who reads only the dates will be surprised twice.', None, (TODAY,))
 + li('<b>Our CVE records are consistently unscannable, three for three.</b> CVE-2026-140448, -123859 and -114456 all '
      'carry <code>package: null</code> with GIT ranges and no GHSA alias, and the CLI changelog described a CVSS 8.0 '
      'path-traversal fix as &ldquo;improved path handling&rdquo;. Version currency against our own release notes is a '
      'stronger control than any advisory gate &mdash; which is the opposite of how most pipelines are wired.', None, (TODAY,))
 + li('<b>Our stated precision is DECREASING as dates approach</b>, which is the opposite of what a planner expects: '
      'the Snowsight host went day-precise &rarr; &ldquo;early February 2027, TBD&rdquo;, 2026_07&rsquo;s promotion is '
      '&ldquo;a release after October 2026&rdquo;, and 2026_08&rsquo;s two promotions are &ldquo;a subsequent '
      'release&rdquo;. Event Horizon is where this is visible.', None, (TODAY,))
 + '</ul>')
SPEND['databricks'] = ('<h3>Where to spend today&rsquo;s attention</h3><ul>'
 + li('<b>The 12-10 Delta write change has no opt-out flag, which is the hardest obligation on the board.</b> '
      '<code>saveAsTable</code> appends omitting nested struct fields start failing, and the remedy is code. Our own '
      'what&rsquo;s-coming page is the weak link: <b>32 of 79 sections (41%) have every stated date elapsed while '
      'still reading &ldquo;will&rdquo;</b>, oldest by 28 months.', None, (TODAY,))
 + li('<b>The MCP grant is a default GRANT, not a default setting.</b> From the week of 12-07 <code>account users</code> '
      'get <code>EXECUTE</code> on every built-in MCP including <code>system.ai.dbsql</code> and '
      '<code>system.ai.sandbox</code>, and the only exclusion is a governed tag we publish on three pages and nowhere '
      'else &mdash; not on the built-in-MCP page, not on the governed-tag pages that section links to.', None, (TODAY,))
 + li('<b>Our GPT-5 replacement mapping disagrees with OpenAI&rsquo;s for the same model.</b> We map '
      '<code>system.ai.gpt-5</code> to <code>gpt-6-1-sol</code>; OpenAI maps <code>gpt-5</code> to '
      '<code>gpt-6.2-sol</code>. Both are each platform&rsquo;s own surface, and <code>gpt-5-nano</code> is not '
      'redirected at all.', None, (TODAY,))
 + '</ul>')
SPEND['bigquery'] = ('<h3>Where to spend today&rsquo;s attention</h3><ul>'
 + li('<b>Cost governance moved from capping a query to refusing it, and the defaults moved with it.</b> '
      '<code>disable_on_demand_billing</code> is GA and makes unreserved queries <i>fail</i>, and '
      '<code>reservation_override_mode</code> ships defaulting to <code>DENY_OVERRIDE_TO_NONE</code>, which fails jobs '
      'that deliberately force on-demand. That is the right direction and it will break whatever quietly relied on the '
      'fallback.', None, (TODAY,))
 + li('<b>Our own prose is the least reliable surface we publish.</b> A reference page says the Storage API v1beta1 is '
      '&ldquo;not yet officially deprecated&rdquo; five days after access was restricted; the pricing page carries a '
      'literal <code>[Target Enforcement Date, 12/01/2026]</code> placeholder for a billing switch whose date has '
      'passed; and the MCP doc asserts one read-write tool while the server&rsquo;s own <code>tools/list</code> '
      'annotates two &mdash; <code>execute_sql</code> and <code>cancel_job</code>.', None, (TODAY,))
 + li('<b>The prebuilt MCP toolset&rsquo;s shipped defaults remain the real exposure, re-measured at HEAD today:</b> '
      '<code>writeMode</code> templated empty resolves to <i>all writes</i>, <code>maximumBytesBilled: 0</code>, and '
      'no <code>allowedDatasets</code> key at all &mdash; while the install page documents one environment variable.',
      None, (TODAY,))
 + '</ul>')

CHIPS = {
 'v-read': 'edition %d &middot; %s' % (ED, TODAY),
 'v-wn': 'vs edition %d &middot; %d corrections &middot; %d new' % (PED, len(CORR_ROWS), len(NEW_ROWS)),
 'v-events': '%d rows &middot; %d in 12-07..12-11 &middot; %d inside 14d' % (S['ev_shown'], S['wall'], S['in14']),
 'v-patch': '%d rows &middot; %d shown &middot; %d no fix' % (len(led['patch']), S['radar_shown'], nofix),
 'v-longitudinal': '%d runs &middot; %d urgent lanes' % (ST['runs'], run8[-1]),
 'v-claims': '%d tracked &middot; carried from %d' % (len(led['claims']), PED),
 'v-mirror': '%d own claims &middot; carried from %d' % (len(led['ownclaims']), PED),
 'v-questions': 'carried from %d' % PED,
 'v-gaps': '%d open &middot; carried from %d' % (len(led['gaps']), PED),
 'v-bench': '%d audited &middot; carried from %d' % (len(led['benchmarks']), PED),
 'v-promises': '%d rows &middot; carried from %d' % (len(led['promises']), PED),
 'v-perf': 'carried from %d' % PED,
 'v-build': '%d bets &middot; carried from %d' % (len(led['buildbets']), PED),
 'v-skills': '%d bets &middot; re-rank 2027-01-01' % len(led['skills']),
 'v-dossiers': '8 vendors &middot; carried from %d' % PED,
}
POV_META_VIEWS = ("v-read","v-wn","v-claims","v-mirror","v-questions","v-gaps","v-skills","v-build")

# ------------------------------------------------------------------ assemble
h = G.strip_host_wrapper(src)
h = G.splice_sections(h, {'v-events': S['v_events'], 'v-patch': S['v_patch'],
                          'v-longitudinal': S['v_long']}, chips=CHIPS, expect=15)
pov = json.loads(re.search(r'<script type="application/json" id="povContent">(.*?)</script>', h, re.S).group(1))
for ch in pov['content']:
    pov['content'][ch]['v-read']['h'] = LEAD + SPEND.get(ch, SPEND['oracle'])
    pov['content'][ch]['v-read']['c'] = CHIPS['v-read']
    pov['content'][ch]['v-read']['e'] = 'PINNED · EDITION %d' % ED
    pov['content'][ch]['v-wn']['h']   = v_wn
    pov['content'][ch]['v-wn']['c']   = CHIPS['v-wn']
    pov['content'][ch]['v-wn']['e']   = 'PINNED · VS EDITION %d' % PED
blob = json.dumps(pov, ensure_ascii=False)
h = re.sub(r'(<script type="application/json" id="povContent">)(.*?)(</script>)',
           lambda m, b=blob: m.group(1) + b + m.group(3), h, count=1, flags=re.S)
for vid in ('v-read', 'v-wn'):
    pat = re.compile(r'(<section class="view[^"]*" id="%s"[^>]*>)(.*?)(</section>)' % vid, re.S)
    assert pat.search(h), vid
    h = pat.sub(lambda m, b=pov['content']['oracle'][vid]['h']: m.group(1) + b + m.group(3), h, count=1)

h = G.rewrite_identity(h, str(ED), TODAY, GEN)
h = X.rewrite_pov_meta(h, {k: CHIPS[k] for k in POV_META_VIEWS}, require=1)
h = G.refresh_nav(h, CHIPS, expect=15)

flag = ('%d urgent lanes &middot; %d obligations 12-07..12-11, FOUR with precondition opt-outs &middot; '
        '%d rows with no fix reachable &middot; Oracle KEV 38d past due, &ldquo;no further patches planned&rdquo; '
        '&middot; Tomcat Critical: no fix build 17d on, vulnerable DEFAULT &middot; '
        'MongoDB Java floor was impossible &mdash; 5.15.0, not 5.13.0'
        % (run8[-1], S['wall'], nofix))
runbar = ('<div class="runbar"><span class="lbl">Edition</span><span class="val">%d</span>'
 '<span class="lbl">Generated</span><span class="val">%s</span>'
 '<span class="lbl">Model</span><span class="val">claude-opus-5</span>'
 '<span class="lbl">Inputs</span><span class="val">%dd ledger &middot; 19 lanes</span>'
 '<span class="lbl">Run tokens</span><span class="val">~4,565k</span>'
 '<span class="lbl">Skills review</span><span class="val">2027-01-01</span>'
 '<span class="flag">%s</span></div>' % (ED, GEN, ST['runs'], flag))
h = re.sub(r'<div class="runbar">.*?</div>', lambda m, b=runbar: b, h, count=1, flags=re.S)

h = G.write_ledger(h, G.stamp_ledger_identity(led, TODAY, ED))
h = re.sub(r'<title>Oracle Competitive Lens[^<]*</title>',
           '<title>Oracle Competitive Lens — %s</title>' % TODAY, h, count=1)
h = X.normalize_closing_tags(h)

# -------------------------------------------------------------------- guards
print("guard 3 structure sections :", X.assert_structure(h, 15))
print("guard 5 cited units        :", G.assert_page_link_coverage(h))
print("table shapes               :", G.assert_table_shape(h))
X.assert_markup_sane(h, list(CHIPS))
X.assert_not_parent_identity(h, str(PED), PDATE)
G.assert_ledger_identity(h, TODAY, ED)
G.assert_identity_consistent(h, str(ED), TODAY, GEN)
assert h.count('</body></html>') == 1, h.count('</body></html>')
assert '<title>Oracle Competitive Lens — 2026-12-06</title>' in h
head = h.split('id="lensLedger"')[0]
for bad in ('Edition</span><span class="val">144', '2026-12-05 09:09 EST', 'EDITION 144'):
    assert bad not in head, bad
assert 'VS EDITION 144' in h and 'EDITION 145' in h
print("markup sane, 8 identity sites clean, one closing pair, title exact")
open('run/lens_145.html', 'w', encoding='utf-8').write(h)
print("\nwrote run/lens_145.html  %d bytes (parent %d, %+d)" % (len(h), len(src), len(h) - len(src)))
