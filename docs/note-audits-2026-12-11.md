# Lane audits of my per-lane notes (handoff rule 9) — run 2026-12-11

1. snowflake — REFUTED my note "the DMF grant was measured 12-09 as still pending or in
   progress a day AFTER its stated completion date". The lane read the individual BCR pages:
   BCR-2471 and BCR-2472 both carry the change-log row "10.44 rollout completed 09-Dec-26",
   and BCR-2491 completed 12-08. The "pending or in progress" string a reader sees today
   comes from a STALE BANNER on the 10.44 release-notes page (still titled "(Preview)",
   change log untouched since 12-08). Three Snowflake surfaces disagree.
   RULE: the dated change-log row on the individual BCR page is the vendor's completion
   signal; the release-notes banner is not.
2. snowflake — PARTIALLY REFUTED my note "the opt-out had to be set before the grant existed
   and does not revoke one afterwards". The precondition half is right for the PARAMETER, but
   BCR-2471 documents SNOWFLAKE.LOCAL.REVOKE_FROM_PUBLIC_APPLICATION_ROLE, which removes an
   existing grant and records the revocation so later upgrades honour it. An account that
   missed the pre-set has a durable documented remedy. (The MANAGE DATA QUALITY half —
   "no parameter at all" — was confirmed verbatim, as was the sandbox opt-out's 2027-02-20
   expiry.)
3. nl2sql — REFUTED my note "your lane is the one most likely to be genuinely quiet; `slow`
   is an honest answer". The arXiv API returned 27 text-to-SQL papers inside the 30-day
   window, plus 4 in-window BIRD submissions, 2 LiveSQLBench, 9 sqlglot releases and a
   WrenAI release. Busiest kind of window, not a quiet one. I pre-framed the lane's result.
4. nl2sql — CORRECTED the SHARED_RULES / board line "OpenAI ends self-serve fine-tune
   CREATION on legacy models (12-15)". Wrong in the direction that matters: it is ALL
   self-serve fine-tuning, not legacy models; it is not only creation (the dashboard tab and
   the /v1/fine_tuning read paths, /alpha/graders/run, /alpha/graders/validate and
   /model_limits all shut down, so past job history and grader configs become unreadable);
   and the cutoff MOVED UP from 2027-01-06. -> BOARD CORRECTION for
   events/openai-selfserve-finetune-creation-ends-dec15.
5. databricks — HALF-REFUTED my note "Databricks retires the same ids with its OWN
   non-derivable mapping ... do not assume the two surfaces map the same way". Two of the
   three pairs are IDENTICAL to OpenAI's published pairs (mini -> gpt-6.1-terra,
   nano -> gpt-6-luna); only base gpt-5 -> GPT-6.1 Sol must be read off Databricks' table.
   The genuine divergence is BEHAVIOURAL, not nominal: Databricks retires only
   pay-per-token for gpt-5 and gpt-5-mini, and withdraws provisioned throughput for nano,
   which also gets NO redirect. I over-claimed the nominal difference and missed the real one.
   Three notes CONFIRMED by the same lane: the no-flag Delta finding (and it added the scope
   I omitted - DBR 19+/serverless only, no LTS runtime affected), block_default_mcp_access
   on three pages and nowhere else (plus: the tag is not pre-created, so the opt-out is two
   steps and the window has closed), and the 6h->24h idle timeout.
6. fabric — all three notes CONFIRMED, one REFINED. The "deliberately undated" Fabric row is
   correctly undated (only surface is a community blog giving "By mid-December 2026" and
   "Beginning January 2027"; three Learn pages and the REST reference carry the change
   NOWHERE). RSS intermittent, not blocked: HTTP 200 at 792,035 bytes with 60 full post
   bodies on the FIRST attempt. REFINEMENT that matters: MSRC CVRF is indeed where
   `Customer Action Required` lives, but it is NOT a useful discriminator in December --
   Yes on 2,515 of 2,520 records, No on 5. My note implied the field does the filtering;
   this month it does not.
