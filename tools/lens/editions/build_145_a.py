#!/usr/bin/env python3
"""Edition 145 (2026-12-06) stage A - ledger surgery. Corrections FIRST (the 09-14 rule).

Most drafted corrections were DROPPED on the probe (the 09-17/10-08 rule): the board
already carried the right Axis mechanism, the right Snowsight date, separate Spring
Framework vs Spring Security rows, and the 12-03 React Native retraction. What survives
is listed in C[] and every entry was measured against the row, not against the notes.
"""
import json, re, html, sys, os, datetime
sys.path.insert(0, os.path.abspath('tools/lens'))
import lens_extra as X, patch_rows as PR, ledger_surgery as LS, patch_radar as PRAD

TODAY, ED, PED, PDATE = "2026-12-06", 145, 144, "2026-12-05"
led = json.load(open('run/parent_144.json'))
parent = json.load(open('run/parent_144.json'))
B0 = {k: len(v) for k, v in led.items() if isinstance(v, list)}
def T(t): return re.sub(r'<[^>]+>', '', html.unescape(str(t or '')))
def ev(k):
    for r in led['events']:
        if r['k'] == k: return r
    raise SystemExit("no event " + k)

C = []
def corr_patch(key, field, val, why):
    PR.setfield(led, key, field, val); C.append((key, why))
def corr_event(key, field, val, why):
    ev(key)[field] = val; C.append((key, why))

# ---- (1) LEAD CORRECTION: the board carried a published fix floor that cannot be true.
_, m = PR.find(led, 'mongo-node-srv-redirect-126837-no-6x-backport')
corr_patch('mongo-node-srv-redirect-126837-no-6x-backport', 'due',
 'npm clean floor <b>7.9.1</b> (not the 7.8.0 the advisory names) &middot; '
 '<b>Java real floor 5.15.0, NOT the 5.13.0 the CVE record states</b> &middot; 5.16.0 for the POJO RCE &middot; '
 'no 6.x backport &middot; OSV 404s the CVE; <code>npm audit</code>/<code>osv-scanner</code>/<code>govulncheck</code> clean',
 "board carried the advisory's impossible Java floor (5.13.0) and the npm 7.8.0 floor; both corrected")
corr_patch('mongo-node-srv-redirect-126837-no-6x-backport', 't',
 'CORRECTED 12-06 &mdash; <b>this row repeated a published fix floor that is arithmetically impossible, and the '
 'error was the vendor&rsquo;s, not ours.</b> The row read &ldquo;Java (CVE-2026-129932, fixed 5.13.0)&rdquo;, '
 'copied faithfully from the CVE record and NVD, which both bound the flaw at &ldquo;3.6.0 &rarr; &lt;5.13.0&rdquo;. '
 'But <b>5.13.0 reached Maven Central on 2026-09-25, a month before the ticket was opened (2026-10-21)</b>, and '
 'MongoDB&rsquo;s own JAVA-6347 says it was <i>&ldquo;reproduced on main (5.14.0-SNAPSHOT)&rdquo;</i> with '
 '<code>fixVersion 5.15.0</code>. Today&rsquo;s lane also found the likely source of the vendor&rsquo;s error: '
 'JAVA-6235, which shipped the <code>srvAllowedHostsSuffix</code> option, <i>is</i> 5.13.0 &mdash; and JAVA-6347 '
 'states outright that JAVA-6235 and JAVA-6307 &ldquo;do not address this, as they validate the same raw string&rdquo;. '
 '<b>So anyone who remediated to the advertised version is still exposed and believes they are done.</b> '
 'The mechanism is a parser disagreement that TLS does not help with: <code>resolveHostFromSrvRecords</code> '
 'validates the raw SRV target against the parent domain, then <code>ServerAddress</code> treats a leading '
 '<code>[</code> as an IPv6 literal and keeps only the bracketed text, so a forged record passes validation and the '
 'client connects to the attacker&rsquo;s host <b>and verifies the certificate against that host</b>. MongoDB&rsquo;s '
 'repro records application writes reaching the substituted host and PLAIN credentials being sent to it. '
 'The npm half moved too: the clean floor is <b>7.9.1</b>, because CVE-2026-129929 (NUL-byte injection into SASL '
 'PLAIN credentials) is bounded <code>{"version":"0","lessThan":"7.9.1"}</code> &mdash; literally every version ever '
 'published &mdash; while the 9.1 SRV bug is fixed at 7.8.0, so <b>patching by severity lands you on 7.8.0 and short '
 'of the floor</b>. And a transitive pin blocks it on a FIRST-PARTY package: the MongoDB Spark Connector pins '
 '<code>mongodb-driver-sync</code> to <code>[5.1.1,5.1.99)</code> in both the current <code>_2.13</code> 11.2.0 and '
 '<code>_2.12</code> 10.7.0 POMs, and the newest 5.1.x is 5.1.4. '
 '<b>Mongoose moved in the right direction:</b> 9.13.0 and 9.13.2 now pin <code>~7.9</code> and resolve the fixed '
 '7.9.1, so the blocker survives only on the 8.x line, which still pins <code>~6.20.0</code> and cannot reach 7.x at '
 'all. ' + X.clip_html(T(m['t']), 1100),
 "Java floor 5.13.0 -> 5.15.0/5.16.0; npm floor 7.8.0 -> 7.9.1; Spark Connector pin; mongoose 9 moved to ~7.9")

