"""Stage 3: revert the one wrong auto-countdown, hand-fix the genuinely stale ones."""
import json, sys
sys.path.insert(0, '/tmp/claude-0/-home-user-daily-briefings/c4867b32-b75c-57ab-b8c1-155db34bba26/scratchpad/tools/lens')
import patch_rows as PR

st = json.load(open('ledger_164.stage2.json'))
led, parent = st['led'], st['parent']

# refresh_rows rewrote "reverts to 14 days" (a RETENTION PERIOD) as a countdown -> 3. Revert.
sec, r = PR.find(led, 'hashicorp-ci-compromise-hcp-terraform-audit-window-closes-dec28')
assert "reverts to 3 days" in r['t'], "expected the tool's wrong edit"
r['t'] = r['t'].replace("reverts to 3 days", "reverts to 14 days")
print("reverted 1 false auto-edit (retention period, not a countdown)")

# Hand-verified genuinely stale countdowns (declined by the broad default).
FIX = [
 ('grafana-4123-kev-due-dec30-security-suffix-defeats-semver', '6 days out', '5 days out'),
 ('redshift-odbc-1x-eos-dec31', '7 days out', '6 days out'),
 ('bedrock-opus-41-eol-jan8-four-lifecycle-answers', 'the nearest one is 15 days out', 'the nearest one is 14 days out'),
 ('duckdb-15-eol-mar1-no-157-planned', '67 days of support left', '66 days of support left'),
]
for k, old, new in FIX:
    sec, row = PR.find(led, k)
    if old == new:
        assert old in row['t'], (k, old)
        print("  kept (not a countdown): %-52s %r" % (k[:52], old)); continue
    assert row['t'].count(old) == 1, (k, old, row['t'].count(old))
    row['t'] = row['t'].replace(old, new)
    print("  fixed %-52s %r -> %r" % (k[:52], old, new))

# Look-alike figures deliberately NOT rewritten, recorded so the decision is visible.
for k, frag in [('bedrock-opus-41-eol-jan8-four-lifecycle-answers', 'after <b>15 days of inactivity</b>'),
                ('databricks-first-14day-credential-expiry-wave-dec31', 'defaults to <b>14 days</b>'),
                ('gemini-tts-trio-shutdown-dec18', 'for 30 days the retiring model'),
                ('delta-sharing-opensharing-legacy-token-expiry-dec8', 'cap moved 79 days')]:
    sec, row = PR.find(led, k)
    assert frag in row['t'], (k, frag)
    print("  left alone (lifetime/window/gap, not a countdown): %s" % frag)

json.dump({"led": led, "parent": parent}, open('ledger_164.stage3.json', 'w'))
print("\nstage3 ok")
