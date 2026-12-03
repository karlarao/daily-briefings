#!/usr/bin/env python3
"""Oracle Competitive Lens - edition 142 (2026-12-03).

Build order is the 09-14 rule: corrections to the LEDGER first, then
retirement, then new rows, then section generation, then guards.
"""
import json, re, html, sys, os, datetime, collections
sys.path.insert(0, os.path.abspath('tools/lens'))
import lens_guard as G, lens_extra as X, lens_links as L
import events_table as ET, patch_radar as PRAD, longitudinal as LG
import patch_rows as PR, ledger_surgery as LS

TODAY, ED, PED = "2026-12-03", 142, 141
TD = datetime.date.fromisoformat(TODAY)
SP = os.path.dirname(os.path.abspath(__file__))

src = open('lens/index.html', encoding='utf-8').read()
m = re.search(r'<script type="application/json" id="lensLedger">(.*?)</script>', src, re.S)
led = json.loads(m.group(1))
assert led['date'] == '2026-12-02' and led['edition'] == PED
parent = json.loads(m.group(1))                       # pristine copy for guards
B0 = {k: len(v) for k, v in led.items() if isinstance(v, list)}
corpus = L.mine_briefs('tools/ledger/briefs')
print("parent ledger:", B0, "| mined links:", len(corpus))

def T(t): return re.sub(r'<[^>]+>', '', html.unescape(str(t or '')))
def ev(k):
    for r in led['events']:
        if r['k'] == k: return r
    raise SystemExit("no event " + k)

# ============================================================ 1. CORRECTIONS
# Each rewrites prose only; no date field moves today. setfield REPLACES a
# field, so every marker already in it is carried forward (12-02 lesson).
C = []
def correct(sec, key, field, val, why):
    row = PR.find(led, key)[1] if sec == 'patch' else ev(key)
    PR.setfield(led, key, field, val) if sec == 'patch' else row.__setitem__(field, val)
    C.append((key, why))

# (1) THE LEAD. Measured from the backport PRs + per-ref source greps.
_, b = PR.find(led, 'brotli-111497-kev-runtime-wide-scanner-blind')
correct('patch', 'brotli-111497-kev-runtime-wide-scanner-blind', 'due',
    'KEV date PASSED 2026-11-10 (<b>23d</b>) &middot; forensicTriage: No &middot; '
    '<b>NVD primary CVSS 3.1 9.8</b> / 4.0 9.2 &middot; <b>CORRECTED 12-03: the ClickHouse '
    'half of the 12-02 enrichment was WRONG</b> &middot; no fix on DuckDB 1.4/1.5',
    "ClickHouse backport measured; day count 22->23")
correct('patch', 'brotli-111497-kev-runtime-wide-scanner-blind', 't',
    'CORRECTED 12-03 &mdash; <b>this row\'s own 12-02 enrichment was wrong about ClickHouse, '
    'and the reason generalises.</b> It recorded &ldquo;ClickHouse bumped brotli to 1.2.1 on '
    '26.11 only &mdash; 26.10, 26.9 and both LTS lines carry &le;1.2.0&rdquo;. Measured today from '
    'the pull requests rather than the changelog: PR #127419 (master, 2026-10-25) was '
    'backported as #127775&ndash;#127778 and shipped in <b>26.10.3.6, 26.9.26.18, 26.8.35.17 and '
    '26.3.61.13</b> in late October &mdash; every supported line, before the KEV date. '
    '<b>The &ldquo;26.11 only&rdquo; reading was a CHANGELOG ARTEFACT</b>: that file records only the '
    'release a change first appeared in, so a backport to a release branch is invisible in it. '
    'The rule: for a patch-train project, read the PR\'s backport list, never the aggregated '
    'changelog. The 11-24 note on this row had it right from the submodule SHA and the 12-02 '
    'enrichment regressed it. What survives unchanged is the DuckDB half, and it is the real '
    'no-reachable-fix population &mdash; see <code>duckdb-14-15-stranded-brotli-kev</code>: the '
    'fix symbol is present at v2.0.1 and absent at v2.0.0, v1.5.6 and v1.4.5, while 1.5 is '
    'documented supported to 2027-03-01. ' + X.clip_html(T(b['t']), 2400),
    "the 12-02 ClickHouse enrichment was a changelog artefact")

