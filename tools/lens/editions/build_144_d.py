#!/usr/bin/env python3
"""Edition 144 - v-wn, v-read (4 chairs), chips/nav/identity, assembly, guards."""
import json, re, html, sys, os, datetime
sys.path.insert(0, os.path.abspath('tools/lens'))
import lens_guard as G, lens_extra as X, lens_links as L, longitudinal as LG

TODAY, ED, PED, PDATE = "2026-12-05", 144, 143, "2026-12-04"
GEN = "2026-12-05 09:09 EST"
led    = json.load(open('run/ledger_144.json'))
parent = json.load(open('run/parent_143.json'))
S      = json.load(open('run/sections_144.json'))
ST     = LG.stats(json.load(open('run/series_144.json')), TODAY)
corr   = json.load(open('run/corr_keys.json'))
corpus = L.mine_briefs('tools/ledger/briefs')
src    = open('lens/index.html', encoding='utf-8').read()
def cite(u, *d): return L.cite(u, *d, today=TODAY)
def U(t, tp=None): return L.find_url(t, corpus, tp)
def T(t): return re.sub(r'<[^>]+>', '', html.unescape(str(t or '')))
A = cite(None, TODAY)
nofix, run8 = S['nofix'], S['run8']
new_p = [r for r in led['patch'] if r.get('first_seen') == TODAY]
new_e = [r for r in led['events'] if r.get('first_seen') == TODAY]

def li(txt, url=None, dates=()): return '<li>%s %s</li>' % (txt, cite(url, *dates))

