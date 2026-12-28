"""Section generators for edition 167. Every row calls cite() inline (09-15 rule)."""
import datetime, html as _h, re
import lens_links as L, lens_guard as G

CHIP = {"pending": "warm", "unshipped": "warm", "slipped": "hot",
        "pulled": "hot", "delivered": "ok"}


def _d(s):
    return datetime.date.fromisoformat(str(s)[:10])


def promises_body(ledger, today, lede_extra=""):
    """Rebuild v-promises from the ledger. Days open is COMPUTED, never carried.

    WHY (2026-12-28, edition 167): the published parent's Days-open column was
    frozen at ~2026-09-11 -- all 57 parseable rows disagreed with
    (today - announced), by up to 108 days -- while the section's own contract
    says the figure is "computed from announced date to today". The lede also
    claimed 103 rows against a ledger holding 98. A carried section with a
    COMPUTED column is a stale column; regenerate it from the ledger.
    """
    T = _d(today)
    rows = sorted(ledger["promises"], key=lambda r: str(r.get("announced", "")), reverse=True)
    shown, retired = [], 0
    for r in rows:
        st = (r.get("status") or "pending").lower()
        if st == "delivered":
            # delivered shows for 7 more days from delivered_on (or last_seen), then retires
            ref = r.get("delivered_on") or r.get("last_seen")
            if ref and (T - _d(ref)).days > 7:
                retired += 1
                continue
        shown.append(r)
    out = []
    for r in shown:
        ann = str(r.get("announced", ""))[:10]
        try:
            days = (T - _d(ann)).days
        except Exception:
            days = ""
        st = (r.get("status") or "pending").lower()
        src = L.cite(r.get("url"), r.get("last_seen"), r.get("first_seen"), today=today)
        out.append(
            "<tr><td>%s</td><td>%s</td><td class='mono'>%s</td>"
            "<td><span class=\"due %s\">%s</span></td><td class='num'>%s</td><td>%s</td></tr>"
            % (r.get("vendor", ""), r.get("t", ""), ann, CHIP.get(st, "warm"), st, days, src))
    n_slip = sum(1 for r in shown if (r.get("status") or "").lower() in ("slipped", "pulled"))
    lede = ("<p class=\"lede\">Announced versus delivered, per vendor, on the same standard for "
            "everyone — Oracle's own promises included. Accumulating: rows carry forward, "
            "delivered rows show for seven more days. %s"
            "<b>%d rows shown of %d on the board · %d slipped or pulled · %d delivered rows retired "
            "from display.</b></p>" % (lede_extra, len(shown), len(ledger["promises"]), n_slip, retired))
    tbl = ("<div class=\"twrap\"><table><thead><tr><th>Vendor</th><th>Promise</th>"
           "<th>Announced</th><th>Status</th><th>Days open</th><th>Src</th></tr></thead><tbody>"
           + "".join(out) + "</tbody></table></div>")
    return lede + tbl, len(shown), len(ledger["promises"]), n_slip, retired


def patch_body(ledger, today, lede_html, cap=26, must_show=()):
    """v-patch: ranked radar over the whole patch[] list. Counts are computed."""
    import patch_radar as R
    T = _d(today)
    rows = ledger["patch"]
    shown = R.select(rows, T, cap, list(must_show))
    R.assert_must_show(shown, list(must_show))
    nofix = R.count_no_fix(rows)
    out = []
    for r in shown:
        src = L.cite(r.get("url"), r.get("last_seen"), r.get("first_seen"), today=today)
        # 12-27 lesson: clipping the radar prose threw away two thirds of the
        # most-read security table.  2,600 keeps the authored text intact.
        import lens_extra as E2
        out.append("<tr><td><code>%s</code></td><td>%s</td><td>%s</td><td>%s</td></tr>"
                   % (r["k"], r.get("due", "&mdash;"), E2.clip_html(r.get("t", ""), 2600), src))
    tbl = ("<table><thead><tr><th>Key</th><th>Due / reachability</th><th>What it is</th>"
           "<th>Src</th></tr></thead><tbody>" + "".join(out) + "</tbody></table>")
    return lede_html + tbl, len(shown), len(rows), nofix


def longitudinal_body(series, stats, today, extra_paras=""):
    """v-longitudinal: the table is generated; every prose number interpolates
    from `stats` (the 2026-09-20 rule: never type a figure next to its table)."""
    rows = series[-30:]
    trs = "".join("<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td>"
                  "<td>%s</td><td>%s</td></tr>"
                  % (r["date"], r["items"], r["oracle"], r["comp"], r["dbhw"],
                     r["high"], r["urgent"]) for r in rows)
    tbl = ("<div class=\"twrap\"><table><thead><tr><th>Date</th><th>Items</th><th>Oracle</th>"
           "<th>Competitors</th><th>DB HW</th><th>High</th><th>Urgent</th></tr></thead>"
           "<tbody>" + trs + "</tbody></table></div>")
    fine = ("<p class='fine'>Raw data: the public archive's <code>archive/ledger/</code> "
            "directory, one JSON per run. %s</p>" % G.archive_link(today))
    return extra_paras + tbl + fine
