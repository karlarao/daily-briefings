#!/usr/bin/env python3
"""Edition 144 (2026-12-05) - ledger surgery. Corrections FIRST (the 09-14 rule)."""
import json, re, html, sys, os, datetime
sys.path.insert(0, os.path.abspath('tools/lens'))
import lens_extra as X, patch_rows as PR, ledger_surgery as LS, patch_radar as PRAD

TODAY, ED, PED, PDATE = "2026-12-05", 144, 143, "2026-12-04"
led = json.load(open('run/parent_143.json'))
parent = json.load(open('run/parent_143.json'))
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

# ---- (1) THE LEAD CORRECTION: a 12-04 finding that never reached the board. ----
corr_event('aks-azure-linux-os-guard-retire-dec10', 't',
 'CORRECTED 12-05 &mdash; <b>this row carried a stale pairing that edition 143 identified and then did not '
 'apply.</b> The 12-04 run measured that &ldquo;Windows Server 2019/23H2 stop getting VHD updates&rdquo; happened '
 'three months ago (WS2019 unsupported 2026-03-01, 23H2 2026-05-15) and recorded the finding in the run notes '
 '&mdash; but the row text was never edited, so the board shipped the stale half again in 143. '
 '<b>A correction written down is not a correction applied; re-read the row, not the note.</b> '
 'What is true for 12-10: AKS stops producing node images and shipping <b>security patches</b> for Azure Linux '
 'with OS Guard, and new OS Guard node pools can no longer be created. Images are deleted <b>2027-03-10</b>, '
 'after which scaling, reimage and redeploy fail &mdash; so there is a three-month window where the cluster '
 'looks healthy and is quietly unpatched. Replacement is Azure Container Linux (GA from AKS v1.34, Flatcar-derived, '
 'weekly image updates), which <b>hard-requires Trusted Launch</b> and drops Generation 1 VMs and Pod Sandboxing. '
 'Worth stating about what you give up: OS Guard&rsquo;s headline control, Integrity Policy Enforcement, ran in '
 '<i>audit</i> mode throughout the preview with SELinux <i>permissive</i>, so the enforcement being lost was not '
 'enforcing.', "the 12-04 'stale WS2019 pairing' finding was recorded but never applied to the row")

# ---- (2) Brotli / ClickHouse: an independent lane re-opened it; PRs settle it. ----
_, b = PR.find(led, 'brotli-111497-kev-runtime-wide-scanner-blind')
corr_patch('brotli-111497-kev-runtime-wide-scanner-blind', 'due',
 'KEV date PASSED 2026-11-10 (<b>25d</b>) &middot; forensicTriage: No &middot; <b>NVD primary CVSS 3.1 9.8</b> / '
 '4.0 9.2 &middot; <b>ClickHouse backports CONFIRMED from the pull requests 12-05</b> &middot; no fix on DuckDB 1.4/1.5',
 "day count 23->25; ClickHouse backports confirmed from PRs")
corr_patch('brotli-111497-kev-runtime-wide-scanner-blind', 't',
 'RE-CONFIRMED 12-05 from the pull requests, after an independent lane reached the OPPOSITE conclusion from the '
 'changelogs. Today&rsquo;s Challengers brief reported that 26.11 is &ldquo;the only ClickHouse line where that bump '
 'appears&rdquo;, having grepped <code>CHANGELOG.md</code> and the newest per-patch notes on 26.10, 26.9 and '
 '26.8-LTS for zero hits. Checked against the PRs instead: <b>#127778 &rarr; 26.10 (merged 2026-10-25), '
 '#127777 &rarr; 26.9 and #127775 &rarr; 26.3 (both 2026-10-26)</b>, each titled &ldquo;Bump <code>brotli</code> '
 'from v1.2.0 to v1.2.1&rdquo; and each naming CVE-2026-111497 in its description &mdash; so the fix reached the '
 'maintained lines <b>before</b> the 2026-11-10 KEV date. <b>Why the greps were empty is the reusable part:</b> '
 '<code>CHANGELOG.md</code> records only the release a change FIRST appeared in, and a per-patch changelog records '
 'only its own patch &mdash; so a backport that shipped in an early patch of a line (26.10.3.6, 26.9.26.18, '
 '26.8.35.17, 26.3.61.13) is invisible in both. The lane grepped <code>v26.10.22.17-stable</code>: patch 22 of a '
 'line fixed at patch 3. <b>This is the second consecutive edition where the changelog produced the wrong answer on '
 'this row and the PR list produced the right one.</b> The DuckDB half is unchanged and is the real '
 'no-reachable-fix population &mdash; see <code>duckdb-14-15-stranded-brotli-kev</code>. '
 + X.clip_html(T(b['t']), 1500),
 "an independent lane re-derived the changelog artefact; PRs settle it again")