# ---- (2) Tomcat: day count was wrong and the vulnerable value is the vendor's DEFAULT.
_, tc = PR.find(led, 'tomcat-133325-newest-build-on-every-line-is-the-affected-one')
corr_patch('tomcat-133325-newest-build-on-every-line-is-the-affected-one', 'due',
 '<b>no fix build on ANY supported line, 17 days after public disclosure</b> (reported 11-16, public 11-19) &middot; '
 're-measured 12-06: <code>downloads.apache.org</code> tops out at 11.0.29 / 10.1.62 / 9.0.124, Maven Central '
 '<code>tomcat-catalina</code> at 11.0.29 (metadata lastUpdated 2026-11-14) &middot; '
 '<b>the vulnerable value is the DEFAULT</b> &mdash; set <code>pskProtocol="TLSv1.2"</code> today',
 "day count said 22 days after disclosure; public disclosure was 11-19, so 17")
corr_patch('tomcat-133325-newest-build-on-every-line-is-the-affected-one', 't',
 'SHARPENED 12-06 &mdash; <b>two things this row did not say, and the second one closes a loop.</b> '
 'First, the precision: the advisory is <b>not</b> unpublished. Full details went public <b>2026-11-19</b> '
 '(reported 11-16); it is the <i>fix builds</i> 11.0.30 / 10.1.63 / 9.0.125 that are still missing, 17 days on, with '
 'all three security pages heading their fix sections &ldquo;not yet released&rdquo;. '
 'Second, and this is the part that makes it a trap rather than a gap: <b>Tomcat&rsquo;s own config reference states '
 'that <code>pskProtocol</code> &ldquo;permitted values are TLSv1.2 and TLSv1.3. The default is TLSv1.3&rdquo;</b> '
 '&mdash; so the vulnerable configuration is what you get by not choosing. And <b>11.0.29 deprecated '
 '<code>EncryptInterceptor</code> &ldquo;in favour of&rdquo; channel TLS-PSK</b>, i.e. following the release&rsquo;s '
 'own advice moves you onto the default-vulnerable path. ASF policy is that &ldquo;binary patches are never '
 'provided&rdquo;; the fix commits are public (<code>2e6c85ba</code> / <code>8dcddccc</code> / <code>8dac862e</code>) '
 'if you build from source. One accidental control worth knowing: <b>Spring Boot 4.1.3 and 4.2.0 both manage '
 '<code>tomcat.version</code> at 11.0.27</b>, below the 11.0.28&ndash;11.0.29 affected window, and Boot 3.5.16 pins '
 '10.1.55 &mdash; so an embedded-Tomcat app is not exposed while a standalone estate that applied the 2026-11-13 '
 'security release is. <b>Currency created the exposure and a conservative framework pin is the accidental '
 'mitigation.</b> ' + X.clip_html(T(tc['t']), 1000),
 "the vendor's default IS the vulnerable value; 11.0.29 deprecated EncryptInterceptor in its favour")