7. mobile — three notes CONFIRMED and SHARPENED, one REFUTED. Japan PSA: confirmed, and
   sharpened in the way that matters -- the published 2026-12-01 is NOT the operative date;
   the linked Payments Center form states no date at all and defers to "the deadline stated
   in your invitation", so the deadline is PER-ACCOUNT, and a single Japan-billing-address
   purchase can pull in an app not distributed in Japan. Brotli/iOS disjoint-population note:
   confirmed by reading all three Apple pages (present in 27.2.1 and 26.7.3, ZERO occurrences
   in 18.7.12, whose device list is exactly the four models that cannot upgrade). Play Billing
   `android skills add`: confirmed verbatim, two instances. REFUTED: "your lane is often
   legitimately ok or slow" -- second lane today to have my pre-framing of its result refuted.
   LESSON ABOUT MY OWN PROMPTS: I wrote a likely-status hint into two prompts (nl2sql, mobile)
   and both lanes came back urgent. A note about what a lane will FIND is not context, it is a
   prior, and it has no business in the prompt.
8. frontend — all four notes CONFIRMED, two SHARPENED, plus a carried framing CORRECTED.
   The 12-15 Next.js release: confirmed verbatim (8 High / 1 Medium / 1 Low), and my note
   UNDERSTATED two things - there is also a Medium in Vercel's own Next.js integration (a
   platform-side fix you cannot upgrade into), and the patch lands on the 16.5.x line, so a
   reader on 16.4.x faces a MINOR upgrade, not a patch; no 15.5.x backport is stated even
   though November patched two lines. Nuxt/npm-audit: confirmed, and the three missing
   advisories identified by id with per-version controls (4.6.2->5, 4.6.3->4, 4.6.4->0,
   3.21.11->6), which is what makes the gap per-ADVISORY rather than per-host. Vercel counts:
   exact, with one framing correction - they are NEXT.JS advisory counts, not Vercel-wide.
   Storybook/next-upgrade affordances: confirmed out of the published tarball and the docs.
   CORRECTION to a carried framing: CVE-2026-125350's KEV record says `forensicTriage: No`,
   so the overdue obligation is BOD 26-04 patching, not forensic triage.
9. devops — my k8s v1.38 note CONFIRMED and SHARPENED. The lane re-read `release-1.38`'s
   cmd/kubelet/app/server.go and reproduced it: `getCgroupDriverFromCRI` still catches
   codes.Unimplemented, logs, and returns nil, so the kubelet STARTS -- and the new detail is
   that the `CRILosingSupport` metric label moved from "1.38.0" on release-1.37 to "1.39.0" on
   release-1.38, i.e. the advertised deadline moved forward exactly one release between
   branches. No LegacyCgroupDriverFallback gate in v1.38 (zero matches) and nothing in
   CHANGELOG-1.38.md. Structural cause restated: the Sneak Peek was published 2026-11-23, a
   week AFTER the 11-16 code freeze. The lane also named the REAL v1.38 kubelet-won't-start
   trap, which was not in my note at all: /etc/subuid ranges ending at or past 4294967295.
