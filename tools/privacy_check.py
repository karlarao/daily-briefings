#!/usr/bin/env python3
"""Refuse to commit lens CONTENT into this PUBLIC repo.

Why this exists as a SCRIPT rather than a note. The stored prompt says lens
content must never reach the repo, and CLAUDE.md has recorded the rule since
2026-10-11. Six runs then deleted `tools/lens/build_lens_030.py` -- each
deletion landing on an unmerged claude/* branch, so the file stayed readable on
`main` throughout -- and three consecutive runs (12-03, 12-05, 12-06)
RE-COMMITTED a fresh set of per-edition builders under tools/lens/editions/,
because a commit message that calls them "lens builders" reads like tooling.
They are not tooling: a build_<ed>_d.py holds the four chairs' Today's Read
bodies verbatim.

So the rule needed a mechanism. Run it on the STAGED set, which is the thing
actually being published:

    git diff --cached --name-only -z | python3 tools/privacy_check.py --stdin0
    python3 tools/privacy_check.py --selftest

Two classes of hit, and the DISTINCTION is the whole point (2026-12-01):
  GENERATIVE -- chair ledes, counter/ask prose, Mirror text as live content.
                That is the breach. Exit 1.
  DESCRIPTIVE -- a note ABOUT a past leak, in past tense, which has to quote
                the thing that leaked to be evidence of anything. CLAUDE.md
                hits forever and must not fail the check.
Read every hit; never judge by the count.

TWO DEFECTS THE FIRST REAL RUN EXPOSED (2026-12-07), both worth keeping written
down because each made the tool worse than nothing in a different direction:

  1. It refused DELETIONS. `--name-only` lists a staged path whatever its
     status, so removing a forbidden file looked identical to adding one and the
     tool refused the very fix it exists to enforce. It now reads each path's
     content from the INDEX (`git show :path`), which is the thing actually
     being committed, and a path absent from the index is a deletion and is
     SKIPPED. That also closes a quieter hole: a worktree file can differ from
     its staged blob, so reading from disk checks the wrong bytes.

  2. It refused ITSELF. SECRET was checked before the DESCRIPTIVE allow-list, so
     the file holding the SECRET patterns could never be committed, and neither
     could a CLAUDE.md note recording what it grepped for. For a DESCRIPTIVE
     file a SECRET hit is now a WARN that PRINTS THE MATCHING LINES -- a
     narrowing, not a removal, because the lines still get read (2026-11-29:
     narrow the check, never loosen it away). Outside that set SECRET stays a
     hard refusal.
"""
import os, re, sys

# A per-edition build script is never committable, whatever it contains today:
# the next one will contain prose even if this one does not (2026-10-11).
PATH_DENY = [
    re.compile(r"(^|/)tools/lens/editions/"),
    re.compile(r"(^|/)(build|read|chairs|assemble|sections)_\d{3}[a-z_]*\.py$"),
    re.compile(r"(^|/)build_lens_\d+\.py$"),
    re.compile(r"(^|/)(oracle-lens|lens)[^/]*\.html$"),
    re.compile(r"(^|/)parent_ledger\.json$"),
]
# Markers that only appear in authored lens prose, not in machinery.
PROSE = [re.compile(p, re.I) for p in (
    r"where to spend today",
    r"our counter is",
    r"counter-?story",
    r"how it gets attacked",
    r"how to arm it",
    r"the position to defend",
    r"simulated chair",
    r"\bSPEND\[['\"](oracle|snowflake|databricks|bigquery)['\"]\]",
    r"povContent\s*\[?['\"]?content",
)]
# The private artifact id/URL must never be committed in any file.
SECRET = [re.compile(r"claude\.ai/artifact/", re.I),
          re.compile(r"\b09c4a354\b", re.I)]
# Files whose hits are DESCRIPTIVE by construction: the session memory records
# past breaches and must quote them. Still checked for SECRET.
DESCRIPTIVE = {"CLAUDE.md", "tools/privacy_check.py",
               "pages-briefings-routine-prompt.md"}


