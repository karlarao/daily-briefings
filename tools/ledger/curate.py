#!/usr/bin/env python3
"""Curate the raw step-4c diff into a 60-second "Since yesterday" card.

The raw match output is honest but unreadable (600+ "new" rows, because the 19
research agents reword every headline and the dictionary was built by an older
extractor). Per the routine spec the card lists only what a reader should
actually notice, and `new_more` carries the count of the remaining genuinely-new
items -- with commentary bullets ("Worth your weekend", "Signals worth
watching") excluded from BOTH the list and the count, since they are the
agents' own analysis rather than news.
"""
import json, os, sys, re

SP = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, SP)
import ledger as L

# Headings whose bullets are the agents' own analysis or restatement rather than
# news, so they are excluded from BOTH the card and the `new_more` count.
# "heads up" joined the set on 2026-09-11: its bullets are overwhelmingly
# restatements of a CVE/deadline item already carried under a news heading in the
# same brief, and counting them twice was the bulk of the over-production
# (unmatched-news 467 -> 311 on the day it was added). That run never landed the
# change in version control; 2026-09-12 did.
COMMENTARY = {"worth your weekend", "signals worth watching", "filtered out", "heads up"}

# Titles hand-picked for the card, in display order. Matched by substring
# against the raw rows so wording stays exactly as the brief published it.
PICKS = [
    # 2026-12-29 hand curation. Order: KEV entries whose due date has ALREADY
    # PASSED, then the one KEV clock expiring tomorrow, then the exploited
    # zero-day, then "no fix exists for somebody", then dated cutovers inside
    # days. One row per distinct story -- where a brief covered the same item
    # twice (TiDB EOL, Pinot, ODBC 1.x) the LONGER wording is picked and the
    # short restatement is left to the within-topic fold (09-15 rule).
    # Note two picks the sev heuristic scored `normal` because their titles
    # carry no CVE id and no deprecation keyword -- the California age-assurance
    # act (3 days) and the Redshift ODBC 1.x cutoff (2 days). Same miss class as
    # 2026-09-14; a hand pick beats loosening the ranking.
    ".NET Framework CVE-2026-142748 \u2014 CVSS 9.8, unauthenticated RCE, KEV due date passed 2026-12-12, ransomware use Known.",
    "Vite dev server: unauthenticated RCE + local file read, now in CISA KEV",
    "Next.js middleware auth bypass CVE-2025-29927 added to KEV 2026-12-16",
    "Argo CD CVE-2024-37152 added to KEV, due 2026-12-19 \u2014 already 10 days past due.",
    "CVE-2026-21962 is still in CISA KEV and is now 124 days past due",
    "Grafana CVE-2025-4123 added to CISA KEV, due 2026-12-30 \u2014 one day out.",
    "CVE-2026-145459 \u2014 actively exploited iOS zero-day, fixed in iOS/iPadOS 27.3.1 on 21 Dec.",
    "Node.js CVE-2026-143945: critical V8 JSON.parse memory corruption",
    "Apache Pinot \u22641.6.0: patch to 1.6.1 now.",
    "NVIDIA UFM Enterprise: CVE-2026-47607, CVSS 9.0 Critical, and two LTS tracks get no patch (Dec 22).",
    "CVE-2026-145930 \u2014 net/tls container escape, unpatched for Ubuntu nodes.",
    "PgBouncer 1.26.2",
    "California Digital Age Assurance Act (AB 1043) is in force 1 Jan 2027 \u2014 3 days.",
    "ODBC 1.x reaches end of support on 2026-12-31 \u2014 2 days away.",
    "2026-12-31 (2 days): Spring Boot 4.0.x open-source support ends.",
    "TiDB v6.5 reaches end of life today, 2026-12-29",
]

# Hand-verified same-story rows to keep out of `ongoing`: each restates a story
# already carried in PICKS above, and the fuzzy dup check does not catch it
# because the two phrasings share little vocabulary. A hand-read list beats a
# loosened threshold here -- same reasoning as the lens fold_map.
EXCLUDE_ONGOING = [
    # 2026-12-29: each is the SHORT restatement of a longer row kept elsewhere on
    # the card. Per the 09-15 lesson the short duplicate is excluded and the long
    # survivor kept -- never both, and never exclude a row that is also pinned.
    "2027-01-19 \u2014 next quarterly Critical Patch Update.",
    "ClickHouse Private/Government 26.4 reached EOL 2026-12-04; 26.6 is the supported line.",
    "Unity Catalog OSS 0.8.0: upgrade the database schema before starting the new server",
]


# Ongoing rows that MUST appear regardless of the sev heuristic's verdict.
# Why this exists (2026-09-14): ledger.extract_items scores sev from the title
# alone, so "Workspace entitlement control is enforced ... as of 2026-09-14 and
# opt-out is gone" scored `normal` -- no CVE id, no deprecation keyword -- and
# sorted below 113 other normals, even though it is the day's single biggest
# vendor deadline and its topic is flagged urgent. A hand-verified pin beats
# loosening the ranking, same reasoning as PICKS and the lens fold_map.
PIN_ONGOING = [
    # 2026-12-29: carried dated cutovers that outrank most of today's new rows
    # and would otherwise sort below them. Lakewatch is 3 days out and loses
    # saved queries that are not migrated; the Snowflake App Runtime privilege
    # change is already in force with no opt-out and no bundle to test it in.
    # Pins bypass the COMMENTARY heading filter because dated cutovers are
    # almost always written under a brief's "## Heads up".
    "2027-01-01 (3 days) \u2014 Lakewatch query page retired.",
    "2027-01-05 (7 days) \u2014 Unity Gateway trace writes become billable.",
    "2026-12-31 (2 days): Spring Boot 3.4.x commercial support ends",
    "App Runtime: opening an app now needs USAGE on the Application Service",
    "2027-01-12 (14 days) \u2014 Gemini 4 cache writes start costing 1.25x the base input rate",
    "MotherDuck no longer accepts DuckDB 2.0.0 clients (since 3 Dec)",
]


