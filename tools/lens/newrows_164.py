"""Edition 164 stage 2: probe + mint new rows, retire past events, refresh countdowns."""
import json, sys, datetime
sys.path.insert(0, '/tmp/claude-0/-home-user-daily-briefings/c4867b32-b75c-57ab-b8c1-155db34bba26/scratchpad/tools/lens')
import ledger_surgery as LS, lens_extra as LX, countdowns as CD

TODAY = "2026-12-25"
st = json.load(open('ledger_164.stage1.json'))
led, parent = st['led'], st['parent']

def join(*p): return "".join(str(x) for x in p)
NEW = "<b>NEW ROW 12-25</b> &mdash; "

new_patch = [
 dict(k="micron-5x00-65535-poh-throttle-no-dell-fix-smart-clean",
      due="<b>already in force</b> &middot; no CVE id &middot; <b>no Dell firmware for 5300/5400</b> &middot; "
          "Cisco ships D3MC001 / D4CS003 for the same silicon &middot; a power cycle buys ~1 hour",
      t=join(NEW, "a performance cliff on an absolute clock, invisible to every tool a reader watches, with no ",
        "fix for a named population. Micron <b>5100 / 5200 / 5300 / 5400 SATA SSDs</b> lose <b>50% to more than ",
        "90%</b> of read and write throughput once they pass <b>65,535 power-on hours</b> (~7.5 years): an internal ",
        "16-bit <code>LogEntryCnt</code> counter saturates and the controller burns the CPU it needs for I/O ",
        "writing continuous debug logs. <b>The drive stays operational</b> &mdash; no data loss, no failure, no ",
        "firmware assert &mdash; so every health check reads green, and user reports put sustained throughput at ",
        "~1 MB/s against a normal ~500 MB/s. For a database that is the worst available failure mode: WAL fsync ",
        "and checkpoint latency collapse with no alarm, and Cisco's field notice warns that in clustered storage ",
        "the resulting latency &ldquo;can disrupt Zookeeper transactions, potentially causing cluster outages and ",
        "data loss&rdquo;. <b>The reachability split is the finding:</b> Cisco publishes drive firmware for all ",
        "four series (5100 <code>D0MH079</code>, 5200 <code>D1MH034</code>, <b>5300 <code>D3MC001</code>, 5400 ",
        "<code>D4CS003</code></b>) plus fixed UCS bundles, while <b>Dell's KB names a minimum only for the 5100 ",
        "(<code>L013</code>) and 5200 (<code>F006</code>) and says a 5300/5400 fix is still in development</b> ",
        "&mdash; same silicon, fix on one vendor's rung and not the other's. <b>And no scanner will ever surface ",
        "it:</b> there is no CVE id, and <code>smartctl -i</code> gives no indication for a drive near or past the ",
        "limit &mdash; smartmontools issue #689 has asked for a drivedb warning since 2026-11-07 and the ",
        "maintainer labelled it <code>help wanted</code> the same day with no patch 48 days later. <b>Do:</b> ",
        "<code>smartctl -A /dev/sdX | grep Power_On_Hours</code> across the fleet and treat anything past ~60,000 ",
        "hours as in scope &mdash; second-hand servers may already be near the limit at purchase. Mitigation is a ",
        "power cycle, which restores performance for <b>about one hour</b>."),
      url="https://www.cisco.com/c/en/us/support/docs/field-notices/744/fn74426.html"),

 dict(k="pinot-161-25-cves-136456-unauth-broker-admin-no-ids-in-notes",
      due="<b>fixed 1.6.1</b> (2026-12-16) &middot; <b>config-gated: the upgrade alone does not close three of them</b> "
          "&middot; 1.5.x and earlier need a <b>Java 25 migration first</b> &middot; zero CPE rows on all 25",
      t=join(NEW, "twenty-five CVEs in one release whose own notes name none of them, and for a third of the ",
        "population the fix is a runtime migration. <b>Apache Pinot 1.6.1</b> (2026-12-16) fixes <b>25 CVEs &mdash; ",
        "7 Critical, 8 High, 10 Medium</b>; the release notes call it &ldquo;a security and maintenance release&rdquo; ",
        "and describe the fixes only in prose. The three 9.8s: <b>CVE-2026-136456</b> is an <b>authentication bypass ",
        "of broker administration in 1.0.0 through 1.6.0</b> &mdash; every 1.x release ever shipped &mdash; when ",
        "ZooKeeper-backed Basic Auth is enabled; <b>CVE-2026-138351</b> is a fixed bootstrap password on ZK-backed ",
        "Basic Auth controllers (0.11.0&ndash;1.6.0); <b>CVE-2026-138352</b> let the Protobuf codegen decoder load an ",
        "attacker-supplied jar (1.2.0&ndash;1.6.0). <b>Upgrading is not sufficient for three of them:</b> 1.6.1 ",
        "requires <code>access.control.init.password</code> set explicitly on new ZK-backed Basic Auth stores, ",
        "<code>pinot.protobuf.codegen.decoder.allowed.jar.locations</code> on any server using ",
        "<code>ProtoBufCodeGenMessageDecoder</code>, and a review of ",
        "<code>controller.segment.upload.allowedSources</code>. <b>All 25 carry zero CPE rows and no NVD primary ",
        "score</b> &mdash; every record is Awaiting Analysis with a Secondary CNA metric only &mdash; so neither a ",
        "severity gate nor a version matcher evaluates any of them. <b>And the fix line is a JDK jump:</b> Pinot ",
        "services have required <b>Java 25</b> since 1.6.0 (2026-10-23), so anyone on 1.5.x or 0.x &mdash; which is ",
        "where the oldest Criticals sit &mdash; must migrate the runtime before they can take the patch. Apache ",
        "Druid 39.0.0 did the same thing in the same month: it drops Java 21, requires Java 25, and is the fix line ",
        "for CVE-2026-111799."),
      url="https://github.com/apache/pinot/releases/tag/release-1.6.1"),

 dict(k="linux-ktls-145930-container-escape-no-gke-ubuntu-fix",
      due="published 2026-12-16 &middot; CVSS 7.8 &middot; COS patched across six GKE minors &middot; "
          "<b>no fix for GKE Ubuntu nodes</b> &mdash; Google says patched images are &ldquo;in progress with Canonical&rdquo; and names no version",
      t=join(NEW, "a node-level container escape where one node image is patched and the other has no published ",
        "fix at all. <b>Linux kTLS CVE-2026-145930</b> (published 2026-12-16, CVSS 7.8): a stale copy cursor in ",
        "<code>tls_sw_sendmsg_locked()</code> lets a plaintext copy land in the caller's own pages. Google rates it ",
        "privilege escalation or <b>container escape</b> and has patched Container-Optimized OS across six GKE ",
        "minors (1.32.13-gke.3586000, 1.33.13-gke.2870000, 1.34.13-gke.1521000, 1.35.12-gke.1152000, ",
        "1.36.8-gke.1202000, 1.37.4-gke.1236000). <b>GKE Ubuntu nodes have no fix</b> &mdash; the bulletin says ",
        "patched images are &ldquo;in progress with Canonical&rdquo; and lists no version &mdash; and they are ",
        "affected only if <code>tls.ko</code> is loaded, which is the one thing a reader can check today. GKE ",
        "Sandbox and Windows nodes are not affected. The shape to carry: on a managed platform the node image is a ",
        "rung, and choosing Ubuntu over COS put a cluster on the unpatched one."),
      url="https://docs.cloud.google.com/kubernetes-engine/docs/security-bulletins"),
]