10. formats — THE DAY'S SHARPEST REFUTATION, and it is a refutation of a CONCLUSION rather
   than of a fact. I handed this lane two greps and the inference built on them. Both greps
   are CORRECT ("positional" = 0 in PROTOCOL.md on master; DELTA_MISSING_STRUCT_FIELDS_IN_WRITE
   = 0 in delta-error-classes.json on master) and the inference -- "so OSS Delta Spark gets
   neither the fix nor the error" -- is WRONG. Measured at the v4.4.1 TAG:
   `DELTA_RESOLVE_MERGE_UPDATE_STRUCTS_BY_NAME` is present with createWithDefault(TRUE), so
   released OSS Delta already matches struct fields by name inside MAPS, and it raises
   DELTA_UPDATE_SCHEMA_MISMATCH_EXPRESSION (SQLSTATE 42846) when a source field is missing.
   The map half landed upstream in May 2025 (#4584). The GENUINE gap is the ARRAY path, which
   landed on master 2026-11-23 and is in no release (no OSS Delta release in window;
   <release> 4.4.1, 2026-10-05) -- so it is a release lag, not an absence.
   Also corrected: DELTA_MISSING_STRUCT_FIELDS_IN_WRITE belongs to the `saveAsTable` change,
   NOT to MERGE/UPDATE (which names no error class at all), so pairing that grep with the
   MERGE story measures the wrong thing. And the Databricks item is FOUR changes scoped to
   DBR 19+/serverless, worded "on or after December 10".
   LESSON: a correct grep plus a wrong frame reads exactly like a finding. Checking the tag a
   user actually installs, rather than master, is what separated them.
11. formats — my "verify from the project's own milestone" instruction would have produced a
   FALSE NEGATIVE on the Iceberg 1.13.0 freeze: the GitHub milestone reads "No due date" (as
   do all nine open milestones). The 2026-12-15 date is real; the authority is the release
   manager's plan on dev@, read via lists.apache.org mbox.lua because the list HTML is an
   empty SPA. I named the wrong surface.
12. formats — delta-rs note CONFIRMED and sharpened: python-v1.7.0 is the fix, and it carries
   a Python >=3.11 floor, so `pip install -U deltalake` on 3.10 resolves 1.6.6 and exits 0,
   leaving the silent assignment-drop in place.
13. aihw — both SOURCE corrections I forwarded from 12-10 were CONFIRMED independently, which
   is the propagation working for once: phoronix.com 403s to curl with a Chrome UA (5,049-byte
   Cloudflare interstitial) and rss.php returns 200 / 32 items / description 101-876 chars
   (median 251); amd.com is NOT 503 (product-security index 200 at 368,238 bytes, all four
   bulletin pages 200, ir.amd.com index and detail pages 200). New and better than either:
   `git clone --depth 40 https://github.com/NVIDIA/product-security` gets every bulletin plus
   CVE_index.csv and the revision history in one call, and api.github.com / `gh api` are both
   blocked for that repo.
14. aidaily — REFINED my GPT-5 survivors framing, and the refinement is the useful half. I
   said "gpt-5.1, 5.2, 5.3-codex, 5.4, 5.4-mini, 5.4-nano and 5.5-cyber-preview all SURVIVE
   with later entries". Only FOUR of the seven have a later shutdown row (5.1, 5.3-codex and
   5.4-nano at 2027-04-01; 5.5-cyber-preview at 2027-02-01). **gpt-5.2, gpt-5.4 and
   gpt-5.4-mini have NO model-shutdown row at all** -- they appear only in the
   feature-deprecation table (EU data residency with service_tier fast/priority, 2027-01-11).
   They survive by ABSENCE, so an audit that enumerates the Upcoming table to answer "what
   gpt-5.x do I still have" will not find them. The core warning held: a `gpt-5` substring
   audit over-reports today's wave AND misses o3/o3-pro.
15. redshift — the security-sweep baseline I handed it was CONFIRMED byte-for-byte (md 51,582
   / 36 headings vs HTML 80,724 / 39; cluster-versions 142,839 / 96 vs 234,207 / 97), all 11
   markers zero across all four files (44 zero counts), with positive controls. Patch-208
   claim confirmed on both halves. The ODBC one-day self-contradiction confirmed. TWO additive
   corrections to my notes: (a) the soft-404 control is REDIRECT-SENSITIVE -- 302 at 273 bytes
   without -L, but `curl -L` turns it into HTTP 200 at 2,319 bytes pointing at the guide root,
   which is the old pre-12-04 signature and reads like a real page to a size check; so the
   cheap negative is %{http_code} WITHOUT -L, or %{url_effective} with it. (b) the ODBC
   doc-linked branch is THREE releases behind, not two.