v_wn = ('<p class="lede">Against edition %d: <b>%d</b> corrections, <b>%d</b> new rows and <b>0</b> retirements '
 '(nothing was dated 2026-12-04). The corrections are again the story, and one of them is about this board&rsquo;s '
 'own process rather than about a vendor. %s</p>' % (PED, len(corr), len(new_p) + len(new_e), A)
 + '<h3>▲ Movement</h3><ul>'
 + li('<b>A correction from ed. 143 was never applied to the row, and the board shipped the stale half '
      'again.</b> The 12-04 run measured that the AKS row&rsquo;s &ldquo;Windows Server 2019/23H2 stop getting VHD '
      'updates&rdquo; pairing was three months stale (WS2019 unsupported 2026-03-01, 23H2 2026-05-15) and recorded it '
      'in the run notes &mdash; and the row text still said it this morning. <b>A correction written down is not a '
      'correction applied.</b> Fixed today; the 12-10 obligation is that AKS stops shipping <i>security patches</i> '
      'for OS Guard, with images deleted 2027-03-10.', None, (TODAY,))
 + li('<b>An independent lane re-derived yesterday&rsquo;s ClickHouse error from the same wrong surface, and the '
      'pull requests settled it the same way again.</b> Today&rsquo;s Challengers brief reported 26.11 as the only '
      'line carrying the KEV&rsquo;d brotli fix, having grepped the changelogs for zero hits. The backport PRs say '
      'otherwise: <b>#127778 &rarr; 26.10, #127777 &rarr; 26.9, #127775 &rarr; 26.3</b>, all merged 2026-10-25/26, '
      'all naming CVE-2026-111497. The lane grepped <code>v26.10.22.17</code> &mdash; patch 22 of a line fixed at '
      'patch 3 &mdash; and a per-patch changelog cannot show an earlier patch&rsquo;s backport. <b>Second consecutive '
      'edition where the changelog was wrong on this row and the PR list was right.</b>',
      U('ClickHouse backported the KEV', {'challengers'}), (TODAY,))
 + li('<b>LiteLLM&rsquo;s floor was corrected a third time, and this one generalises past LiteLLM:</b> '
      '<code>&gt;=1.100.4</code> still admits <b>six vulnerable builds</b>, because four parallel maintenance lines '
      'got one coordinated fix drop and the pre-fix heads of the higher lines sort above the post-fix tail of the '
      'lower one. <b>The <code>&gt;=</code> operator is itself the defect.</b> Measured independently on the MCP '
      'Python SDK, where <code>mcp&gt;=1.30.0</code> admits 2.0.0&ndash;2.1.1. Pin, or express a set of per-line '
      'floors &mdash; no scanner has a field for the latter.', U('LiteLLM', {'aiappdev'}), (TODAY,))
 + li('<b>MongoDB&rsquo;s clean floor is 7.9.1, not the 7.8.0 this row carried</b> &mdash; CVE-2026-129929 affects '
      '<code>&gt;=0 &lt;7.9.1</code>, every version ever published &mdash; and ed. 143&rsquo;s &ldquo;the fix IS '
      'reachable on latest&rdquo; correction is true but nearly useless: <code>mongoose@8</code> pins '
      '<code>~6.20.0</code> while Mongoose&rsquo;s own support page tells readers to run 8.x. The route to a clean '
      'driver is a major ODM upgrade.', U('Mongoose', {'mongodb'}), (TODAY,))
 + li('<b>Two carried claims partially WITHDREW on re-verification, which is worth as much as a correction.</b> '
      'AWS&rsquo;s page no longer lists EKS 1.34 under standard support (it is correctly in extended) &mdash; what '
      'survives is the 6&times; billing and an auto-upgrade AWS will not put a date on; and GitHub&rsquo;s '
      '&ldquo;currently runs in evaluate mode&rdquo; phrasing is gone, replaced by the same defect in a different '
      'sentence (&ldquo;will be enforced on December 2, 2026&rdquo;, three days after enforcement).',
      U('EKS 1.34 extended support', {'devops'}), (TODAY,))
 + li('<b>Yesterday&rsquo;s retraction of the APEX comment-block finding was itself wrong, and both halves are now '
      'recorded so it stops oscillating.</b> 12-04 tested <code>docs.oracle.com</code> release-notes pages (3 comment '
      'blocks, no <code>RDS</code>) and retracted the claim. The page the original note meant is '
      '<code>oracle.com/tools/downloads/apex-downloads/apex-262-known-issues/</code>, which holds exactly <b>116</b> '
      'comment blocks with two <code>Amazon</code> and three word-boundary <code>RDS</code> hits &mdash; a whole '
      'commented-out &ldquo;Amazon RDS for Oracle Customers&rdquo; section telling RDS users to file a support '
      'request, invisible to a human browser and stale against the live bundle. <b>Two Oracle hosts, two page builds, '
      'one page name.</b>', U('APEX 26.2 Known Issues', {'oracle'}), (TODAY,))
 + '</ul><h3>\U0001f195 New on the board</h3><ul>'
 + ''.join(li('<b>%s</b> &mdash; %s' % (r['k'], X.clip_html(T(r['t'])[:300], 300)), r.get('url'), (TODAY,))
           for r in new_p + new_e)
 + '</ul><h3>➰ Still standing</h3><ul>'
 + li('The no-reachable-fix register is at <b>%d</b> of %d tracked rows, up five from %d, with none leaving. Verified '
      'by set difference, not arithmetic.' % (nofix, len(led['patch']), 51), None, (TODAY,))
 + li('<b>%d dated rows fall between 2026-12-07 and 2026-12-11</b> and %d inside the next fourteen days, with '
      'nothing retired today because no row was dated yesterday.' % (S['wall'], S['inside14']), None, (TODAY,))
 + li('Tomcat CVE-2026-133325 has no published fix build on any supported line <b>22 days</b> after disclosure; '
      'TLS 1.2 on cluster channels is the vendor&rsquo;s own interim remediation, and 11.0.29 deprecates '
      '<code>EncryptInterceptor</code> &ldquo;in favour of TLS-PSK&rdquo; &mdash; the exact channel the Critical '
      'breaks.', U('Tomcat CVE-2026-133325', {'appdev'}), (TODAY,))
 + '</ul>')

# ------------------------------------------------------------------- v-read
LEAD = (
 '<p class="lede">Sixteen of nineteen lanes came back urgent today &mdash; the highest in eight runs, though '
 '<b>not</b> a series record (the high is %d, on %s) &mdash; and the cause is structural rather than editorial: '
 '<b>%d dated obligations land in the five days from 2026-12-07 to 2026-12-11</b>, and four of them have opt-outs '
 'that are preconditions rather than settings. Databricks grants <code>account users</code> EXECUTE on every '
 'built-in MCP unless you tag it first; Snowflake grants <code>EXECUTE DATA METRIC FUNCTION</code> to '
 '<code>SNOWFLAKE.PUBLIC</code> and the parameter only works <i>before</i> the grant exists &mdash; while '
 '<code>SHOW GRANTS TO ROLE PUBLIC</code> cannot see it; Fabric stops returning inactive SQL pool configurations its '
 'own REST reference still promises are &ldquo;preserved&rdquo;. <b>Waiting for the date removes the cheap route.</b> %s</p>'
 '<p>The security picture is <b>reachability, not severity</b>, for a fifth consecutive edition, and today it has '
 'seven named shapes at once &mdash; the register stands at <b>%d</b> of %d tracked rows. The newest entry is also '
 'the sharpest: <b>Azure API Management Classic&rsquo;s KEV clock expires in two days and CISA says mitigation does '
 'not discharge it</b>, because the flaw reaches secrets-management operations, so every credential the gateway '
 'brokered must be rotated. Behind it: CockroachDB shipped two advisories where <i>committed</i> transactions '
 'silently lose writes, with no CVE ids and zero OSV records for the Go module; <code>trino-storage</code> will '
 'never be fixed because its repository is archived and 404s; and ten Next.js vulnerabilities, eight of them High, '
 'have no patched version in existence until the 15th. %s</p>'
 '<p class="note">Scope: this edition refreshes Today&rsquo;s Read on all four chairs, Since yesterday, Event '
 'Horizon, Patch-Risk Radar, Longitudinal, the embedded ledger and all eight identity sites. Claim Watch, Mirror, '
 'Question Forecast, Gap Ledger, Perf Signals, Benchmark Scoreboard, Promise Tracker, Build Radar, Skills Radar and '
 'Vendor Dossiers <b>carry forward from %d unrevised</b> &mdash; the day&rsquo;s research was dated obligations, '
 'patch reachability and corrections rather than competitive perf or price claims, and <code>claims[]</code> did not '
 'grow. The quarterly Skills/Build re-rank is due <b>2027-01-01</b>, 27 days out. %s</p>'
 % (ST['urgent_prior_max'], ST['urgent_prior_max_date'], S['wall'], A, nofix, len(led['patch']), A, PED, A))