new_events = [
 dict(k="hashicorp-ci-compromise-hcp-terraform-audit-window-closes-dec28",
      date="2026-12-28",
      t=join(NEW, "<b>evidence that disappears, not a patch you can apply late.</b> After HashiCorp's internal CI ",
        "systems were compromised on <b>2026-12-05</b> &mdash; exposing internal automation credentials and ",
        "suspending HCP Terraform &mdash; HashiCorp extended Standard/Premium audit-log retention back to ",
        "<b>2026-11-26</b> so customers could investigate their own token use. <b>That extension ends 2026-12-28 and ",
        "reverts to 14 days.</b> Pull the November&ndash;December trail through the Audit trails API before then. ",
        "The completed investigation found no evidence of customer data access through a platform or cryptographic ",
        "compromise, concluded the customer API tokens seen in a small subset of organizations were used within ",
        "their existing permissions (HCP Terraform stores one-way HMAC-SHA512 hashes, never the tokens), and found ",
        "no unauthorized release signing between 12-04 and 12-12. Before restoring, HashiCorp rebuilt hosting and ",
        "deployment infrastructure, rotated every cloud, service-to-service, source-control and internal ",
        "cryptographic credential, and <b>removed all bots from the HashiCorp GitHub organization</b>. <b>Second ",
        "action, easy to miss:</b> HCP Terraform came back on 2026-12-15 with <b>auto-apply turned off on every run ",
        "and workspace</b>, and it stays off until you log in and re-enable it per workspace &mdash; so a delivery ",
        "pipeline that assumes auto-apply has silently not been applying for ten days."),
      url="https://discuss.hashicorp.com/t/hcsec-2026-64-security-update-regarding-hashicorp-ci-systems-updated-december-17-2026/78844"),
]

