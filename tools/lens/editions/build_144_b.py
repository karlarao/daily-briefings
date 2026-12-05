#!/usr/bin/env python3
"""Edition 144 - new rows (reuse_key advisory first), then retirement."""
import json, re, html, sys, os
sys.path.insert(0, os.path.abspath('tools/lens'))
import lens_extra as X, patch_rows as PR, ledger_surgery as LS, patch_radar as PRAD
TODAY, ED, PED = "2026-12-05", 144, 143
led = json.load(open('run/ledger_144_wip.json'))
parent = json.load(open('run/parent_143.json'))
B0 = {k: len(v) for k, v in parent.items() if isinstance(v, list)}

NEWP = [
 {"k": "azure-apim-139934-kev-rotate-every-secret-dec7",
  "due": "<b>CISA KEV due 2026-12-07 (2 days)</b> &middot; added 2026-12-04 &middot; forensicTriage: <b>Yes</b> "
         "&middot; CWE-863 &middot; <b>mitigation alone does not discharge it &mdash; CISA's notes require rotating "
         "every credential and secret APIM held</b>",
  "url": "https://www.cisa.gov/known-exploited-vulnerabilities-catalog",
  "t": "NEW ROW 12-05 &mdash; <b>the newest KEV entry on the board, and the one whose remediation is not a patch.</b> "
       "CVE-2026-139934 lets an unauthenticated remote attacker drive unauthorized administrative operations against "
       "<b>Azure API Management Classic</b> &mdash; <i>including secrets-management operations</i>. CISA's own notes "
       "state that vendor mitigation alone is insufficient: you must <b>rotate affected credentials and secrets and "
       "investigate activity on every system those secrets reach</b>. If APIM Classic fronts your backend APIs, every "
       "named value, backend credential and subscription key it brokered is suspect, so the work is proportional to "
       "how much your gateway knows rather than to how many instances you run. Two days to the KEV date, "
       "<code>forensicTriage: Yes</code>. <b>This is the shape the board has been calling 'a passed date converts "
       "into a triage obligation' &mdash; except here the triage obligation exists from the start, before the date.</b>"},
 {"k": "cockroachdb-c20261118-committed-transactions-lose-writes",
  "due": "no CVE id &middot; <b>three advisories, two of them committed-transactions-silently-losing-writes</b> "
         "&middot; fixed 25.2.28 / 25.4.20 / 26.2.12 / 26.3.6 &middot; <b>no fix for v25.1, v25.3, v26.1 and "
         "no named fix for v24.1 / v24.3</b> &middot; <code>api.osv.dev</code> returns ZERO for the Go module",
  "url": "https://docs.cockroachlabs.com/docs/advisories/c20261118-2",
  "t": "NEW ROW 12-05 &mdash; <b>the worst bugs in the transactional tier this window have no CVE id and no scanner "
       "coverage at all.</b> C20261118-2: savepoint state from one retry attempt was used to resolve an intent from a "
       "later attempt, so <b>intent resolution could delete a write that should have committed and the transaction "
       "then committed without it</b> &mdash; every version v20.1 through v26.3, worst on explicit "
       "<code>READ COMMITTED</code> because it rolls back to a savepoint and retries automatically. Symptoms are "
       "missing or stale secondary index entries, partial rows in multi-column-family tables and orphaned foreign "
       "keys. C20261118-3: an intent-resolution batch crossing a range boundary at the 4&nbsp;MiB write limit deletes "
       "the <i>transaction record</i> while the intents survive, and the next reader removes the committed values &mdash; "
       "and the advisory says plainly that lost writes <b>&ldquo;may have survived across upgrades&rdquo;</b>, so this "
       "is an audit obligation (<code>INSPECT DATABASE</code> on 26.2+, <code>EXPERIMENTAL SCRUB TABLE</code> before) "
       "and not only a patch one. C20261118-1 is the third: MinLZ block compression silently corrupts data on "
       "non-amd64, <b>before per-block checksums are computed</b>, so the storage consistency checker cannot reliably "
       "see it. <b>Cheapest negative available:</b> if <code>sql.statements.auto_retry.count</code> is zero you were "
       "never exposed to -2. Meanwhile v24.1.35 and v24.3.38 shipped on 2026-12-01/02 with neither advisory naming a "
       "fix for those lines."},
 {"k": "nextjs-dec15-eight-highs-with-no-patched-version-yet",
  "due": "<b>no patched version exists today</b> &middot; fix scheduled <b>2026-12-15</b> on the <b>16.5.x</b> line "
         "only &middot; 8 High + 1 Medium + 1 Low, plus 1 Medium in Vercel's Next.js integration &middot; "
         "<b>being on 16.5.x is the prerequisite, not the remedy</b>",
  "url": "https://nextjs.org/blog/upcoming-nextjs-security-release-december-2026",
  "t": "NEW ROW 12-05 &mdash; <b>ten unpatched Next.js vulnerabilities, eight of them High, announced two weeks ahead "
       "precisely because the fix is not a patch for most readers.</b> Vercel's advance notice says the release lands "
       "on the <b>16.5.x</b> line (16.5.0 shipped 2026-12-02) and that the notice is two weeks rather than the usual "
       "one &ldquo;because we know some teams will need extra time to test the minor version upgrade&rdquo;. So if you "
       "are on 16.4.x, 15.5.x or 14.2.x, <b>getting onto 16.5.x is the work you do before the 15th</b>. Context that "
       "changes how to read the number: Vercel published <b>51 Next.js advisories in 2026 against 14 in 2025 and 6 in "
       "2024</b>, with 70% of this year's in code at least a year old and 43% in code three years or older &mdash; "
       "its own write-up attributes that to LLM-assisted discovery draining a latent backlog. <b>And the whole "
       "population is invisible to a CVE or CVSS gate:</b> all 34 live advisories reachable through "
       "<code>npm audit</code> carry <code>cves: null</code> and most report <code>cvss.score: 0</code>. Clean floors "
       "measured per line today: <b>16.4.5+, 15.5.29 (the <code>backport</code> dist-tag), 14.2.35</b>."},
 {"k": "trino-storage-141540-no-fix-ever-repo-archived-404",
  "due": "<b>no fix will EVER exist</b> &mdash; the repository was archived 2026-07-27 and now 404s &middot; "
         "<code>allow-local-files</code> defaults to <b>true</b> &middot; CVSS 4.0 7.0 with <b>no 3.1 vector</b>, "
         "zero CPEs in NVD, and &ldquo;Unknown&rdquo; in the advisory's own affected/fixed fields",
  "url": "https://github.com/mandiant/Vulnerability-Disclosures/blob/master/2026/MNDT-2026-0051.md",
  "t": "NEW ROW 12-05 &mdash; <b>the board's only permanently unpatchable CVE, and the vendor of record no longer "
       "exists.</b> The community <code>trino-storage</code> connector gives any SQL user arbitrary host file reads "
       "and in-band SSRF: <code>allow-local-files</code> defaults to <b>true</b> with no base-directory confinement, "
       "and <code>http://</code> / <code>https://</code> URIs are permitted unconditionally with no toggle, no host "
       "allowlist, no private-IP filter and automatic redirect following &mdash; so a <code>SELECT</code> returns "
       "200-OK response bodies as rows. Because a fresh Trino coordinator exposes port 8080 with no authentication and "
       "accepts any caller-supplied <code>X-Trino-User</code>, installing this plugin on a default deployment hands "
       "arbitrary file read and cloud-metadata SSRF to anyone with network access. The maintainer archived "
       "<code>ebyhr/trino-storage</code> on 2026-07-27 and it now returns HTTP 404; Mandiant states no upstream patch "
       "is expected. <b>Remediation: delete <code>storage.properties</code> and the plugin JARs</b>, or set "
       "<code>allow-local-files=false</code>, restrict SQL access to the <code>storage</code> catalog and firewall "
       "coordinator egress to loopback, internal ranges and metadata endpoints. Invisible three ways at once: a CPE "
       "sweep, a CVSS 3.1 gate and a Maven-coordinate scan all return clean."},
]
NEWE = [
 {"k": "databricks-default-mcp-execute-grant-account-users-dec7", "date": "2026-12-07",
  "url": "https://docs.databricks.com/aws/en/release-notes/whats-coming",
  "act": "Apply the governed tag <code>block_default_mcp_access</code> to the MCP service, its schema or the "
         "<code>system</code> catalog BEFORE the rollout &mdash; the opt-out is a precondition, not a rollback.",
  "t": "Databricks creates a managed ABAC policy granting <code>account users</code> EXECUTE on every "
       "Databricks-provided MCP in the <code>system</code> catalog, starting the week of 2026-12-07. New connectors "
       "for external applications move to a new <code>system.connectors</code> schema. Existing direct grants and "
       "customer-defined policies still apply, so this <b>widens the floor</b> rather than replacing your ACLs &mdash; "
       "which matters if your account treats <code>account users</code> as &ldquo;everyone with a login&rdquo;. "
       "Pairs with the Databricks CLI 1.30.0 behaviour of auto-updating installed AI tools on the first run of each "
       "new CLI version: on a pinned-CLI estate a routine version bump is also a skill-file bump."},
 {"k": "snowflake-cortex-agent-sandbox-default-dec9", "date": "2026-12-09",
  "url": "https://docs.snowflake.com/en/release-notes/bcr-bundles/un-bundled/bcr-agent-sandbox-default-on",
  "act": "Decide before the 9th whether you want a sandbox on every agent request; the opt-out "
         "<code>CORTEX_AGENT_SANDBOX_DEFAULT_ON = FALSE</code> itself expires 2027-02-20.",
  "t": "Every Cortex Agent request gets a sandbox by default from 2026-12-09, whether or not the "
       "<code>code_execution</code> tool is attached. The vendor states the opt-out works only <b>until "
       "2027-02-20</b>, so declining is a dated reprieve rather than a setting. One of three unbundled Snowflake "
       "changes this week &mdash; none can be enabled early or disabled with "
       "<code>SYSTEM$ENABLE/DISABLE_BEHAVIOR_CHANGE_BUNDLE</code>, because the bundle mechanism does not cover them."},
 {"k": "nextjs-security-release-eight-highs-dec15", "date": "2026-12-15",
  "url": "https://nextjs.org/blog/upcoming-nextjs-security-release-december-2026",
  "act": "Move to <code>next@16.5.x</code> now so the 15th is a patch rather than a minor-version migration.",
  "t": "Next.js ships the December security release: <b>8 High, 1 Medium, 1 Low</b> plus 1 Medium in Vercel's Next.js "
       "integration, on the <b>16.5.x</b> line only. No patched version exists for any of the ten today &mdash; see "
       "<code>nextjs-dec15-eight-highs-with-no-patched-version-yet</code> in the Patch Radar."},
]