# ---- (3) LiteLLM: the floor was corrected twice and both were too low AS A RANGE. ----
corr_patch('litellm-40217-kev-due-dec2', 'due',
 'CISA KEV due 2026-12-02 (<b>3d PAST</b>) &middot; SSVC exploitation: active &middot; <b>CORRECTED 12-05: the '
 'remediation is a PIN, not a <code>&gt;=</code> range</b> &middot; first clean build <b>1.100.4</b>, safe range '
 'floor <b>&gt;=1.103.1</b>, current <b>1.112.2</b> &middot; <b>no fix installable on Python 3.9</b>',
 "the >= form of the 12-04 floor admits six vulnerable builds")
corr_patch('litellm-40217-kev-due-dec2', 't',
 'CORRECTED 12-05 &mdash; <b>the third correction to this floor in three days, and the first one that generalises '
 'past LiteLLM.</b> 12-02 put the close at 1.83.11; 12-04 measured per-version against OSV and raised it to '
 '<b>1.100.4</b> (1.83.10 leaves 7 advisories open, 1.83.14 leaves 6). Both were right about the first clean build '
 'and <b>both were wrong as a constraint</b>: <code>litellm&gt;=1.100.4</code> still admits <b>six vulnerable '
 'builds</b>. LiteLLM maintains four parallel maintenance lines and published 1.100.4, 1.101.3, 1.102.2 and 1.103.1 '
 'within 32 minutes of each other on 2026-09-29 as one coordinated drop &mdash; so the <i>pre-fix heads</i> of the '
 'higher lines (1.101.0&ndash;1.101.2, 1.102.0&ndash;1.102.1, 1.103.0) all sort ABOVE 1.100.4 and all still carry '
 'CVE-2026-114612 (privilege escalation to proxy admin via cross-domain salt-key reuse). <b>The <code>&gt;=</code> '
 'operator is itself the defect.</b> Express remediation as a set of per-line floors, or pin: '
 '<code>litellm==1.112.2</code>. Same shape measured independently on the MCP Python SDK, where '
 '<code>mcp&gt;=1.30.0</code> admits 2.0.0&ndash;2.1.1. Interpreter trap unchanged: <code>requires_python</code> '
 'moved to &gt;=3.10 at exactly 1.83.10, so the highest 3.9-installable build is 1.83.9 with 18 advisories open and '
 '<code>pip install -U litellm</code> exits 0.',
 "parallel release lines make the >= floor unsafe; pin instead")

# ---- (4) MongoDB: the clean floor is 7.9.1, not 7.8.0; and Mongoose 8 cannot reach it. ----
corr_patch('mongodb-126837-node-driver-6x-no-fix-mongoose-ceiling', 'due',
 '<b>CORRECTED 12-05: the clean floor is 7.9.1, not 7.8.0</b> &middot; <b>no fix</b> on 6.x / 5.x / 4.x for four of '
 'five driver CVEs &middot; CVE-2026-129929 affects <code>&gt;=0 &lt;7.9.1</code>, i.e. every version ever published '
 '&middot; <code>mongoose@8</code> pins <code>~6.20.0</code> and cannot reach any of them',
 "7.8.0 fixes one CVE; 7.9.1 is the first build clean on all five")
corr_patch('mongodb-126837-node-driver-6x-no-fix-mongoose-ceiling', 't',
 'CORRECTED AND SHARPENED 12-05. <b>Two halves, and the one a reader acts on moved.</b> (1) This row said the fix '
 'was 7.8.0. Measured against the CNA records today, 7.8.0 closes CVE-2026-126837 only; <b>the first build clean on '
 'all five Node driver CVEs is 7.9.1</b> &mdash; CVE-2026-129930 is <code>&lt;7.9.1</code> and CVE-2026-129929 '
 '(NUL-byte injection into SASL PLAIN) is <code>&gt;=0 &lt;7.9.1</code>, every version ever published. (2) Edition '
 '143 corrected this row to say the ceiling was &ldquo;half wrong&rdquo; because <code>mongoose@latest</code> (9.13.2) '
 'pins <code>~7.9</code> and does reach a clean driver. That is true and nearly useless: <b>Mongoose 8 pins '
 '<code>~6.20.0</code></b> &mdash; which cannot reach even 6.22.0 &mdash; Mongoose 7 pins an exact 5.9.2, Mongoose 6 '
 'an exact 4.17.2, and <b>Mongoose&rsquo;s own version-support page tells readers to run 8.x</b> (&ldquo;all new '
 'features, improvements, and bug fixes are delivered to 8.x&rdquo;) while its 8.x support commitment expired '
 '2026-02-01. So the only route to a non-vulnerable driver is the 8&nbsp;&rarr;&nbsp;9 <i>major</i> ODM upgrade. '
 '<b>An ODM&rsquo;s dependency range is now the binding security constraint, not the vendor&rsquo;s patch schedule</b> '
 '&mdash; and no scanner models a parent package&rsquo;s range as the thing standing between you and a published, '
 'free, same-ecosystem fix. <code>npm audit</code> and <code>api.osv.dev</code> both return clean at 6.20.0. '
 'Separately resolved: the cross-user pool-desync CVE-2026-119179 <b>is</b> remediated by deleting the '
 '<code>timeoutMS</code> option &mdash; 6.22.0&rsquo;s entire changelog is &ldquo;make timeoutMS a no-op&rdquo;, the '
 'vulnerable branch in <code>Connection.sendWire</code> is still in the tree and merely unreachable, and NODE-7929 '
 '(which specified actually closing the socket) was closed <b>Duplicate</b> with no fix version.',
 "clean floor is 7.9.1; Mongoose 8 cannot reach it and the vendor recommends 8.x")