16. oltp — the MySQL reversal HOLDS on all seven trains (confirmed from primary.xml.gz in
   each repo), with THREE corrections to my wording. (a) "every one staged BEFORE the
   2026-11-17 advisory" is not quite right: six RPMs are timestamped 11-07..11-12, but
   **Cluster 8.0's 8.0.51 is timestamped 2026-11-17, the advisory day itself**, and MySQL's
   RELEASE NOTES date 8.4.13.1 and 26.10.0.1 to 2026-11-24, a week AFTER -- so "staged
   before" is true of the repo and false of the docs, a 14-day gap between two surfaces of
   one vendor. (b) The three-answers edge reproduced exactly, with controls (fabricated
   8.4.99 and never-published 8.4.12 both 404). (c) The 9.7 edge is sharper than I wrote:
   in mysql-innovation-community BOTH 9.7.4 and 9.7.4.1 404 -- that repo jumps
   9.6.0 -> 26.7.0 -> 26.10.0.1, so an innovation-pinned host is offered a YEAR-NUMBERED
   major, not the 9.7 fix.
17. oltp — two of my counts were wrong. "Pgpool-II's FIVE frontend-reachable memory-safety
   bugs" over-counts by one: seven fixes, FOUR plainly client-reachable. "all THREE Vitess
   GHSAs" is SEVEN (the 2026-12-02 drop), all seven 404 at OSV -- so the "not found" half is
   right for a larger set than I claimed. And "CockroachDB's TWO non-composable same-day
   advisories" is THREE; 25.2.28 is the correct floor across the two naming v25.2 but is NOT
   the current build (25.2.29/30/31 have since shipped), and 25.2.28 itself predates the
   advisories that name it by a week.
18. appdev — Tomcat note CONFIRMED with two additions (the "not yet released" string is an
   <h3> pull-right span, not prose; the CVE-absence from the changelog holds on ALL THREE
   lines). go-getter CONFIRMED with a framing correction: the two CVEs are absent from
   vuln.go.dev ENTIRELY and absent from OSV BY PACKAGE QUERY ONLY -- they exist there as
   CVE-* ids with GIT-only ranges and no `package` object -- and Terraform's pin AT the known
   floor is the trap, not an error. bugs.openjdk.org 403 confirmed for curl AND WebFetch
   including the REST endpoint.
19. appdev — CALIBRATION NOTE I should have written myself: my npm-audit counts ("72 of 72",
   "22 at score 0") did NOT reproduce, because they are a property of the PACKAGE SAMPLE, not
   of the endpoint. The lane measured 142/142 with no `cve` field and 28 at 0.0 -- and found
   THREE criticals at 0.0 where my note said one. The shape is confirmed and stronger; the
   numbers are not transferable. **Quote the sample whenever quoting a count.** This is the
   dated-figure rule (12-10) applied to sample-dependent figures rather than to time.
20. aiappdev — the LiteLLM and MCP floor claims REPRODUCED EXACTLY, which is worth recording
   because confirmations have been rarer than corrections today: `>=1.100.4` admits precisely
   six vulnerable builds, `>=1.104.0` rejects precisely twenty patched ones, `mcp>=1.30.0`
   admits precisely four, and the two MCP fix releases did land the same day (2026-09-07).
   REFINEMENT that is better than the claim: all 20 builds `>=1.104.0` rejects sit on lines
   that are now DEAD (1.101/1.102 stopped 2026-10-08, 1.103 at 1.103.11 on 11-10), so
   `>=1.104.0` is the correct single-expression floor TODAY at no cost -- it was
   over-restrictive five days ago and is not any more. **A floor's correctness has a shelf
   life.** Also: the pydantic-ai-harness figures reproduced to the byte (19 files, 443,398
   bytes, +11.75% in 14 days with the file COUNT unchanged, so the corpus is being edited
   rather than extended).
21. aiappdev — HANDED BACK A NEGATIVE I need to act on: the carried claim "Gemini 3.8 Flash
   rates double on 2027-01-01, line-wide, and 3.6 Flash doubles identically" could NOT be
   corroborated. The AI Studio changelog carries no such entry; its only 2027 pricing item is
   the Gemini 4 caching change effective 2027-01-12, which does not touch 3.x. The lane named
   the surface it read and handed the negative over rather than repeating the claim. That
   claim is on OUR BOARD and in today's obligations roster -> board probe below.