print("=== reuse_key advisory (patch) ===")
for r in NEWP:
    r["first_seen"] = r["last_seen"] = TODAY; r["days"] = 1; r["aliases"] = []
    LS.reuse_key(r, led['patch'], 'due', 'similarity')
    led['patch'].append(r)
print("=== reuse_key advisory (events) ===")
for r in NEWE:
    r["first_seen"] = r["last_seen"] = TODAY; r["days"] = 1; r["aliases"] = []
    LS.reuse_key(r, led['events'], 'date', 'anchor')
    led['events'].append(r)
print("new rows: patch=%d events=%d" % (len(NEWP), len(NEWE)))

# ---------------------------------------------------------------- retirement
retire = [r for r in led['events'] if r.get('date') and str(r['date'])[:10] < TODAY]
prior = {r['k'] for r in led.get('retired_events', [])}
for r in retire:
    if r['k'] not in prior:
        led.setdefault('retired_events', []).append(
            {"k": r['k'], "date": r['date'], "t": X.clip_html(str(r.get('t', '')), 200)})
led['events'] = [r for r in led['events'] if r not in retire]
print("retired %d past-dated events (keys: %s) -> retired_events=%d"
      % (len(retire), ", ".join(r['k'] for r in retire) or "-", len(led['retired_events'])))

led['date'], led['edition'] = TODAY, ED
json.dump(led, open('run/ledger_144.json', 'w'), ensure_ascii=False)
B1 = {k: len(v) for k, v in led.items() if isinstance(v, list)}
print("\nledger:", B1)
print("deltas:", {k: B1[k] - B0.get(k, 0) for k in B1 if B1[k] != B0.get(k, 0)})
print("no-fix register: %d (parent %d)" % (PRAD.count_no_fix(led['patch']), PRAD.count_no_fix(parent['patch'])))