SPEND = {'oracle': ('<h3>Where to spend today&rsquo;s attention</h3><ul>'
  + li('<b>Patch-Risk Radar</b> &mdash; the register is at %d and the reusable customer question is sharper than '
       'ever: <i>when your vendor names a fixed version, can you install it today?</i> Five of our own rows say no '
       'for five different reasons.' % nofix, None, (TODAY,))
  + li('<b>Event Horizon</b> &mdash; %d obligations inside fourteen days, %d of them in one five-day wall. The ones '
       'worth a calendar entry are the four whose opt-out is a precondition.' % (S['inside14'], S['wall']), None, (TODAY,))
  + li('<b>Our own December CSPU is ten days out (12-15)</b>, and the November one was <b>revised yesterday</b> '
       '(Rev 2) changing an RDBMS affected range without saying which direction &mdash; so a triage done on 11-17 is '
       'stale. ORDS 24.2.0&ndash;26.3.0 carries eight CVEs including an unauthenticated 9.8 whose changelog names no '
       'security content at all, and for Amazon RDS for Oracle the APEX fix is a support request rather than a '
       'download. Oracle Secure Backup&rsquo;s KEV entry is <b>37 days</b> past due with forensic triage required, '
       'still filed under &ldquo;PHP Group / PHP&rdquo;.', U('November CSPU', {'oracle'}), (TODAY,))
  + li('<b>Mirror discipline</b> &mdash; two of today&rsquo;s corrections were this board&rsquo;s own process '
       'failures (a finding recorded but never applied; a retraction that tested the wrong URL), and the Oracle '
       'Performance channel has now been unreachable for <b>29 consecutive weeks</b>. Both belong in any conversation '
       'about whose claims get checked.', None, (TODAY,)) + '</ul>')}
for ch, nm in (('snowflake', 'Snowflake'), ('databricks', 'Databricks'), ('bigquery', 'BigQuery')):
    SPEND[ch] = ('<h3>Where to spend today&rsquo;s attention</h3><ul>'
      + li('<b>Patch-Risk Radar</b> &mdash; the register is at %d. The shapes that bite a %s estate today are a '
           'parent package&rsquo;s version range, an interpreter floor and a KEV-named fix that is short of the real '
           'one &mdash; not a missing patch.' % (nofix, nm), None, (TODAY,))
      + li('<b>Event Horizon</b> &mdash; %d obligations between 12-07 and 12-11. Four have opt-outs that expire when '
           'the date arrives; those are the calendar entries.' % S['wall'], None, (TODAY,))
      + li('<b>Read the release notes, not the what&rsquo;s-coming page.</b> Half of one vendor&rsquo;s day-precise '
           'what&rsquo;s-coming entries have already elapsed, and a view change announced for 12-02 actually shipped '
           '2026-08-10. In every case this week a commit feed, a registry dist-tag or a structured table on the same '
           'site was correct while the prose was not.', None, (TODAY,)) + '</ul>')

