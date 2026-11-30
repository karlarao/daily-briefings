#!/usr/bin/env python3
"""Edition 139 Today's Read, four chairs. Oracle is REAL; the other three are
SIMULATED personas built from public sources only."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "tools", "lens"))
import lens_links as L
import lens_extra as X
from build_139_sections import cite_for, TODAY, CORPUS

def C(title, label="src"):
    return cite_for(title, TODAY, label=label)

def A(label="archive 11-30"):
    return L.cite(None, TODAY, today=TODAY)

SIM = ('<div class="simbanner">SIMULATED CHAIR &mdash; built from public sources only. '
       'This is how the position reads from outside, not an inside view.</div>')

def _wrap(lede, spend):
    out = ['<p class="lede">%s</p>' % lede, '<h3>Where to spend today\'s attention</h3><ul>']
    out += ["<li>%s</li>" % x for x in spend]
    out.append("</ul>")
    return "\n".join(out)

# ------------------------------------------------------------------ ORACLE --
ORACLE = _wrap(
  "The customer question today is not about a competitor's number &mdash; it is <b>&ldquo;did it "
  "actually happen?&rdquo;</b> Nine dated rows landed on one date, four of them vendor cutovers, and "
  "<b>not one vendor has revised its own page into the past tense</b>: GitHub's token change lives only "
  "on an October changelog, Databricks still files the Genie endpoint under &ldquo;Upcoming end of "
  "life&rdquo;, OpenAI's three shutdowns sit in its upcoming list, and Anthropic's status table still "
  "reads <i>Deprecated</i> under a column headed <i>Tentative retirement date</i>. That is a credibility "
  "gap Oracle can simply decline to have, because the CSPU publishes a dated advisory with a risk matrix "
  "per product. The harder read is the mirror: Oracle's own November CSPU shipped <b>three CVSS 9.9 "
  "Database Server flaws needing nothing but <code>CREATE SESSION</code></b> and a <b>9.8 unauthenticated "
  "flaw spanning both APEX and ORDS</b>, all four with <b>zero CPEs at NVD and no OSV record</b> &mdash; "
  "so our severity data is excellent and our machine-readable identity data is not, which is the one "
  "place a competitor can land a clean hit today. "
  "%s %s" % (C("The November 2026 CSPU carries three CVSS 9.9 Database Server CVEs"),
             C("GitHub stopped honouring X-GitHub-Stateless-S2S-Token today")),
  [ "<b>Lead with the cutover-confirmation asymmetry, not with uptime.</b> Four vendors, one date, "
    "zero past-tense confirmations &mdash; and a reader cannot tell from any of those pages whether "
    "their call fails right now. Our dated CSPU plus a per-product risk matrix is the contrast; it is "
    "also a thing to keep being true. %s" % C("OpenAI's three November 30 shutdowns"),
    "<b>Fix our own identity data before anyone points at it.</b> Four 9.8/9.9 CVEs at NVD with no CPEs "
    "and no primary score, plus the Secure Backup KEV entry still filed under &ldquo;PHP Group / "
    "PHP&rdquo; with 316 CPEs naming no Oracle product &mdash; that last one is <b>32 days past its "
    "CISA date</b> and a CPE-driven sweep of a vulnerable estate returns clean. The CSAF JSON and the "
    "risk matrices are the only complete surface we publish. %s" % A(),
    X.fill(
      "<b>The strongest competitive fact today is not ours and not a database.</b> The new #1 3TB TPC-H "
      "price/performance result is <b>62.7% software licensing</b> of the price actually paid against "
      "<b>21.1% memory</b>, because hardware takes 65&ndash;90% discounts and the licence takes <b>0%</b>; "
      "SQL Server Enterprise for one 64-core socket costs <b>40.7&times; the socket</b>. Anyone arguing "
      "price/performance from a DRAM narrative is arguing the second-largest line item. %s",
      [C("Software, not DRAM, is the largest line item")], "oracle/tpch-bom"),
    "<b>Carry the ORDS/APEX shared-CVE detail precisely.</b> CVE-2026-114849 is one id with two "
    "affected-version spaces, so patching one product does not clear it &mdash; and five of the eight "
    "ORDS patches are remotely exploitable without authentication. That is the internet-facing half of "
    "the drop and the half a customer will ask about first. %s"
    % C("Oracle APEX and ORDS share one CVSS 9.8 unauthenticated CVE id"),
    "<b>Performance remains a structural gap, and say so.</b> <code>blogs.oracle.com</code> has 403'd "
    "HTML and RSS for a 27th consecutive week and <code>oracle-base.com/rss/</code> regressed to 403 "
    "this run, so the Optimizer / In-Memory / Smart Scan / Exadata-monthly channel is unreachable. "
    "Product documentation carried the lane instead. %s" % A() ])

# --------------------------------------------------------------- SNOWFLAKE --
SNOWFLAKE = SIM + _wrap(
  "Read from this chair, today is a <b>defaults-and-recreate</b> story and it is largely self-inflicted. "
  "Three Snowflake defaults moved this month where <b>existing objects keep their value and only "
  "<code>CREATE OR REPLACE</code> adopts the change</b>: interactive-warehouse <code>AUTO_SUSPEND</code> "
  "from 24h to 1h against a contractual <b>60-minute minimum charge per resume</b>, dynamic-table "
  "<code>AUTO</code> resolving to <code>ADAPTIVE</code> rather than <code>INCREMENTAL</code>, and the "
  "Code Bundles return shape. The blast radius falls precisely on infrastructure-as-code shops and is "
  "invisible to anyone who only ever <code>ALTER</code>s &mdash; which also means the difference will "
  "show up as an unexplained bill rather than an error. The genuinely good news for this chair is a "
  "retraction: the Legacy Notebook cutoff this board carried as &ldquo;November 2026&rdquo; <b>did not "
  "happen</b> and moved to 2027-04-30 / 2027-05-31, with Snowflake citing regional compute capacity. "
  "%s %s" % (C("2026-11-17, already in force: interactive-warehouse AUTO_SUSPEND"),
             C("Snowflake extends Legacy Notebooks to 2027-04-30")),
  [ "<b>The 60-minute resume floor is the number to defend.</b> Interactive warehouses bill 0.6&times; "
    "the standard hourly rate but floor every resume at a full hour, against one minute for a standard "
    "warehouse &mdash; cheaper to run, 36&times; more expensive to cycle at the same size. The published "
    "cache-warm figures (roughly 650&ndash;850s for 1 TB on a medium) are the honest justification. %s"
    % C("Snowflake's Service Consumption Table"),
    "<b>Bundle 2026_08 has no enablement date and carries three security changes.</b> "
    "<code>ALL_USER_DETAILS</code> returns names and <b>email</b> for any session in the account and "
    "resolves no object; the real control is the account parameter, not the bundle toggle, and Snowflake "
    "says so. Multi-tenant and Powered-by-Snowflake accounts separated only by RBAC are named as highest "
    "impact. %s" % A(),
    "<b>Cross-account Iceberg read and write went GA with no secrets to rotate</b> &mdash; workload "
    "identity federation, short-lived credentials, provider keeps ownership. That is a real answer to "
    "the interop question and it landed this month. %s" % A(),
    "<b>Where this chair is weakest today: four relevant CVEs, three with zero CPEs.</b> All are fixed, "
    "none is in KEV, and CISA's SSVC reads <code>exploitation: none</code> &mdash; but the "
    "<code>write_pandas()</code> injection has no reachable fix for Snowpark on Python 3.10, because the "
    "connector's fix moved to <code>requires_python &gt;=3.11</code> and Snowpark pins "
    "<code>&lt;5.0.0</code>. %s" % A() ])

# -------------------------------------------------------------- DATABRICKS --
DATABRICKS = SIM + _wrap(
  "This chair owns one of the four cutovers and the awkward part is the migration shape, not the date. "
  "The <b>Genie One MCP Beta endpoint reaches end of life today</b>, and moving off it is <b>not a URL "
  "swap</b>: the OAuth scope changes from <code>genie</code> to <code>ai-gateway</code> and the caller "
  "needs <code>EXECUTE</code> on the <code>system.ai.genie_one_mcp</code> securable &mdash; which a "
  "metastore admin must first grant themselves <code>MANAGE</code> to enable. So a client that edits only "
  "its endpoint string fails at <b>authentication</b>, not at tool invocation, which is a different error "
  "to debug. Two days out, <code>CREATE OR REPLACE VIEW</code> becomes an in-place update that "
  "<b>preserves</b> the grants teams relied on a replace to clear, with <code>NOCOPY *</code> the only "
  "opt-out and no global switch. The structural story underneath both: an MCP endpoint is now a governed "
  "Unity Catalog object with a deprecation schedule. "
  "%s %s" % (C("Genie One MCP Beta endpoint"), C("CREATE OR REPLACE VIEW becomes an in-place update")),
  [ "<b>Three irreversible protocol upgrades shipped this month and the vendor is candid about it.</b> "
    "Efficient Column Updates cannot be dropped and pins a table to DBR 19+ permanently, with Databricks "
    "recommending you avoid it on critical tables; variant shredding is auto-added on "
    "<code>CREATE TABLE</code> and <b>confirmed non-removable at OSS <code>master</code></b>, not just at "
    "a tag; catalog commits are scheduled for every managed table after 2027-08-19. %s" % A(),
    "<b>The variant-shredding read floor is still stated four ways on this vendor's own surfaces</b> "
    "(15.4 / 16.4 / 17.3 / 18.1), and OSS <code>delta-spark</code> 3.3.x contains <b>zero</b> occurrences "
    "of the feature name &mdash; so a Spark 3.5 reader is locked out of a shredded table entirely and no "
    "page says so. %s" % C("variantShredding"),
    "<b>The OpenSharing token rule is a CAP and this board had it backwards for five editions.</b> It "
    "truncates old or never-expiring tokens to 2027-02-25, so the exposed cohort is the <b>oldest</b> "
    "tokens; a token minted this month was never in scope. Three lanes independently read the vendor page "
    "the same way today. %s" % A(),
    "<b>Java4Shell is mitigated across all supported runtimes but a classic cluster only picks it up on "
    "restart</b>, and custom images need rebuilding. A cluster up since before 2026-11-19 is still running "
    "the unmitigated JVM. %s" % A() ])

# ---------------------------------------------------------------- BIGQUERY --
BIGQUERY = SIM + _wrap(
  "From this chair the interesting movement is <b>metering</b>, not engine features. Google is "
  "standardising in-database ML on token billing and the cost model is no longer bytes scanned: TabFM "
  "token billing began 2026-11-21, <b>TabFM 1.1 became the default two days later with a 20.5&times; "
  "higher billable ceiling</b>, TimesFM 3.0 moves to tokens tomorrow, and EmbeddingGemma prices on string "
  "length. Every BigQuery cost intuition keyed on partition pruning and slot-hours is orthogonal to that "
  "&mdash; a query scanning 10 MB can now be the expensive one, and <code>n_ensembles</code> is a linear "
  "multiplier on both halves of the bill that is documented as an accuracy knob and nowhere as a cost one. "
  "The governance story is the other half: row- and column-level security on Lakehouse Iceberg tables went "
  "GA, and for external engines a mask becomes a <b>403</b> rather than a mask. "
  "%s %s" % (C("TabFM 1.1 became the default model"), C("Row- and column-level security on Lakehouse Iceberg"))
  ,
  [ "<b>The newest security feature is the one your policy-as-code cannot manage.</b> Lakehouse Iceberg "
    "FGAC is GoogleSQL-DDL-only &mdash; Terraform, <code>bq</code>, the console and "
    "<code>tables.patch</code> are all explicitly unsupported, and Data Catalog policy tags and taxonomies "
    "do not apply, so a taxonomy-based governance model has to be re-expressed per column. %s" % A(),
    "<b>A deprecation milestone was announced five days after it took effect.</b> The Storage API v1beta1 "
    "access restriction began 2026-11-20 and the notice is dated 11-25, so the grandfathering window "
    "closed three months before anyone was told &mdash; and the v1beta1 reference page still tells "
    "developers the API &ldquo;is not yet officially deprecated&rdquo;. Both pages return 200. %s" % A(),
    "<b>BigQuery Omni is being wound down by documentation rather than by a notice.</b> Cross-cloud "
    "connections GA'd from all regions and the GA doc instructs you to delete legacy Omni linked datasets "
    "and materialized views, while <code>Omni</code> appears in no deprecation context in the release "
    "notes. The architectural reversal matters: Omni pushed compute to the data, this pulls data to the "
    "compute and sells opt-in caching to blunt the egress. %s" % A(),
    "<b>This chair declined to flag a Critical and was right to.</b> CVE-2026-126054 (CVSS 4.0 9.3) was "
    "patched server-side on 2026-10-10 with no customer action, is absent from KEV and reads "
    "<code>exploitation: none</code> &mdash; but it carries <b>no CPEs at all</b> and 404s in OSV, so "
    "nothing a reader runs would have told them either way. %s" % A() ])

CHAIRS = {"oracle": ORACLE, "snowflake": SNOWFLAKE, "databricks": DATABRICKS, "bigquery": BIGQUERY}