def check(paths, read):
    """Return (refusals, warnings). `read` raises for a path not in the index."""
    bad, warn = [], []
    for p in paths:
        p = p.strip().lstrip("./")
        if not p:
            continue
        try:
            txt = read(p)
        except Exception:
            # Not in the index: a staged DELETION. Removing a forbidden file is
            # the remedy, so it must never be refused (2026-12-07).
            continue
        for rx in PATH_DENY:
            if rx.search(p):
                bad.append((p, "PATH", "per-edition lens build artifact -- never committable"))
                break
        descriptive = p in DESCRIPTIVE
        for rx in SECRET:
            hits = [ln for ln in txt.splitlines() if rx.search(ln)]
            if not hits:
                continue
            if descriptive:
                warn.append((p, "SECRET", "descriptive -- READ THESE LINES: "
                             + " | ".join(h.strip()[:90] for h in hits[:3])))
            else:
                bad.append((p, "SECRET", "private artifact id/URL"))
        if descriptive:
            continue
        for rx in PROSE:
            m = rx.search(txt)
            if m:
                bad.append((p, "PROSE", "lens content: %r" % m.group(0)[:48]))
    return bad, warn


def _selftest():
    files = {
        "tools/lens/lens_guard.py":        "def splice_sections(html, sections):\n    pass\n",
        "tools/lens/editions/build_9.py":  "x = 1\n",
        "tools/lens/build_lens_030.py":    "x = 1\n",
        "tools/ledger/notes.py":           "SPEND['oracle'] = ('<h3>Where to spend today</h3>')\n",
        "CLAUDE.md":                       "the leak quoted 'Our counter is not a competing multiplier'\n",
        "tools/x.py":                      "URL = 'https://claude.ai/artifact/XYZ'\n",
        "tools/ledger/curate.py":          "PICKS = ['a', 'b']\n",
        # negative control for defect 1: a staged DELETION of a denied path.
        # Not in `files`, so the reader raises, so it must not be refused.
        "tools/lens/editions/build_8.py":  None,
        # negative control for defect 2: the checker's own SECRET patterns, and
        # a memory note quoting what it grepped for -- WARN, never REFUSE.
        "tools/privacy_check.py":          "the pattern is https://claude.ai/artifact/ and id 09c4a354\n",
    }
    def read(p):
        if files.get(p) is None:
            raise KeyError(p)        # absent from the index == deleted
        return files[p]
    bad, warn = check(list(files), read)
    got  = {(p, k) for p, k, _ in bad}
    want = {("tools/lens/editions/build_9.py", "PATH"),
            ("tools/lens/build_lens_030.py", "PATH"),
            ("tools/ledger/notes.py", "PROSE"),
            ("tools/x.py", "SECRET")}
    gotw  = {(p, k) for p, k, _ in warn}
    wantw = {("tools/privacy_check.py", "SECRET")}
    ok = got == want and gotw == wantw
    # The negative controls are the load-bearing half: machinery passes, a
    # deletion of a denied path passes, and the session memory passes DESPITE
    # quoting the exact phrase that leaked.
    print("selftest %s\n  refuse got : %s\n  refuse want: %s\n  warn   got : %s\n  warn   want: %s"
          % ("PASS" if ok else "FAIL", sorted(got), sorted(want),
             sorted(gotw), sorted(wantw)))
    return 0 if ok else 1


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        sys.exit(_selftest())
    if "--stdin0" in sys.argv:
        paths = sys.stdin.read().split("\0")
    else:
        paths = sys.argv[1:] or sys.stdin.read().split("\n")
    def from_index(path):
        import subprocess
        r = subprocess.run(["git", "show", ":" + path], capture_output=True)
        if r.returncode != 0:
            raise IOError(path)      # not in the index: a staged deletion
        return r.stdout.decode("utf-8", "replace")

    bad, warn = check(paths, from_index)
    for p, kind, why in warn:
        print("WARN    %-8s %s  -- %s" % (kind, p, why))
    for p, kind, why in bad:
        print("REFUSE  %-8s %s  -- %s" % (kind, p, why))
    if bad:
        print("\n%d file(s) must not be committed to this PUBLIC repo." % len(bad))
        sys.exit(1)
    n = len([x for x in paths if x.strip()])
    print("privacy check: %d staged path(s), no lens content, no artifact id" % n)