def main():
    raw = json.load(open(os.path.join(SP, "whatsnew.raw.json")))
    secs = json.load(open(os.path.join(SP, "sections.json")))

    # title -> heading, so commentary bullets can be excluded from the count
    heading_of = {}
    for s in secs:
        p = os.path.join(SP, "briefs", s["id"] + ".md")
        if not os.path.exists(p):
            continue
        md = open(p).read()
        cur = ""
        for line in md.replace("\r", "").split("\n"):
            h = re.match(r"^#{1,4}\s+(.*)$", line)
            if h:
                cur = h.group(1).strip().lower()
                continue
            li = re.match(r"^([ \t]*)[-*]\s+(.*)$", line)
            if li and len(li.group(1).replace("\t", "    ")) < 4:
                heading_of[L.headline(li.group(2).strip())] = cur

    def is_news(row):
        return heading_of.get(row["title"], "") not in COMMENTARY

    rank = {"urgent": 0, "high": 1, "normal": 2}

    # ---- new ----
    picked, used = [], set()
    for pat in PICKS:
        for i, r in enumerate(raw["new"]):
            if i in used:
                continue
            if pat in r["title"]:
                picked.append(r)
                used.add(i)
                break
        else:
            print("WARN: pick not found: %s" % pat[:60], file=sys.stderr)
    remaining = [r for i, r in enumerate(raw["new"]) if i not in used and is_news(r)]
    # Fold same-story restatements within a topic before counting. The spec
    # excludes same-story duplicates from the lists AND the counts; this code
    # only excluded commentary headings, which is why new_more ran hot for
    # weeks (543 on 09-10, 311 on 09-11). One CVE covered in a brief's news
    # section, again under "Heads up" and again as a weekend item is one piece
    # of news, not three.
    folded, seen_sets = [], []
    for r in sorted(remaining, key=lambda r: rank.get(r.get("_sev"), 2)):
        ws = set(L.content_words(r["title"]))
        if any(t == r["topic"] and ws and s and len(ws & s) / len(ws | s) >= 0.40
               for t, s in seen_sets):
            continue
        folded.append(r)
        seen_sets.append((r["topic"], ws))
    new_more = len(folded)

    # ---- changed: keep all real movement ----
    changed = sorted(raw["changed"], key=lambda r: rank.get(r.get("_sev"), 2))

    # ---- ongoing: the ones that still matter ----
    # A story must not appear in two lists -- the Heads-up restatement of an
    # item and the item itself are the same news to a reader.
    picked_words = [set(L.content_words(r["title"])) for r in picked]

    def dup_of_picked(r):
        w = set(L.content_words(r["title"]))
        return any(w and pw and len(w & pw) / len(w | pw) >= 0.45 for pw in picked_words)

    def excluded(r):
        return any(x in r["title"] for x in EXCLUDE_ONGOING)

    # A PIN is a hand-verified assertion that the row matters, so it overrides the
    # COMMENTARY heading filter. Why (2026-09-16): dated vendor cutovers are almost
    # always written under a brief's "## Heads up" heading, which is_news() strips --
    # so the Snowflake reader-account deletion (4 days out, unrecoverable), the
    # Databricks entitlement enforcement and the Supervisor API EOL all vanished from
    # the card while scoring as pins "not found". Same failure class as the 09-14
    # sev-heuristic miss: the most consequential dated item falls off the card.
    # Pins are still subject to explicit EXCLUDE_ONGOING and to dup-of-picked.
    pinned = [r for r in raw["ongoing"]
              if any(x in r["title"] for x in PIN_ONGOING)
              and not dup_of_picked(r) and not excluded(r)]
    for x in PIN_ONGOING:
        if not any(x in r["title"] for r in pinned):
            raise SystemExit("ERROR: pin not found (fix the pin text): %s" % x)
    pinned.sort(key=lambda r: (rank.get(r.get("_sev"), 2), -int(r.get("days") or 0)))
    ong = [r for r in raw["ongoing"]
           if is_news(r) and not dup_of_picked(r) and not excluded(r)]
    ong.sort(key=lambda r: (rank.get(r.get("_sev"), 2), -int(r.get("days") or 0)))
    rest = [r for r in ong if r not in pinned]
    ongoing = (pinned + rest)[:12]

    out = {
        "prev_date": raw["prev_date"],
        "new": [strip(r) for r in picked],
        "new_more": new_more,
        "changed": [strip(r) for r in changed],
        "ongoing": [strip(r) for r in ongoing],
        "aged_out": raw["aged_out"],
    }
    json.dump(out, open(os.path.join(SP, "whatsnew.json"), "w"), ensure_ascii=False, indent=1)
    print("curated: new=%d (+%d more) changed=%d ongoing=%d aged_out=%d"
          % (len(out["new"]), new_more, len(out["changed"]), len(out["ongoing"]), out["aged_out"]))


def strip(r):
    return {k: v for k, v in r.items() if not k.startswith("_")}


if __name__ == "__main__":
    main()
