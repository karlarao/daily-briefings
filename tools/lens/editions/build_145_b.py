#!/usr/bin/env python3
"""Edition 145 stage B - new rows, after the reuse_key advisory.

Of six drafted rows, THREE collided with a parent row and were folded into it as
enrichments instead of getting a fresh slug: CockroachDB's lost-write advisories,
Argo CD's no-2.x-fix shape, and Arrow Rust's encrypted-Parquet bloom filters.
"""
import json, re, html, sys, os
sys.path.insert(0, os.path.abspath('tools/lens'))
import lens_extra as X, patch_rows as PR, ledger_surgery as LS

TODAY, ED = "2026-12-06", 145
led = json.load(open('run/led_145_a.json'))
parent = json.load(open('run/parent_144.json'))
def T(t): return re.sub(r'<[^>]+>', '', html.unescape(str(t or '')))

# ---------- enrichment 1: CockroachDB — the floors interleave across one day ----------
_, ck = PR.find(led, 'cockroachdb-c20261118-committed-transactions-lose-writes')
PR.setfield(led, 'cockroachdb-c20261118-committed-transactions-lose-writes', 'due',
 '<b>true floor is the MAXIMUM across three same-day advisories: 25.2.28 / 25.4.20 / 26.2.12 / 26.3.6 / 26.4.0</b> '
 '&middot; <b>no fix</b> on 25.3, 26.1 or anything &le;25.1 (incl. v24.1 / v24.3) &middot; all fix builds shipped')
PR.setfield(led, 'cockroachdb-c20261118-committed-transactions-lose-writes', 't',
 'SHARPENED 12-06 &mdash; <b>advisory floors published on the same day are not composable, and nothing checks that '
 'for you.</b> Measured per advisory: <b>C20261118-2</b> (a transaction rolling back to a savepoint and restarting '
 'under contention can commit while losing writes) is fixed in 25.2.27 / 25.4.20 / 26.2.12 / 26.3.6 / 26.4.0; '
 '<b>C20261118-3</b> (a committed transaction loses writes when an intent-resolution batch crosses a range boundary '
 'and hits the 4&nbsp;MiB limit) is affected <b>through 25.2.27</b> plus all of 25.3 and fixed in <b>25.2.28</b>; '
 '<b>C20261118-1</b> is non-amd64 only (ARM/AArch64, s390x) and fixed in 25.4.20 / 26.2.11 / 26.3.5. '
 '<b>So 25.2.27 is advisory -2&rsquo;s fix and sits inside advisory -3&rsquo;s affected range, and 26.2.11 / 26.3.5 '
 'are advisory -1&rsquo;s fix and sit inside advisory -2&rsquo;s.</b> Patch to the version one advisory names and you '
 'are still exposed to its same-day sibling; the real floor is the maximum across all three. '
 '<b>The no-fix set is shaped by the release cadence, not by age:</b> the two recent lines with no lost-write fix '
 '(25.3 and 26.1) are exactly the two <b>Innovation</b> releases, which get 180 days of maintenance and <i>no</i> '
 'assistance support &mdash; 26.1 reached EOL 2026-08-02, roughly six months after GA. Choosing the faster train '
 'chooses which silent-data-loss bugs you can never patch. ' + X.clip_html(T(ck['t']), 900))

# ---------- enrichment 2: Argo CD — a second no-2.x advisory, scanner-invisible ----------
_, ag = PR.find(led, 'argocd-four-99-criticals-no-v2-fix')
PR.setfield(led, 'argocd-four-99-criticals-no-v2-fix', 't',
 'ENRICHED 12-06 with a fifth advisory of the same shape, and this one is reachable with a single unauthenticated '
 'request. <b><code>GHSA-w7rw-fg89-2cjf</code></b> (CVSS 3.1 <b>7.5</b>, <code>AV:N/AC:L/PR:N/UI:N/S:U/C:N/I:N/A:H</code>, '
 'CWE-476, <b>no CVE id</b>): one small unauthenticated request &mdash; an empty gRPC-Web message will do &mdash; '
 'panics <code>argocd-server</code> outside its recovery handler, so the process exits. Repeat it and the API, web UI '
 'and CLI stay down; in HA you lose one replica per request. The affected ranges include '
 '<code>github.com/argoproj/argo-cd &ge;0.5.0 &lt;2.0.0</code> and <code>&hellip;/v2 &ge;2.0.0</code> with '
 '<b><code>patched versions: none</code></b> &mdash; Argo CD states the 2.x line and 3.0&ndash;3.2 are out of support '
 'and will not be patched, so for a 2.x estate the remediation is a 2.x&rarr;3.x major migration. Fixed in '
 '3.4.15 / 3.5.9 / 3.6.3 (patch releases 3.4.16 / 3.5.10 / 3.6.4 followed 12-01/02). Network restriction and extra '
 'replicas are mitigations that do not prevent the crash. '
 '<b>Scanner state, measured 12-06:</b> <code>api.osv.dev</code> for <code>github.com/argoproj/argo-cd/v3</code> '
 'returns 22 records whose newest is <b>2026-10-19</b>, so <code>osv-scanner</code> and <code>govulncheck</code> '
 'report clean against Argo CD 3.6.2 while seven advisories published 2026-11-20/24 exist &mdash; and '
 '<code>github.com/advisories/GHSA-w7rw-fg89-2cjf</code> itself returns <b>404</b> against a control that serves, so '
 'this is real absence from GitHub&rsquo;s global DB rather than a client failure. <b>Read the repo&rsquo;s own '
 'advisory list for Argo CD; the ecosystem databases are behind.</b> ' + X.clip_html(T(ag['t']), 800))