CHIPS = {
 'v-read': 'edition %d &middot; %d urgent lanes, %d obligations in five days' % (ED, run8[-1], S['wall']),
 'v-wn': 'vs edition %d &middot; %d corrections' % (PED, len(corr)),
 'v-claims': '%d tracked &middot; carried from %d' % (len(led['claims']), PED),
 'v-mirror': '%d own claims &middot; carried from %d' % (len(led['ownclaims']), PED),
 'v-questions': 'carried from %d &middot; unrevised' % PED,
 'v-gaps': '%d open &middot; carried from %d' % (len(led['gaps']), PED),
 'v-events': '%d dated &middot; %d inside 14 days' % (len(led['events']), S['inside14']),
 'v-perf': 'carried from %d &middot; unrevised' % PED,
 'v-patch': '%d tracked &middot; %d shown &middot; %d no fix' % (len(led['patch']), S['shown'], nofix),
 'v-bench': '%d audited &middot; carried from %d' % (len(led['benchmarks']), PED),
 'v-promises': '%d rows &middot; carried from %d' % (len(led['promises']), PED),
 'v-longitudinal': '%d runs &middot; %d urgent lanes' % (ST['runs'], run8[-1]),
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
    pov['content'][ch]['v-read']['e'] = 'PINNED · EDITION %d' % ED      # the 8th identity site
    pov['content'][ch]['v-wn']['h']   = v_wn
    pov['content'][ch]['v-wn']['c']   = CHIPS['v-wn']
    pov['content'][ch]['v-wn']['e']   = 'PINNED · VS EDITION %d' % PED
blob = json.dumps(pov, ensure_ascii=False)
h = re.sub(r'(<script type="application/json" id="povContent">)(.*?)(</script>)',
           lambda m, b=blob: m.group(1) + b + m.group(3), h, count=1, flags=re.S)
for vid in ('v-read', 'v-wn'):                       # seed shells so first paint is not blank (09-09)
    pat = re.compile(r'(<section class="view[^"]*" id="%s"[^>]*>)(.*?)(</section>)' % vid, re.S)
    assert pat.search(h), vid
    h = pat.sub(lambda m, b=pov['content']['oracle'][vid]['h']: m.group(1) + b + m.group(3), h, count=1)

h = G.rewrite_identity(h, str(ED), TODAY, GEN)
h = X.rewrite_pov_meta(h, {k: CHIPS[k] for k in POV_META_VIEWS}, require=1)
h = G.refresh_nav(h, CHIPS, expect=15)

flag = ('%d urgent lanes &middot; %d obligations 12-07..12-11 &middot; %d rows with no fix reachable &middot; '
        'Azure APIM KEV due 12-07, rotate every secret &middot; Oracle KEV 37d past due, forensic triage &middot; '
        'Tomcat Critical: no fix build 22 days on' % (run8[-1], S['wall'], nofix))
runbar = ('<div class="runbar"><span class="lbl">Edition</span><span class="val">%d</span>'
 '<span class="lbl">Generated</span><span class="val">%s</span>'
 '<span class="lbl">Model</span><span class="val">claude-opus-5</span>'
 '<span class="lbl">Inputs</span><span class="val">%dd ledger &middot; 19 lanes</span>'
 '<span class="lbl">Run tokens</span><span class="val">~4,450k</span>'
 '<span class="lbl">Skills review</span><span class="val">2027-01-01</span>'
 '<span class="flag">%s</span></div>' % (ED, GEN, ST['runs'], flag))
h = re.sub(r'<div class="runbar">.*?</div>', lambda m, b=runbar: b, h, count=1, flags=re.S)

h = G.write_ledger(h, led)
h = re.sub(r'<title>Oracle Competitive Lens[^<]*</title>',
           '<title>Oracle Competitive Lens — %s</title>' % TODAY, h, count=1)
h = X.normalize_closing_tags(h)

# -------------------------------------------------------------------- guards
print("guard 3 structure sections :", X.assert_structure(h, 15))
print("guard 5 cited units        :", G.assert_page_link_coverage(h))
print("table shapes               :", G.assert_table_shape(h))
X.assert_markup_sane(h, list(CHIPS))
X.assert_not_parent_identity(h, str(PED), PDATE)
assert h.count('</body></html>') == 1, h.count('</body></html>')
assert '<title>Oracle Competitive Lens — 2026-12-05</title>' in h
head = h.split('id="lensLedger"')[0]
for bad in ('Edition</span><span class="val">143', '2026-12-04 09:09 EST', 'EDITION 143'):
    assert bad not in head, bad
assert 'VS EDITION 143' in h and 'EDITION 144' in h
print("markup sane, 8 identity sites clean, one closing pair, title exact")
open('run/lens_144.html', 'w', encoding='utf-8').write(h)
print("\nwrote run/lens_144.html  %d bytes (parent %d, %+d)" % (len(h), len(src), len(h) - len(src)))