# ---- (3) Brotli: submodule SHA is stronger evidence than the PR list, and the PR lies too.
_, br = PR.find(led, 'brotli-111497-kev-runtime-wide-scanner-blind')
corr_patch('brotli-111497-kev-runtime-wide-scanner-blind', 'due',
 'KEV date PASSED 2026-11-10 (<b>26d</b>) &middot; forensicTriage: No &middot; <b>NVD primary CVSS 3.1 9.8</b> / '
 '4.0 9.2 &middot; <b>ClickHouse fix VERIFIED 12-06 by the <code>contrib/brotli</code> submodule SHA at each tag</b> '
 '&middot; real no-fix population is <b>DuckDB 1.5.x</b>, patched only in 2.0.1',
 "day count 25->26; evidence upgraded from the PR list to the submodule pin; no-fix narrowed to DuckDB 1.5")
corr_patch('brotli-111497-kev-runtime-wide-scanner-blind', 't',
 'VERIFIED 12-06 FROM THE SUBMODULE PIN, which is stronger evidence than the PR list this row relied on &mdash; '
 'and the PR list turns out to be misleading in its own right. Today&rsquo;s lane read <code>contrib/brotli</code> '
 'at each tag: <code>2d9c9b6&hellip;</code> is <code>ClickHouse/v1.2.1</code> (patched) and is the pin at '
 '<b>v26.11.1.2942, v26.10.3.7, v26.9.27.3, v26.8.36.3-lts and v26.3.62.3-lts</b>, while the preceding release on '
 'each line pins a vulnerable commit. <b>The fix is on both LTS lines.</b> '
 '<b>The new and reusable finding: the upgrade floor is the release TAG, not the PR&rsquo;s &ldquo;Version info&rdquo; '
 'line.</b> PR #127419 records the backports as landing in 26.10.3.6, 26.9.26.18, 26.8.35.17 and 26.3.61.13 &mdash; '
 'and <b>three of those four strings exist as neither a git tag nor a package</b>, because <code>git describe</code> '
 'counts commits <i>after</i> the last tag, so for 26.9 / 26.8 / 26.3 the figure sits between two releases and the '
 'containing build is the <b>next</b> tag. The package repo also carries 26.3.61.6, 26.8.35.10 and 26.9.26.11 dated '
 '2026-10-25 with no git tag and no GitHub release at all, which is why a tag-driven audit sees a hole exactly where '
 'the fix is. <b>The real no-reachable-fix population is DuckDB, and it narrowed:</b> 1.5.6 and 2.0.0 return 0 on the '
 'decoder-symbol test (validated against upstream controls: 0 at v1.2.0, 1 at v1.2.1) while 2.0.1 and <code>main</code> '
 'return 1 &mdash; so the supported 1.5 line, documented as supported to <b>2027-03-01</b> and with nothing shipped '
 'since 2026-09-28, has <b>no fix</b>, and 1.4 LTS went unsupported 2026-11-17. The only patched build is 2.0.1, a '
 'major-version jump. Also worth recording: <b>ClickHouse&rsquo;s own security changelog has exactly one 2026 entry '
 'and never mentions this CVE</b> &mdash; it reached five lines through a submodule bump recorded only in PRs, which '
 'is the shape that defeats a vendor security page. ' + X.clip_html(T(br['t']), 900),
 "evidence upgraded to submodule SHA; 'the floor is the tag, not the PR version line'; DuckDB 1.5 is the no-fix line")

