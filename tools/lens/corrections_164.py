"""Edition 164 ledger surgery: corrections BEFORE section generation (09-14 rule)."""
import json, re, sys, copy
sys.path.insert(0, '/tmp/claude-0/-home-user-daily-briefings/c4867b32-b75c-57ab-b8c1-155db34bba26/scratchpad/tools/lens')
import patch_rows as PR, ledger_surgery as LS, lens_extra as LX

TODAY = "2026-12-25"
src = open('parent.html', encoding='utf-8').read()
led = json.loads(re.search(r'id="lensLedger">(.*?)</script>', src, re.S).group(1))
parent = copy.deepcopy(led)

def join(*p): return "".join(str(x) for x in p)
CORR = "<span class='corr'>CORRECTED 2026-12-25</span> "
ENR  = "<span class='corr'>ENRICHED 2026-12-25</span> "

# --- 1. Ops Manager 155101: a fixed build DOES exist. Correction in the reader's favour.
PR.append(led, 'mongodb-155101-opsmanager-unauth-global-owner-reset-no-build', 't', join(
 " ", CORR, "<b>a fixed build DOES exist and this row's headline was wrong.</b> MongoDB's own Ops Manager ",
 "release notes name CVE-2026-155101 explicitly under <b>9.0.3</b> and <b>8.0.29</b>, both released ",
 "<b>2026-12-03</b> &mdash; so those two builds are the fix, not the newest affected versions. The ",
 "&ldquo;NO FIXED BUILD&rdquo; reading came from the bulletin's version operator (&ldquo;affects 9.0.3 and ",
 "prior&rdquo;), which the release notes settle against. Two things the correction does not soften. ",
 "(1) <b>The 12-23 advisory batch names a floor that is below the fix:</b> its seven CVEs list ",
 "&ldquo;8.0.0 affects versions prior to <b>8.0.25</b>&rdquo; (released 2026-07-03) and prior to ",
 "<b>7.0.23</b> (2026-02-17), so an operator who reads the newest, largest batch and lands on 8.0.25 is ",
 "<i>still exposed to the 9.3 disclosed the day before</i>. The authoritative floor today is 9.0.3 or 8.0.29. ",
 "(2) <b>Ops Manager 7.0 has been EOL since 2026-02-28</b> with a final build of 7.0.23, and the 9.3's ",
 "version table covers only 9.0 and 8.0 &mdash; it makes no statement about 7.0 at all, so a 7.0 operator ",
 "gets neither a status nor a remedy. For 7.0 this is <b>no fix, permanently</b>."))
PR.setfield(led, 'mongodb-155101-opsmanager-unauth-global-owner-reset-no-build', 'due',
 "<b>FIXED in 9.0.3 / 8.0.29</b> (both 2026-12-03, named in the release notes) &middot; "
 "the 12-23 batch's 8.0.25 floor is BELOW the fix &middot; Ops Manager 7.0 EOL 2026-02-28, no fix ever")

# --- 2. Vite: the advisory's named 8.2 floor is not installable; 8.2.6 is. 5.x/4.x have no fix.
PR.append(led, 'vite-ghsa-p4f5-91-no-cve-two-fix-versions-404', 't', join(
 " ", CORR, "<b>the advisory's named 8.2 floor does not exist as an installable artifact, measured against ",
 "the registry today.</b> <code>registry.npmjs.org/vite/8.2.5</code> returns <b>HTTP 404</b> and ",
 "<code>/vite/8.2.6</code> returns <b>200</b> &mdash; there is no 8.2.3 or 8.2.5 in the registry at all. ",
 "So the row's two readings were both half right: the advisory's floor is 8.2.5 and the <i>installable</i> ",
 "8.2 floor is 8.2.6, and an engineer who follows the advisory literally concludes the 8.2 line is ",
 "unpatched. The other four named floors (8.3.7, 8.1.7, 7.3.8, 6.4.6) all resolve, published 2026-11-09. ",
 "OSV's semver range <code>[8.2.0, 8.2.5)</code> happens to classify 8.2.6 as fixed, so tooling is right ",
 "where the human-readable advisory is wrong. <b>And the floor table has a bottom:</b> the advisory's ",
 "lowest patched version is <b>6.4.6</b>, so <b>Vite 4.x and 5.x have no fix and none is coming</b> &mdash; ",
 "last 5.x is 5.4.21 (2025-10-20) carrying 9 open advisories, last 4.x is 4.5.14 (2025-04-30) carrying 13, ",
 "the KEV entry among them in both. On those lines the remedy is a major upgrade, which is a project."))

# --- 3. .NET 142748: the December updates were never offered to Hyper-V systems.
PR.append(led, 'dotnet-framework-142748-kev-due-tomorrow-ransomware', 't', join(
 " ", ENR, "<b>the December updates were never offered to Hyper-V systems, so a clean December scan on ",
 "those hosts was a false green rather than merely blind.</b> MSRC revision <b>2.2 on 2026-12-23</b> states ",
 "the December updates &ldquo;were not being offered to Hyper-V systems&rdquo; and that Microsoft fixed the ",
 "<i>update-offering metadata</i> &mdash; not the patch. On an actively-exploited, ransomware-linked 9.8 ",
 "whose KEV date had already passed, that means the usual evidence chain failed at its first link: the host ",
 "reported nothing outstanding because nothing was ever offered to it. <b>Re-scan every Hyper-V host; a ",
 "December result predating 2026-12-23 means nothing.</b> <code>Customer Action Required: Yes</code>."))

# --- 4. Redshift ODBC: the only served 2.x build is documented nowhere.
PR.append(led, 'redshift-odbc-1x-eos-dec31', 't', join(
 " ", ENR, "<b>with six days left on the clock, the migration target itself is undocumented.</b> ",
 "<b>ODBC 2.3.2.0</b> is the current build &mdash; the S3 artifact resolves HTTP 200 at 4,915,200 bytes with ",
 "<code>Last-Modified: Thu, 17 Dec 2026 21:22:37 GMT</code>, alongside 2.3.1.0 (11-19) and 2.3.0.0 (10-19), ",
 "while 2.4.0.0 and 2.3.3.0 both 403, so the bucket probe discriminates. But <code>odbc20-previous-versions",
 "</code> tops out at <b>2.3.1.0</b>; the Windows install page carries <b>zero</b> version strings and zero ",
 "<code>.msi</code> links in <i>both</i> doc variants (so this is not markdown content loss); ",
 "<code>odbc20-download-driver.html</code> 302s at 273 bytes; and the GitHub CHANGELOG that AWS's own ",
 "install page calls &ldquo;the latest information about ODBC driver changes&rdquo; stops at <b>v2.2.3 ",
 "(2026-09-10)</b>, three releases behind. ODBC 2.2.0 alone shipped nine documented behavior changes, so ",
 "&ldquo;undocumented 2.3.x&rdquo; is not a small gap &mdash; you install it and test it blind."))

json.dump({"led": led, "parent": parent}, open('ledger_164.stage1.json', 'w'))
print("stage1 corrections applied: 4 rows touched")
for k in ['mongodb-155101-opsmanager-unauth-global-owner-reset-no-build',
          'vite-ghsa-p4f5-91-no-cve-two-fix-versions-404',
          'dotnet-framework-142748-kev-due-tomorrow-ransomware',
          'redshift-odbc-1x-eos-dec31']:
    sec, r = PR.find(led, k)
    assert ('CORRECTED 2026-12-25' in r['t']) or ('ENRICHED 2026-12-25' in r['t']), k
    print("  ok [%s] %-58s t=%d chars" % (sec, k[:58], len(r['t'])))