# ---------- new row 1: react-router 6.x ----------
nr1 = {'k': 'react-router-6x-redos-no-fix-dec1',
 'due': '<b>no fix on the 6 major</b> &mdash; fixed only in 7.18.3 / 8.3.1 &middot; '
        '<code>react-router-dom@6.30.6</code> pins <code>react-router</code> EXACTLY, so an '
        '<code>overrides</code> pin cannot reach it &middot; <b><code>npm audit</code> reports it as 0.0</b>',
 't': '<b>CVE-2026-139998</b> (GitHub: High; published 2026-12-01) is a polynomial-time ReDoS in '
      '<code>matchPath</code>/<code>matchRoutes</code> trailing-slash handling. Affected ranges are '
      '<code>&ge;6.0.0</code> fixed <b>7.18.3</b> and <code>&ge;8.0.0</code> fixed <b>8.3.1</b> &mdash; there is '
      '<b>no 6.x fixed version</b>, and <b>6.30.6</b> (2026-08-18) is the terminal 6 release. The remediation is a '
      'major upgrade, i.e. a project. Two things make it worse than its score: '
      '<b>(1) the outer package reports clean.</b> <code>react-router-dom@6.30.6</code> pins '
      '<code>react-router: 6.30.6</code> exactly, so an <code>overrides</code> pin cannot lift you onto 7.18.3, and '
      '<code>react-router-dom</code> at 6.21.0 / 6.30.1 / 6.30.6 plus <code>@remix-run/router@1.23.4</code> (where '
      'v6&rsquo;s matcher actually lives) all return <b>zero</b> advisories from the endpoint <code>npm audit</code> '
      'queries. Census with <code>npm ls react-router</code>, not <code>react-router-dom</code>. '
      '<b>(2) a numeric CVSS gate passes it at 0.0</b>, because OSV carries only a CVSS 4.0 vector and npm&rsquo;s '
      'response reports CVSS-4.0-only advisories as <code>score: 0, vectorString: null</code>. Only the string gate '
      '(<code>--audit-level=high</code>) catches it. A second advisory the same day, <b>CVE-2026-139997</b> '
      '(<code>&ge;6.4.0</code>, fixed 7.18.3), is an open redirect that <b>bypasses the earlier CVE-2026-53669 / '
      'CVE-2026-40181 path normalisation</b> &mdash; two of the four advisories now on 6.x are explicitly bypasses of '
      'previous fixes to the same code path. Honest severity: worst case is SSR route matching on an attacker-supplied '
      'path; in a pure client SPA it degrades to a crafted-link tab hang. '
      '<b>And the fix shipped 95 days before any tool could name it</b> &mdash; 7.18.3 and 8.3.1 both published '
      '2026-08-28, both advisories published 2026-12-01.'}

# ---------- new row 2: Apache Polaris, six catalog-authorization CVEs ----------
nr2 = {'k': 'polaris-six-catalog-authz-cves-dec4',
 'due': 'fixed in <b>1.9.0+</b> &mdash; <b>no 1.8.x backport</b> (Maven Central goes 1.8.0 &rarr; 1.9.0 &rarr; 1.9.1) '
        '&middot; <b>invisible to every scanner</b>: OSV records carry <code>package: null</code> + git ranges, NVD is '
        '<code>Received</code> with <b>no <code>configurations</code> block at all</b> and <b>CVSS 4.0 only</b>',
 't': 'Six catalog-authorization flaws disclosed <b>2026-12-04</b>, all affecting 0.9.0-incubating through 1.8.0. The '
      'two that matter share one root cause worth generalising: <b>the catalog trusted locations read out of the '
      'table&rsquo;s own metadata file over the location it had recorded itself.</b> '
      '<b>CVE-2026-130019</b> (CVSS 4.0 <b>8.7</b>): a principal with write access to one table&rsquo;s <i>storage</i> '
      'could edit that table&rsquo;s <code>metadata.json</code> so it named another table&rsquo;s location, after which '
      'Polaris vended storage credentials scoped to the victim&rsquo;s data &mdash; <b>with default settings and with '
      'per-table STS scoping in use</b>. <b>CVE-2026-129974</b> (4.0 <b>7.7</b>): renaming a table into another '
      'namespace skipped every location check that creation performs, the table kept its old location, and credentials '
      'vended for it <b>stayed valid after the attacker&rsquo;s privileges on the source namespace were revoked</b>. '
      '<b>CVE-2026-130017</b> (6.1): purge and post-commit cleanup deleted paths read out of the table&rsquo;s own '
      'files without checking they were under the table, with the purge task&rsquo;s credential scope also read from '
      'the metadata file &mdash; per-table STS refuses the stray deletes, a bucket-wide role does not. Three more '
      '(CVE-2026-129921, -129962, -130015, all &le;2.3) are location-overlap gaps. '
      '<b>The fixes ARE the breaking changes, so the upgrade is a migration:</b> with the default '
      '<code>ALLOW_UNSTRUCTURED_TABLE_LOCATION=false</code>, operations touching locations outside the namespace now '
      'return <b>HTTP 403</b> and tables that were legal before stop committing; <code>LIST_PAGINATION_ENABLED</code> '
      'defaults <b>true</b>; and the per-version JDBC schema scripts collapse into one idempotent '
      '<code>schema.sql</code> with <code>SCHEMA_VERSION_FALL_BACK_ON_DNE</code> <b>removed</b>, so the database must '
      'already be at the right schema version before 1.9.0 starts. '
      '<b>Also unfixed and uncounted:</b> Polaris vends a <b>container-wide</b> Azure SAS token in every configuration '
      'except ADLS Gen2 with <code>hierarchical=true</code> &mdash; a write grant carries add/write/delete on every '
      'object in the container &mdash; while <code>vended-credentials.md</code> claims the SAS is scoped to the path '
      'prefix. <b>No CVE was filed</b> (it tracks a documented Azure limitation) and the fix, PR #6307, is unreleased.'}