# ---- (4) Oracle Secure Backup: Oracle closed the advisory, so no CSPU will carry it.
_, pp = PR.find(led, 'php2shell-two-kev-rce-no-81-fix')
corr_patch('php2shell-two-kev-rce-no-81-fix', 'due',
 '<b>KEV due 2026-10-29 (38d PAST DUE)</b> &middot; <b>forensicTriage: Yes</b> &middot; SSVC exploitation: active '
 '&middot; filed under vendor &ldquo;PHP Group&rdquo;, not Oracle &middot; '
 '<b>Oracle: &ldquo;No further patches are planned&rdquo; (Rev 3, 11-06) &mdash; the Dec CSPU will NOT carry it</b> '
 '&middot; no fix at all on Oracle Secure Backup 18.1 and earlier, or PHP 8.1 and earlier',
 "day count 34->38; Oracle closed the advisory; OSB 18.1 and earlier have no fix at all")
corr_patch('php2shell-two-kev-rce-no-81-fix', 't',
 'SHARPENED 12-06 with the two facts that decide what a reader can actually do. '
 '<b>(1) Oracle has closed this advisory in writing, so waiting for a monthly drop is futile.</b> Rev 3 on '
 '2026-11-06 <i>removed</i> the sentence &ldquo;The Security Alert advisory will continue to be updated as additional '
 'product patches become available&rdquo; and replaced it with <b>&ldquo;No further patches are planned for inclusion '
 'in this advisory.&rdquo;</b> Oracle&rsquo;s CVE-to-advisory map attributes both CVEs to exactly one advisory, so '
 '<b>the 2026-12-15 CSPU will not pick this up</b> &mdash; the Security Alert patch, filed under the <b>Database</b> '
 'Patch Availability Document, is the only route. '
 '<b>(2) On Oracle Secure Backup 18.1 and earlier there is no fix at all.</b> The alert&rsquo;s own eligibility rule '
 'is that patches are provided only for releases under Premier or Extended Support, and the Lifetime Support Policy '
 'table <b>effective 2026-12-04 has no 19.1 row for Oracle Secure Backup</b> &mdash; its newest is <b>18.1, GA Dec '
 '2019, Premier Support ended Jul 2025, Extended Support &ldquo;Not Available&rdquo;</b>. So the remediation below '
 '18.1 is a product upgrade onto a release the support table does not yet list. '
 '<b>Severity correction, both halves:</b> only one of the pair is a 9.8. NVD rates CVE-2026-109618 at <b>9.8</b> but '
 'CVE-2026-109619 at <b>8.1</b> (AC:H); PHP&rsquo;s CNA scores both 9.2 under CVSS 4.0; Oracle&rsquo;s matrix says '
 '9.8. Both are <code>PR:N/UI:N</code>, so &ldquo;unauthenticated&rdquo; holds throughout &mdash; what moves is '
 'attack complexity, and <b>a gate thresholded at 9.5 catches one of the two</b>. '
 + X.clip_html(T(pp['t']), 1100),
 "'No further patches are planned'; OSB 18.1 no fix; 109619 is 8.1 on NVD not 9.8")

# ---- (5) GPUStack: the hedge resolved, and the interpreter is the upgrade.
_, gp = PR.find(led, 'gpustack-102895-kev-exploited-unauth-admin-gpu-clusters')
corr_patch('gpustack-102895-kev-exploited-unauth-admin-gpu-clusters', 'due',
 'CISA KEV due 2026-11-12 (<b>24d PAST</b>) &middot; forensicTriage: Yes &mdash; triage overdue &middot; CVSS 9.8 '
 '&middot; <b>re-measured 12-06: 21 of the project&rsquo;s 22 advisories require a version ABOVE the KEV-named '
 '2.2.0</b> (the earlier &ldquo;at least 18&rdquo; resolved) &middot; real floor <b>2.3.1</b> plus '
 '<code>force_auth_localhost=true</code> &middot; <b>2.3.1 needs Python &ge;3.11</b>',
 "day count 23->24; 'at least 18 advisories short' resolved to a measured 21 of 22")