21b. RESOLVED by probing the board, and it is handoff rule 4 again: the board was ALREADY
   RIGHT and the lane's negative is a SURFACE MISMATCH, not a refutation.
   `events/gemini-38-flash-intro-pricing-ends` carries a 12-04 correction saying exactly why
   the changelog has nothing: Google does not label this introductory or promotional -- the
   two dates sit INLINE IN THE RATE CELLS of the pricing page ("$0.75 through December 31,
   2026" / "$1.50 starting January 1, 2027"), "which is why it reads as an expiry only if you
   came looking for one". The board also already records that 3.6 Flash and the Flash-Lite
   TTS line carry the identical doubling. So: the claim stands, the lane read the wrong
   surface, and my obligations-roster wording should have NAMED the pricing page instead of
   leaving the lane to find it. Two lanes today (formats on the Iceberg milestone, aiappdev
   here) were sent to a surface that does not carry the fact. **When a roster row asserts a
   date, it must name the surface that carries it.**
22. mongodb — REFUTED the `versionType: "custom"` tell that I forwarded from 12-10. I wrote
   "all the records carrying them use versionType: custom -- the same tell as LiteLLM's".
   Measured: `custom` is MongoDB's HOUSE STYLE for every X.0-line entry in the batch.
   CVE-2026-141604 carries `custom` on `8.0 < 8.0.40` and `7.0 < 7.0.50`, both of which EXIST,
   and `semver` on its 8.3.0 entry -- the phantom-build records look identical to the real
   ones. The only test that worked is resolving the named build against full.json, the git
   tags and a ranged fastdl GET (403 vs 206). A field that is constant across a vendor cannot
   discriminate within that vendor.
23. mongodb — A CORRECTION-OF-A-CORRECTION, which is handoff rule 6 firing on our own notes.
   12-10 declared the "MongoDB audit tool emits false positives on collated indexes" claim
   UNSOURCEABLE and said the measured defect in that path is a CRASH (CVE-2026-141639), and I
   forwarded that verdict. **Both halves exist and they are different tickets.**
   SERVER-132620 / CVE-2026-141631 IS the false-positive bug -- `mongod --validate` reports a
   collated index as having extra index entries for a document's own freshly-written data,
   because ICU wrote memory-state-dependent bytes into the comparison key (MongoDB's own
   words: "Reproduces on current master by writing and validating with the same binary, so
   this is NOT storage-level data corruption"), and those bytes decode as a stray heap
   pointer, which is why it is also filed as an info leak. SERVER-137592 / CVE-2026-141639 is
   the separate crash. So 12-10's retraction was wrong, my forwarding of it was wrong, and a
   reader who resynced a replica on a pre-patch "inconsistent collated index" verdict did it
   for nothing. **Two bugs in the same integrity-checking path: the tool you reach for to
   detect corruption was both lying and crashing.**
24. oracle — CORRECTED my source note: `mikedietrichde.com` is REACHABLE today by curl with a
   browser UA (/feed/ 200 at 106,502 bytes with 25 items; homepage 200 at 232,958; three full
   article bodies retrieved). My note, forwarded from 12-10, said it was unreachable by every
   route tried. **Record it as intermittent, not dead** -- and it carried the lane's best
   three findings (the dual OJVM 19.33 bundles, the damaged xmlparserv2.jar, AutoUpgrade
   26.7.2). Also corrected: the Exadata doc URL stem is
   `whats-new-oracle-exadata-system-software-release-26_2.html`; the form without `oracle-`
   404s. CONFIRMED: the oracle.com 404 baseline is exactly 2,847 bytes (control-verified),
   public-vuln-to-advisory-mapping.html serves at 4,386,743 bytes, the 12-15 CSPU date,
   blogs.oracle.com 403 on all four routes to both clients, and the connor-mcdonald.com
   client inversion (429 to curl, full feed to the fetcher).
25. oracle — EXPANDED my PHP2Shell note far beyond what I handed it. I said the KEV entry is
   filed under "PHP Group / PHP" with NVD CPEs naming no Oracle product, so a CPE-driven
   sweep returns clean. Confirmed -- and the scope is TEN Oracle products, not the one I
   named: eight Communications products plus **Oracle Secure Backup 19.1.0.0.0-19.1.0.1.0**
   AND **Oracle Solaris 11**, every one CVSS 9.8 unauthenticated over HTTP. Two further facts
   I did not have: Rev 2 (2026-10-26) is what ADDED Secure Backup, so anyone who triaged
   against Rev 1 on 10-25 got a correct "no Oracle DB-family product affected" that was wrong
   a day later; and Rev 3 (2026-11-06) DELETED the sentence promising further updates, so the
   advisory is now CLOSED to further patches and the ten-product list is final.
26. dbhw — the best measurement work of the day on my own notes, and it REFINED two of them
   in opposite directions. (a) TPC soft-404: CONFIRMED (HTTP 200, 109,672 bytes,
   <title>TPC-Error 404</title>) and then SHARPENED past my own claim. I wrote "neither
   status code nor body size identifies it". Wrong on the second half: **109,672 bytes is the
   TPC soft-404's FIXED size** -- six further bad TPC URLs each returned exactly 109,672
   bytes, so a body-size EQUALITY test against that constant is a reliable detector on this
   host, even though a generic size heuristic is not. (b) Column order: CONFIRMED for the
   Advanced Sort view and the trap is WORSE than I said -- it is VIEW-DEPENDENT.
   `tpch_last_ten_results5.asp?version=3` REVERSES the order (Date Submitted first, System
   Availability eighth), and the two views label the price column `Price/QphH` vs
   `Price/kQphH`. A positional parser written against one silently mis-reads the other.
   (c) `repo1.maven.org` 429: REFINED -- it is not a cliff after a threshold. Five
   back-to-back fetches gave 5x200; twelve gave two 429s INTERLEAVED among successes. So a
   loop that breaks on the first 429 under-collects, and one that ignores status codes
   silently records a missing version.
   (d) NEW finding neither note carried: neither TPC results view exposes `Status`, yet both
   include **In Review** submissions -- so mining those tables treats unreviewed submissions
   as published results.
27. challengers — the Brotli control matrix I handed it CONFIRMED IN FULL (1.0.9->0, 1.0.10->1,
   1.1.0->0, 1.1.1->1, 1.2.0->0, 1.2.1->1, master->1 against google/brotli) and then sharpened
   AGAINST my own framing: my note said "three patched upstream releases where CISA's note links
   one". That UNDERSTATES NVD -- NVD's own description names all three fixed releases
   ("1.0.10 or 1.1.1 or 1.2.1") with three matching versionEndExcluding CPE ranges. Also
   confirmed the vendored-not-attributed half: DuckDB's third_party/brotli/common/version.h at
   v1.5.6 still reports 1.1.0, so the bundled version string is useless in both directions.
28. challengers — CORRECTED my StarRocks claim to a different release AND a different root
   cause. I said "StarRocks could leave two live rows per primary key" as an in-window item.
   The wording appears TWICE in StarRocks' notes: at 4.1.6, dated 2026-09-30 and therefore 42
   days BEFORE this window opened (PR #78797, column-upsert publish superseding its own
   segments), and at 4.0.18, dated 2026-11-13 and in window (PRs #81204/#81206/#81250, three
   shared-data PK RECOVER bugs). Different line, different mechanism. If my note pointed at
   4.1.6 it was out of window.
29. challengers — CORRECTED my Mintlify affordance note, and the correction is two corrections.
   (a) `motherduck.com/docs` is **Docusaurus 3.10.2, not Mintlify**, and its .md variant carries
   NO llms.txt pointer at all -- that third of my claim does not hold. (b) The mechanism is
   TWO mechanisms, and I conflated them: the `aria-hidden` / `data-agent-docs-index` blockquote
   is the Mintlify-side passive pointer, but the YAML front-matter `agent:` block is
   **Cloudflare AI Search**, and it is an ACTIVE instruction carrying a callable endpoint
   (`/.well-known/search?q={query}`) and a method -- a materially bigger ask than a passive
   index pointer. clickhouse.com/docs and docs.firebolt.io carry both.