correct('events', 'react-native-089-spm-default-dec7', 't',
    'CORRECTED 12-03 &mdash; <b>the headline claim was never on a React Native surface.</b> This row '
    'read &ldquo;React Native 0.89 makes Swift Package Manager the iOS default, with CocoaPods as an '
    'opt-out Meta plans to remove later&rdquo;. Today\'s lane read the 0.89 RC changelog, the support '
    'table and the 0.87/0.88 release posts: there is <b>no &ldquo;SwiftPM is default&rdquo; entry '
    'anywhere</b>, and 0.87 and 0.88 still call SwiftPM experimental. What the 0.89 changelog does '
    'carry is SwiftPM <i>fixes</i> plus a hard error: <code>pod install</code> now fails on an app '
    'converted to SwiftPM, reversible with <code>react-native spm deinit</code>. The real 0.89 '
    'breakers are different and worth the row on their own: '
    '<code>@react-native/community-cli-plugin</code> is no longer auto-detected and must be in '
    'devDependencies, <code>assets-registry</code> is removed, and Android drops '
    '<code>bridgelessEnabled</code>/<code>fabricEnabled</code>/<code>turboModulesEnabled</code>. '
    'Date holds (release scheduled 2026-12-07, 0.89.0-rc.5 published today, stable still 0.88.1); '
    'the <i>consequence</i> was ours, not Meta\'s. 0.86.x leaves support with 0.89 and the schedule '
    'page names no Unsupported date.',
    "no SwiftPM-default entry exists on any RN surface")

correct('events', 'cocoapods-trunk-read-only-dec2', 't',
    'CORRECTED 12-03 &mdash; <b>&ldquo;permanently read-only&rdquo; is not proven and the write path was '
    'still live after the date.</b> The Specs commit feed shows four <code>[Add]</code> commits on '
    '2026-12-02 up to <b>15:59:53Z</b> and a <code>[Delete]</code> committed by CocoaPodsBot at '
    '<b>2026-12-03 07:53Z</b>, so deletion demonstrably still works. The vendor\'s own surfaces '
    'disagree: <code>cocoapods.org</code> says trunk &ldquo;is now read-only&rdquo; while '
    '<code>blog.cocoapods.org</code> still banners &ldquo;is moving to be read-only &hellip; there are '
    '2 months to go&rdquo; and the authoritative plan post still reads &ldquo;I <i>will</i> switch&rdquo; '
    'and adds &ldquo;these dates are not set in stone&rdquo;. Nobody pushed a podspec, so rejection of '
    'new pods is <b>untested</b> rather than confirmed. Existing builds keep resolving through the CDN '
    'either way. The generalisable half: <b>test the write path, not the announcement surface</b> '
    '&mdash; one commit feed settled what three prose pages could not.',
    "Specs feed shows writes after the read-only date")

print("\ncorrections applied:", len(C))
for k, w in C: print("   -", k, "|", w)

# ========================================================== 2. ENRICHMENTS
# Today's lanes sharpened rows already on the board. Enrich in place on the
# existing key; never mint a fresh slug for a tracked story (09-09 rule).
E = []
def enrich(key, prefix, extra_due=None):
    row = PR.find(led, key)[1]
    PR.setfield(led, key, 't', prefix + ' ' + X.clip_html(T(row['t']), 1700))
    if extra_due: PR.setfield(led, key, 'due', extra_due)
    row['_touched'] = True
    E.append(key)

enrich('puppet-115731-kev-report-deser-rce-three-identities',
  'ENRICHED 12-03 &mdash; <b>the KEV clock ran out yesterday and the named fix is on no public '
  'artifact.</b> NVD gives the floors as puppet &lt;8.22.2 and &lt;9.1.3 (plus Puppet Enterprise '
  '&lt;2023.8.13 and &lt;2025.12.1), and the <code>puppet</code> gem on RubyGems stops at '
  '<b>8.10.0, published 2024-10-22</b> &mdash; so neither named version exists where a Ruby '
  'toolchain would look for it. <code>api.osv.dev</code> returns &ldquo;Vulnerability not found&rdquo; '
  'for the id outright. The community fork <code>openvox</code> is at 9.5.0 (2026-11-19) and its '
  'changelog names no CVE, so whether it is affected is unknown. forensicTriage is <b>No</b>, so '
  'this stays a PATCH obligation &mdash; and the patch is the part that is missing. An '
  'autosigning CA turns it from &ldquo;any signed agent&rdquo; into unauthenticated. <b>no fix</b> '
  'on any public RubyGems artifact; vendor-channel packages were not checked.',
  'CISA KEV due 2026-12-02 (<b>1d PAST</b>) &middot; forensicTriage: No &mdash; still a PATCH '
  'obligation &middot; NVD 3.1 9.9 / vendor 4.0 9.4 &middot; <b>no fix</b> reachable: the named '
  '8.22.2 / 9.1.3 are on no public RubyGems artifact (newest gem 8.10.0, 2024)')