# ---- (5) Day-count / status refreshes on the past-due KEV rows. ----
for key, due, why in [
 ('apache-axis-90436-kev-no-fix-will-ever-exist',
  'KEV due 2026-11-21 (<b>14d PAST DUE</b>) &middot; forensicTriage: Yes &middot; <b>no fix will ever ship</b> '
  '&mdash; re-measured 12-05: Maven Central holds exactly one version, <b>1.4 from 2006-04-23</b>, and '
  '<code>archive.apache.org/dist/axis/axis/java/</code> likewise &middot; the fault is unsafe reflection triggered '
  'by a crafted SOAP <b>fault</b>, so it arrives in a RESPONSE to your outbound call',
  "day count 11->14; re-measured the single-artifact finding"),
 ('apache-roller-129448-unauth-deser-xmlrpc-kev',
  'KEV due 2026-11-23 (<b>12d PAST DUE</b>) &middot; forensicTriage: Yes &middot; <b>CORRECTED 12-05: the real floor '
  'is 6.1.8 (2026-12-02), NOT the KEV-named 6.1.6</b> &mdash; 6.1.6 still carries the 15 CVEs the PMC fixed in '
  '6.1.7, including a second deserialization RCE where Roller&rsquo;s own XML-RPC CLIENT deserializes objects out of '
  'a weblog-ping response &middot; <code>api.osv.dev</code> returns zero records for the project',
  "the KEV-named fix is 15 CVEs short; floor is 6.1.8"),
 ('puppet-115731-kev-report-deser-rce-three-identities',
  'CISA KEV due 2026-12-01 (<b>4d PAST</b>) &middot; forensicTriage: No &mdash; still a PATCH obligation '
  '&middot; NVD 3.1 9.9 / vendor 4.0 9.4 &middot; <b>no fix reachable on any public channel</b>: re-measured 12-05 '
  'by two lanes independently &mdash; the <code>puppet</code> gem stops at 8.10.0 (2024-10-22), '
  '<code>yum.puppet.com/puppet8/el/9/x86_64/</code> tops out at <code>puppet-agent-8.10.0-1</code> and '
  '<code>yum.puppet.com/puppet9/</code> <b>404s</b> &middot; CISA files it under Perforce / Puppet ENTERPRISE, a '
  'commercial product, so the named 8.22.2 / 9.1.3 are licence-gated',
  "day count 3->4; the yum channel 404 confirms the licence gate"),
 ('tomcat-133325-newest-build-on-every-line-is-the-affected-one',
  '<b>no fix build on ANY supported line, 22 days after disclosure</b> &middot; re-measured 12-05: '
  '<code>downloads.apache.org</code> tops out at 11.0.29 / 10.1.62 / 9.0.124 and Maven Central '
  '<code>tomcat-catalina</code> at 11.0.29 &middot; all three security pages still label 11.0.30 / 10.1.63 / 9.0.125 '
  '&ldquo;not yet released&rdquo; &middot; <b>vendor interim remediation: put cluster channels back on TLS 1.2</b>',
  "day count 13->22; fix builds still unpublished"),
 ('gpustack-102895-kev-exploited-unauth-admin-gpu-clusters',
  'CISA KEV due 2026-11-12 (<b>23d PAST</b>) &middot; forensicTriage: Yes &mdash; triage overdue &middot; CVSS 9.8 '
  '&middot; <b>the KEV-named and OSV-named fix (2.2.0 / 2.2.2) is at least 18 advisories short</b>: measured 12-05, '
  '<code>api.osv.dev</code> holds only 3 of ~22, while v2.3.0/v2.3.1 name 8 and 10 GHSAs &middot; real floor '
  '<b>2.3.1</b> plus <code>force_auth_localhost=true</code>',
  "day count 22->23; the KEV-named fix is 18 advisories short"),
]:
    corr_patch(key, 'due', due, why)

print("corrections applied:", len(C))
for k, w in C: print("   -", k, "|", w)
json.dump(led, open('run/ledger_144_wip.json','w'), ensure_ascii=False)
json.dump([k for k, _ in C], open('run/corr_keys.json','w'))
