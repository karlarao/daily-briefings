#!/usr/bin/env python3
"""Edition-163 ledger corrections, applied BEFORE any section is generated (09-14 rule).

House style, per the 09-18 and 09-20 findings: build every HTML block by
CONCATENATION with explicit str(), never %-formatting -- five separate
collisions with literal % signs and generated cite() output are on record.
"""
import json, sys

LED = 'lens/ledger_wip.json'
SRC = 'lens/parent_ledger.json'
C, E = "<span class='corr'>", "</span>"


def join(*parts):
    return "".join(str(p) for p in parts)


def main():
    led = json.load(open(SRC))
    applied = []

    def get(sec, k):
        for r in led[sec]:
            if r['k'] == k:
                return r
        raise SystemExit('missing %s/%s' % (sec, k))

    def splice(r, old, new, field='t'):
        s = r[field]
        assert old in s, 'NOT FOUND in %s: %r' % (r['k'], old[:70])
        r[field] = s.replace(old, new, 1)

    def prepend(r, note, field='t'):
        r[field] = join(note, ' <hr>', r[field])

    # --- 1 ClickHouse Cloud freeze: security and bug fixes CONTINUE during it ----
    r = get('events', 'clickhouse-cloud-rollout-freeze-dec23-jan3')
    splice(r, "A freeze already ran 2026-11-24 to 12-01.", join(
        "A freeze already ran 2026-11-24 to 12-01. ", C,
        "SHARPENED 2026-12-24 &mdash; &ldquo;nothing ships&rdquo; is wrong in the direction that matters.", E,
        " The vendor suspends <b>major releases and new features</b> &mdash; &ldquo;even for services with a scheduled upgrade"
        " window&rdquo; &mdash; while stating that it <b>&ldquo;will continue to apply security and bug fixes during the freeze"
        " period&rdquo;</b>. An emergency security patch can therefore still land mid-freeze; only feature rollouts are held."
        " Two rollouts are parked mid-flight with every downstream date <code>TBD</code>: 26.10 Fast started 2026-12-16 and"
        " 26.8 Regular started 2026-12-08. OSS tagging is unaffected &mdash; five stable builds were tagged during the freeze,"
        " including both LTS lines."))
    applied.append('clickhouse-cloud-rollout-freeze-dec23-jan3')

    # --- 2 Databricks 14-day credential wave: tier qualifier belongs elsewhere ---
    r = get('events', 'databricks-first-14day-credential-expiry-wave-dec31')
    splice(r, "In any Databricks account created on or after 2026-12-17 (Enterprise tier; Premium on Azure), a",
           "In any Databricks account created on or after 2026-12-17, a")
    splice(r, "so anything minted on the cutover day stops authenticating on 2026-12-31.", join(
        "so anything minted on the cutover day stops authenticating on 2026-12-31. ", C,
        "CORRECTED 2026-12-24 on two particulars.", E,
        " (1) <b>The Enterprise/Premium qualifier this row carried belongs to a different change.</b> The credential section"
        " carries no tier sentence on AWS, GCP or Azure; the tier wording sits on the <b>network-access-control</b> requirement"
        " one section above it, and is worded differently on each of the three clouds."
        " (2) <b>No Databricks surface publishes 2026-12-31 at all</b> &mdash; that date is arithmetic (12-17 + 14), i.e. the"
        " <i>earliest</i> possible expiry, and each following day retires that day's cohort. It is a rolling wave, not a cliff."
        " Existing accounts are untouched until <b>2027-03-15</b>, when the 14-day default and the one-year maximum reach everyone."))
    applied.append('databricks-first-14day-credential-expiry-wave-dec31')

    # --- 3 Lakewatch: a migration path exists, and it is lossy --------------------
    r = get('events', 'databricks-lakewatch-query-page-retired-jan1-no-migration')
    splice(r, "and <b>saved queries are not migrated for you</b>", join(
        "and <b>saved queries are not migrated for you</b> ", C,
        "CORRECTED 2026-12-24 &mdash; a migration path does exist, and this row's own key (&ldquo;no-migration&rdquo;)"
        " now overstates the loss.", E,
        " Each query carries a <b>Migrate to Exploration</b> button beside Run query, but the query arrives as a <i>new unsaved"
        " draft</i> you must run to save, and &ldquo;its revision history, permissions, favorites, and results don't carry"
        " over&rdquo;; non-<code>WHERE</code> refinement stages are inlined into the SQL. The key is kept for continuity rather"
        " than accuracy. The sharper finding is unchanged: <b>Query</b> appears in the sidebar only if <i>you personally</i>"
        " created queries, so an admin sweeping the workspace cannot see whose queries are about to go."))
    applied.append('databricks-lakewatch-query-page-retired-jan1-no-migration')

    # --- 4 Apple CoreGraphics 86950: the 18.7 train IS fixed ---------------------
    r = get('patch', 'apple-coregraphics-86950-exploited')
    prior_due = r['due']
    r['due'] = ("KEV due 2026-10-13 (<b>72d PAST DUE</b>) &middot; <b>fixed on 18.7 (18.7.11) and 26.7 (26.7.1);"
                " unfixed only on iPadOS 17.7</b>")
    prepend(r, join(
        C, "CORRECTED 2026-12-24 &mdash; this row said &ldquo;no fix at all for the iOS 18.7 train&rdquo;, and that is wrong.", E,
        " The mobile lane read Apple's own advisories: <b>18.7.11 (2026-10-26) lists CoreGraphics / CVE-2026-86950 for iPhone XS,"
        " XS Max, XR and iPad 7th generation</b>, and 26.7.1 (2026-09-28) covers the 26.7 devices. The genuinely unfixed rung is"
        " <b>iPadOS 17.7</b> &mdash; neither 17.7.11 (May 2026) nor 17.7.12 (Dec 2026) carries it &mdash; i.e. iPad Pro 12.9&Prime;"
        " 2nd gen, iPad Pro 10.5&Prime; and iPad 6th gen: three models, not a whole train."
        " <b>Why the board had it wrong is the part worth keeping: CISA's own <code>notes</code> field for this CVE lists"
        " advisories 149226 / 149228 / 149229 and NOT 149225</b>, which is the legacy-train advisory that actually carries the fix."
        " A reader following the KEV entry's own references could not have found it. Prior due text read: ", prior_due))
    applied.append('apple-coregraphics-86950-exploited')

    # --- 5 Apple 145459: due TOMORROW, exactly twelve stranded models -------------
    r = get('patch', 'apple-145459-mobilebackup-rce-exploited-no-fix-below-ios27')
    r['due'] = ("<b>CISA KEV due 2026-12-25 (TOMORROW)</b> &middot; <code>forensicTriage: Yes</code> &middot; exploited"
                " &middot; fixed <b>iOS/iPadOS 27.3.1 only</b> (2026-12-21)")
    prepend(r, join(
        C, "RE-MEASURED 2026-12-24 against the live catalog (<code>catalogVersion 2026.12.23</code>): due <b>TOMORROW</b>, and the"
           " stranded population is <b>exactly twelve device models</b> across three legacy trains.", E,
        " iPadOS <b>26.7.5</b> &mdash; iPad Pro 12.9&Prime; 3rd gen, iPad Pro 11&Prime; 1st gen, iPad Air 3rd gen, iPad 8th gen,"
        " iPad mini 5th gen (5). iOS/iPadOS <b>18.7.13</b> &mdash; iPhone XS, iPhone XS Max, iPhone XR, iPad 7th gen (4)."
        " iPadOS <b>17.7.12</b> &mdash; iPad Pro 12.9&Prime; 2nd gen, iPad Pro 10.5&Prime;, iPad 6th gen (3)."
        " All three same-day builds carry <b>only</b> the unrelated boringssl CVE-2026-114015, and 27.3.1's &ldquo;Available"
        " for&rdquo; line starts at <b>iPhone 11 and later</b>, so none of the twelve can upgrade into the fix &mdash; the remedy"
        " is replacement or removal from scope, not patching. Apple published <b>no CVSS at all</b>; NVD's only metric is a"
        " <b>Secondary 7.0 HIGH</b>, so a Critical-only gate drops an actively-exploited RCE on its due date."))
    applied.append('apple-145459-mobilebackup-rce-exploited-no-fix-below-ios27')

    # --- 6 DuckDB brotli: 2.0.0 is unpatched too ---------------------------------
    r = get('patch', 'duckdb-14-15-stranded-brotli-kev')
    prepend(r, join(
        C, "SHARPENED 2026-12-24 &mdash; this row's key says &ldquo;14-15&rdquo; and the exposure is wider:"
           " <b>2.0.0 LTS ships the unpatched decoder too</b>.", E,
        " Verified at the tags today with the symbol test this board has validated against upstream controls &mdash;"
        " <code>grep -o BLOCK_SWITCH third_party/brotli/dec/decode.cpp | wc -l</code> returns <b>v1.5.6 &rarr; 0,"
        " v2.0.0 &rarr; 0, v2.0.1 &rarr; 1</b>. The only build carrying the fix is <b>2.0.1</b>, so the vendor's still-supported"
        " 1.5 line (documented to 2027-03-01, nothing shipped since 2026-09-28) has <b>no reachable fix short of a major-version"
        " jump</b>, and the next release of any kind is 2.0.2 on 2027-01-13. The bundled <code>version.h</code> is unreliable in"
        " both directions, so the symbol is the only honest detector. KEV's required action says to &ldquo;discontinue use of the"
        " product if mitigations are unavailable&rdquo;."))
    applied.append('duckdb-14-15-stranded-brotli-kev')

    # --- 7 MongoDB 118383: reachable fix is 8.0.37 / 7.0.48 ----------------------
    r = get('patch', 'mongodb-118383-preauth-uaf-replication-no-82-no-percona')
    prepend(r, join(
        C, "CORRECTED 2026-12-24 &mdash; the reachable fix is <b>8.0.37 / 7.0.48</b>, not the 8.0.40 / 7.0.50 this row carried.", E,
        " MongoDB's advisory and the Jira <code>fixVersions</code> on both tickets agree on <b>9.0.7 / 8.3.16 / 8.0.37 / 7.0.48 /"
        " 6.0.30 / 5.0.35 / 4.4.32</b>, all released 2026-10-30, and every one of those seven downloads today (8.0.37 ="
        " 105,803,363 bytes, 7.0.48 = 87,260,049, 9.0.7 = 155,671,713, gzip magic verified by range GET). <b>8.1 and 8.2 carry no"
        " fix and no CPE row.</b> NVD primary is <b>10.0</b>, above the CNA's 9.0 (3.1) and 9.5 (4.0). One measurement worth"
        " carrying for every future reachability check on this vendor: <code>fastdl.mongodb.org</code> answers <b>403, not 404</b>,"
        " for a build that does not exist, so a 403 on a named fix build means &ldquo;no such build&rdquo; rather than"
        " &ldquo;blocked&rdquo; &mdash; re-test against <code>downloads.mongodb.org/full.json</code>."))
    applied.append('mongodb-118383-preauth-uaf-replication-no-82-no-percona')

    json.dump(led, open(LED, 'w'), indent=1)
    print('corrections applied: %d' % len(applied))
    for k in applied:
        print('  ', k)


if __name__ == '__main__':
    main()