enrich('litellm-59822-mcp-auth-bypass-kev',
  'ENRICHED 12-03 &mdash; <b>a sibling KEV entry on the same product came due yesterday, and its '
  'advisory names three different fix versions, none of which closes the chain.</b> '
  'CVE-2026-40217 (guardrail sandbox escape to RCE) was added to KEV 2026-11-18, due '
  '<b>2026-12-02</b>, forensicTriage: No. Its GHSA sets &ldquo;Patched versions&rdquo; to 1.83.10, '
  'says in prose &ldquo;Fixed in 1.83.11&rdquo;, and tags <code>v1.83.10-stable</code> &mdash; while the '
  'companion records put the privilege-escalation chain\'s close at <b>1.83.14</b> '
  '(CVE-2026-47101, keys minted beyond the caller\'s role, &ldquo;prior to 1.83.14&rdquo;). So a reader '
  'who did exactly what the advisory says is still exposed. Two further traps: every build from '
  '1.83.10 through 1.92.x caps at Python <code>&lt;3.14</code>, so a 3.14 environment cannot install '
  'the patch at all (first 3.14-capable line is 1.93.0), and on Python &le;3.9 '
  '<code>pip install -U litellm</code> resolves a vulnerable &le;1.83.9 and exits 0. Upgrading does '
  'not evict an attacker who already created an admin, guardrail or callback.')

enrich('tomcat-133325-newest-build-on-every-line-is-the-affected-one',
  'RE-MEASURED 12-03 &mdash; <b>still no published fix build, 14 days after disclosure.</b> '
  '<code>downloads.apache.org/tomcat/tomcat-11/</code> lists only v11.0.29 and tomcat-10 tops out at '
  'v10.1.62, while both security pages name 11.0.30 and 10.1.63 as the fixes and label them '
  '&ldquo;not yet released&rdquo;. The exposure is narrow and worth stating so nobody over-reacts: '
  'clustering with TLS-PSK on TLS 1.3, where an unauthenticated node can join. The vendor\'s own '
  'interim mitigation is to put the cluster back on <b>TLS 1.2</b>, which is available today and is '
  'the actual remediation until a build exists. <b>no fix</b> build published.')

enrich('mongodb-126837-node-driver-6x-no-fix-mongoose-ceiling',
  'RE-MEASURED 12-03 &mdash; <b>the ODM ceiling held through another Mongoose release.</b> '
  '<code>mongoose@8.24.12</code>, published <b>2026-12-01</b>, still pins '
  '<code>mongodb@~6.20.0</code>, as do 8.24.10 and 8.24.11 &mdash; so a Mongoose 8 app still cannot '
  'reach the driver 7.8.0 that fixes the CVSS 9.1 SRV redirect, and the tilde cannot even reach the '
  '6.22.0 that exists on the driver\'s own <code>6x</code> dist-tag. Mongoose 9.12.2&ndash;9.13.2 pin '
  '<code>~7.8</code>/<code>~7.9</code> with <code>latest</code> at 9.13.2, but that line needs Node '
  '&ge;20.19 against &ge;16.20.1 for 8.x, so the remedy is a runtime bump as well as a major ODM '
  'upgrade. Re-confirmed scanner blindness: <code>api.osv.dev</code> returns <code>{}</code> for '
  '<code>mongodb@6.20.0</code> on npm, so an OSV-backed gate cannot separate an unpatched 6.20.x '
  'from a patched 7.9.1. <b>no fix</b> for Mongoose 8 without the major upgrade.')

enrich('istio-sec-2026-009-eight-ghsas-zero-cve-ids',
  'ENRICHED 12-03 &mdash; <b>a second GHSA-only bulletin four weeks after the first, and the pattern '
  'is now the finding.</b> ISTIO-SECURITY-2026-010 shipped 2026-12-02 in 1.32.1 / 1.31.5 / 1.30.9 '
  'with <b>seven GHSAs, CVSS 3.1 up to 8.6, and no CVE ids</b>. Worst: an xDS NACK for an '
  'unsubscribed type crashes istiod mesh-wide, unauthenticated on port 15010 (GHSA-r567-vfff-9c27, '
  '8.6); an external signer that copies CSR SANs lets a workload hold a hidden second identity '
  '(8.2) which in <code>istio-csr</code> layouts can expose the mesh CA signing key; and ambient '
  'ztunnel not enforcing trust-domain fields and aliases in <code>AuthorizationPolicy</code> (6.8), '
  'so a DENY can fail to apply and an ALLOW can admit excluded identities &mdash; sidecars and '
  'waypoints unaffected. <b>Upgrade changes matching semantics</b>, so diff ambient policies that '
  'use trust-domain fields before taking it. Same window: containerd 2.4.3/2.3.8 tagged '
  '&ldquo;(security)&rdquo; with no ids, and Argo CD 3.6.4 shipped a breaking change with none either.')