# --- advisory: probe by date (events) and by noun across events AND patch
print("== reuse_key same-date advisory (events) ==")
for r in new_events:
    LS.reuse_key(r, parent.get('events', []), 'date', 'anchor')
print("== whole-board noun probe ==")
noun_map = {
 "micron-5x00-65535-poh-throttle-no-dell-fix-smart-clean": ["Micron", "5400", "power-on hours", "smartmontools", "SATA SSD"],
 "pinot-161-25-cves-136456-unauth-broker-admin-no-ids-in-notes": ["Pinot", "136456", "broker", "Java 25"],
 "linux-ktls-145930-container-escape-no-gke-ubuntu-fix": ["kTLS", "145930", "tls_sw_sendmsg", "Container-Optimized"],
 "hashicorp-ci-compromise-hcp-terraform-audit-window-closes-dec28": ["HashiCorp", "HCP Terraform", "audit trail", "CI systems"],
}
board = parent.get('events', []) + parent.get('patch', [])
res = LX.assert_probed(new_patch + new_events, board, noun_map)
print("   probe result:", res)

led['patch'] = led.get('patch', []) + new_patch
led['events'] = led.get('events', []) + new_events

# --- retire events whose date has passed
cut = TODAY
keep, retired = [], []
for r in led['events']:
    d = (r.get('date') or '').strip()
    (retired if (len(d) == 10 and d < cut) else keep).append(r)
led['events'] = keep
led['retired_events'] = led.get('retired_events', []) + [{"k": r['k'], "date": r.get('date'), "retired": TODAY} for r in retired]
print("\nevents: %d -> %d (retired %d past-dated)" % (len(parent['events']), len(keep), len(retired)))
for r in retired: print("   retired:", r.get('date'), r['k'][:60])

# --- countdown refresh (broad default; hand-read the declined set)
ev = CD.refresh_rows(led['events'], TODAY, datefield='date', fields=('t',))
print("\ncountdowns.refresh_rows edits:", ev)

LS.assert_alias_safe(led['events'], parent['events'], 'events')
LS.assert_alias_safe(led['patch'], parent['patch'], 'patch')
json.dump({"led": led, "parent": parent}, open('ledger_164.stage2.json', 'w'))
print("\npatch: %d -> %d | events: %d -> %d" % (len(parent['patch']), len(led['patch']), len(parent['events']), len(led['events'])))
