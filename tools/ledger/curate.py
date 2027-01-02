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
    # 2027-01-02 hand curation. Order: KEV entries whose due date has ALREADY
    # PASSED, then "no fix exists for somebody", then dated cutovers firing
    # inside days. One row per distinct story: where a story appears in two
    # lanes (Next.js/Vite in frontend AND appdev; SGLang in aidaily AND
    # aiappdev) the longer, better-sourced wording is picked and the other
    # falls to new_more rather than being listed twice (the 2026-09-15 rule).
    "Past due now: CVE-2026-35273 (PeopleSoft, ransomware-known, 201 d)",
    "CVE-2026-142748 \u2014 .NET Framework ASP.NET RCE, CVSS 9.8, KEV added 2026-12-09",
    "CVE-2026-145459 \u2014 iOS/iPadOS MobileBackup, exploited in the wild, KEV due date PASSED",
    "Vite dev-server RCE (CVE-2026-140097) is in CISA KEV and the due date passed on 14 December",
    "Next.js middleware authorization bypass (CVE-2025-29927) entered KEV on 16 December",
    "Argo CD: two Critical CVSS 9.9 repo-server command-execution flaws, no CVE ids, no patch for v1/v2",
    "Grafana CVE-2026-142621 \u2014 Critical 9.2 RCE in SQL Expressions, reachable by a Viewer",
    "Ops Manager: CVE-2026-155101, CVSS 4.0 9.3 / CVSS 3.1 9.8, unauthenticated, default config.",
    "PgBouncer 1.26.2 \u2014 \"Ten for the price of one\", ten CVEs, three Critical.",
    "SGLang CVE-2026-15978 \u2014 unauthenticated weight exfiltration and tampering",
    "parquet-java 1.19.0 is NOT released \u2014 RC11's vote lapsed one binding +1 short.",
    "Vanna CVE-2026-4229 \u2014 SQL injection, all versions, permanently unfixed.",
    "StarRocks Arrow Flight SQL auth bypass \u2014 the flagged item, and it has no CVE.",
    "CVE-2026-86600 \u2014 CVSS 3.1 8.2 High",
    "CVE-2026-123897 (High) \u2014 Spring Framework DataBinder collection auto-growing DoS.",
    "MongoDB Server 8.2 (EOL 31 Jul 2026), 8.1 (EOL 30 Sep 2025) and 6.0 (EOL 31 Jul 2025) receive nothing",
    "Delta write behavior changes, rolling out since 2026-12-10 on DBR 19+ and serverless",
]

# Hand-verified same-story rows to keep out of `ongoing`: each restates a story
# already carried in PICKS above, and the fuzzy dup check does not catch it
# because the two phrasings share little vocabulary. A hand-read list beats a
# loosened threshold here -- same reasoning as the lens fold_map.
EXCLUDE_ONGOING = [
    # Restates PICKS rows 4 and 5 (the Vite and Next.js KEV entries) as a single
    # roll-up; the picked rows carry the mechanism and the fixed-version list.
    "CISA KEV due dates already passed: Vite CVE-2026-140097",
    # The longer "CVE-2026-47607 -- UFM Enterprise SHARP_AM stack overflow ...
    # no fix ever for LTS 2023/2024" row carries the mechanism; this Heads-up
    # roll-up of the same story was putting it on the card twice.
    "NVIDIA UFM Enterprise LTS 2023 and LTS 2024 are terminal for CVE-2026-47607",
]


# Ongoing rows that MUST appear regardless of the sev heuristic's verdict.
# Why this exists (2026-09-14): ledger.extract_items scores sev from the title
# alone, so "Workspace entitlement control is enforced ... as of 2026-09-14 and
# opt-out is gone" scored `normal` -- no CVE id, no deprecation keyword -- and
# sorted below 113 other normals, even though it is the day's single biggest
# vendor deadline and its topic is flagged urgent. A hand-verified pin beats
# loosening the ranking, same reasoning as PICKS and the lens fold_map.
PIN_ONGOING = [
    # Dated cutovers and terminal no-fix rows that the title-only `sev`
    # heuristic ranks as `normal` because they carry no CVE id or deprecation
    # keyword, and which live under a brief's "## Heads up" heading that
    # is_news() strips. Pins bypass that filter (2026-09-16). Never exclude a
    # row you also pin (2026-09-15).
    "2027-01-04 (2 days) \u2014 delivered Spark event logs from classic compute",
    "2027-01-15 (13 days) \u2014 standalone Power BI Copilot retires.",
    "Node.js 26: CVE-2026-143945, critical JSON.parse memory corruption",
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