print("enrichments:", len(E))

# =========================================================== 3. NEW ROWS
# Drafted only for stories the probe showed are NOT on the board.
NEWP = [
 {"k": "msft-agent-framework-pth-install-time-credential-theft",
  "due": "no CVE id &middot; two releases quarantined &middot; <b>install-time execution: the payload "
          "runs from a <code>.pth</code> file at interpreter start, with no import</b>",
  "url": "https://pypi.org/pypi/agent-framework/json",
  "t": "NEW ROW 12-03 &mdash; <b>a first-party Microsoft package shipped credential-stealing releases, "
       "and the delivery mechanism defeats reviewing your own imports.</b> "
       "<code>agent-framework</code> 1.26.1 and 1.26.2 (around 2026-11-17) carried a payload that runs "
       "from a <code>.pth</code> file (<code>af_runtime_diag.pth</code> in the second) at <b>interpreter "
       "start</b> &mdash; so merely having it installed executes it, whether or not any code imports "
       "it. Reported targets: Azure managed-identity and Azure DevOps OIDC tokens, AWS, GitHub, Docker, "
       "Hugging Face and OpenAI credentials. Wiz's assessment as relayed by press is that a compromised "
       "Microsoft release-pipeline signing certificate was used, which is why provenance checks would "
       "not have helped. PyPI now shows 1.26.0 (2026-11-12) as latest and both bad releases are "
       "reported quarantined. <b>Remediation is not an upgrade</b>: rebuild clean, rotate secrets, and "
       "review OIDC and federated-credential grants, because already-issued tokens survive a secret "
       "rotation. Carries no CVE id, so a CVE-keyed gate sees nothing."},
]
NEWE = [
 {"k": "snowflake-dmf-granted-to-public-dec8", "date": "2026-12-08",
  "url": "https://docs.snowflake.com/en/release-notes/bcr-bundles/un-bundled/unbundled-behavior-changes",
  "t": "Snowflake grants <code>EXECUTE DATA METRIC FUNCTION</code> to <code>SNOWFLAKE.PUBLIC</code> "
       "(planned, release 10.44), and the opt-out only exists BEFORE the date. Set "
       "<code>DISABLE_EXECUTE_DATA_METRIC_FUNCTION_GRANT_TO_PUBLIC</code> beforehand; afterwards the "
       "only route is <code>SNOWFLAKE.LOCAL.REVOKE_FROM_PUBLIC_APPLICATION_ROLE</code>. The same date "
       "makes MANAGE DATA QUALITY implied by database and schema ownership, with <b>no opt-out at "
       "all</b>. The vendor marks the date &ldquo;subject to change&rdquo;. Worth pairing with the lane's "
       "own observation: Snowflake's defaults are increasingly moving through the UNBUNDLED table, "
       "which the bundle opt-out toggle does not cover."},
]
for r in NEWP:
    r["first_seen"] = r["last_seen"] = TODAY; r["days"] = 1; r["aliases"] = []
    k = LS.reuse_key(r, led['patch'], 'due', 'similarity')
    led['patch'].append(r)
for r in NEWE:
    r["first_seen"] = r["last_seen"] = TODAY; r["days"] = 1; r["aliases"] = []
    k = LS.reuse_key(r, led['events'], 'date', 'anchor')
    led['events'].append(r)
print("new rows: patch=%d events=%d" % (len(NEWP), len(NEWE)))

# ========================================================== 4. RETIREMENT
retire = [r for r in led['events'] if r.get('date') and str(r['date'])[:10] < TODAY]
prior = {r['k'] for r in led.get('retired_events', [])}
for r in retire:
    if r['k'] not in prior:
        led.setdefault('retired_events', []).append(
            {"k": r['k'], "date": r['date'], "t": X.clip_html(str(r.get('t', '')), 200)})
led['events'] = [r for r in led['events'] if r not in retire]
print("retired %d past-dated events -> retired_events=%d" % (len(retire), len(led['retired_events'])))

led['date'], led['edition'] = TODAY, ED
json.dump(led, open('run/ledger_142.json', 'w'), ensure_ascii=False)
json.dump(parent, open('run/ledger_141.json', 'w'), ensure_ascii=False)
json.dump([k for k, _ in C], open('run/corr_keys.json', 'w'))
B1 = {k: len(v) for k, v in led.items() if isinstance(v, list)}
print("\nledger now:", B1)
print("deltas:", {k: B1[k] - B0.get(k, 0) for k in B1 if B1[k] != B0.get(k, 0)})
print("no-fix register:", PRAD.count_no_fix(led['patch']), "(parent %d)" % PRAD.count_no_fix(parent['patch']))