for r in (nr1, nr2):
    print("  [reuse_key] drafting %s" % r['k'])
    adv = LS.reuse_key(r, parent.get('patch', []), 'due', 'similarity')
    assert adv == r['k'], "advisory reused a key: %s" % adv
    led['patch'].append(r)

# ---------- new events ----------
led['events'].append({'k': 'cockroachdb-252-lts-eom-dec17', 'date': '2026-12-17',
 'act': 'Move off v25.2 before the 17th or accept an unpatched line; the lost-write floor is 25.2.28.',
 't': 'CockroachDB <b>v25.2 LTS leaves maintenance support</b> (EOL 2027-12-17). Patches 25.2.10+ are the LTS band; '
      '<b>25.2.0&ndash;25.2.9 already ended 2026-05-12</b>. The sting is the overlap with the 2026-11-18 lost-write '
      'advisories: v25.2 is the line that just absorbed both December fixes, and its floor is <b>25.2.28</b> &mdash; '
      'so the line you must patch to is the line about to stop receiving patches. For contrast v25.4 (25.4.10+) runs '
      'to 2027-05-03 and v26.2 (26.2.7+) to 2027-09-23.'})
led['events'].append({'k': 'fabric-unified-sql-pools-mid-december', 'date': None,
 'act': 'GET and SAVE every inactive custom SQL pool configuration NOW. There is no export API and no day-precise date.',
 't': '<b>TBD (&ldquo;by mid-December 2026&rdquo;, month precision &mdash; Microsoft publishes no day).</b> Fabric '
      'Data Warehouse unifies SQL pools, and at that point <b>previously-submitted INACTIVE custom SQL pool '
      'configurations stop being returned by GET or shown in the UI</b>, and <code>customSQLPoolsEnabled</code> stops '
      'being the flag that surfaces them. <b>The opt-out is a precondition, not a setting:</b> there is no export API, '
      'so the only way to keep one is to read it out of '
      '<code>GET /v1/workspaces/&lt;id&gt;/warehouses/sqlPoolsConfiguration</code> and save it yourself first &mdash; '
      'and the population at risk was created by Microsoft&rsquo;s own documented &ldquo;turn it off but keep it&rdquo; '
      'pattern. <b>The obligation exists on the Fabric Updates Blog only:</b> measured 12-06 across '
      '<code>custom-sql-pools</code>, <code>configure-custom-sql-pools-api</code> and <code>workload-management</code> '
      'in BOTH the HTML and <code>Accept: text/markdown</code> variants &mdash; zero occurrences of '
      '&ldquo;December&rdquo;, zero of &ldquo;unified SQL pools&rdquo;, zero deprecation notices. The API page '
      'documenting the flag being removed is dated 2026-03-24, eight months stale, and the announcement says updated '
      'documentation ships <b>alongside the January rollout</b> &mdash; a month after the deadline it describes. '
      'From January 2027 new workspaces also default to one read-optimized pool with 100% of compute for both SELECT '
      'and non-SELECT work, instead of today&rsquo;s 50/50 split.'})

LS.assert_alias_safe(led['patch'], parent['patch'], 'patch')
LS.assert_alias_safe(led['events'], parent['events'], 'events')
json.dump(led, open('run/led_145_b.json', 'w'))
print("\nevents %d -> %d   patch %d -> %d" % (len(parent['events']), len(led['events']),
                                              len(parent['patch']), len(led['patch'])))
print("alias-safe: no parent key left by omission")