corr_patch('gpustack-102895-kev-exploited-unauth-admin-gpu-clusters', 't',
 'RE-MEASURED 12-06 and the hedge this row carried is resolved: the repo publishes <b>22 advisories across three '
 'pages and 21 of the 22 require a version above the KEV-named 2.2.0</b> &mdash; 2 fixed in 2.2.2, 8 in 2.3.0 and '
 '<b>11 in 2.3.1</b>, of which 2 are Critical (<code>GHSA-33f6-vcmh-2xfm</code>, CVSS 9.0, '
 '<code>owner_principal_id</code> mass-assignment cross-tenant publish; <code>GHSA-gjf9-3p3r-9h9c</code>, CVSS 9.1, '
 'server-side execution of repository Python during model-config evaluation, <i>before the model ever serves '
 'inference</i>). CISA&rsquo;s <code>requiredAction</code> names no version at all; the only fix version in the chain '
 'comes from the linked GHSA, which says 2.2.0. '
 '<b>The interpreter is the upgrade, not the package:</b> PyPI metadata shows 2.2.2/2.2.3/2.3.0 declaring '
 '<code>&lt;3.13,&gt;=3.10</code> and <b>2.3.1 declaring <code>&lt;3.13,&gt;=3.11</code></b>, so on Python 3.10 '
 '<code>pip install -U gpustack</code> resolves 2.3.0, exits 0 and leaves those 11 open &mdash; and because every '
 'published version pins <code>&lt;3.13</code>, on 3.13 or newer nothing installs at all. '
 '<b>A scanner sees 3 of 22:</b> an OSV query for <code>PyPI/gpustack</code> returns exactly the three that carry CVE '
 'ids, and three of four advisory pages read in full state &ldquo;No known CVE&rdquo;, including both 2.3.1 Criticals. '
 + X.clip_html(T(gp['t']), 800),
 "21 of 22 measured; interpreter floor moves at the fixing build; scanner sees 3 of 22")

# ---- (6) React Native: the date did not hold.
corr_event('react-native-089-spm-default-dec7', 't',
 'RE-MEASURED 12-06 &mdash; <b>0.89.0 has not published, so tomorrow&rsquo;s date is a target, not an event.</b> '
 'npm <code>latest</code> is still <b>0.88.1</b> and <code>next</code> is <b>0.89.0-rc.5, published 2026-12-03</b> '
 '&mdash; the sixth RC since rc.0 on 11-05, with no final tag in the release feed. The releases table does carry '
 '0.89.x with branch cut 2026-11-02 and release date 2026-12-07, status <b>&ldquo;Future&rdquo;</b>, so the date is '
 'vendor-published; a schedule field states intent. <b>The 12-03 retraction below still stands and today confirms it '
 'independently:</b> the 0.89 changelog&rsquo;s Breaking section contains no SwiftPM-default switch. What 0.89 ships '
 'is a <code>react-native spm</code> CLI that makes adoption one-way per project &mdash; '
 '<code>spm add --deintegrate</code> keeps the Podfile but makes <code>pod install</code> error, reversible with '
 '<code>react-native spm deinit</code>. When it does ship, <b>0.86.x goes Unsupported</b>. '
 + X.clip_html(T(ev('react-native-089-spm-default-dec7')['t']), 1300),
 "0.89.0 not published: latest 0.88.1, next 0.89.0-rc.5; the date is a target")

json.dump(led, open('run/led_145_a.json', 'w'))
print("stage A: %d corrections" % len(C))
for k, why in C: print("   %-62s %s" % (k[:62], why))
print("section sizes unchanged:", {k: len(led[k]) for k in B0} == B0)
