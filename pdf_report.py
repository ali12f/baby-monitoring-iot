# pdf_report.py
# Professional PDF report generator for BabyBreath

from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer,
                                 Table, TableStyle, HRFlowable)
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
import datetime
import os

# ── Color Palette ─────────────────────────────────────────────
PURPLE       = colors.HexColor("#7030A0")
PURPLE_DARK  = colors.HexColor("#4a1a6e")
PURPLE_LIGHT = colors.HexColor("#f3e5f5")
PURPLE_MID   = colors.HexColor("#d7b8f0")
GREEN        = colors.HexColor("#2e7d32")
GREEN_LIGHT  = colors.HexColor("#e8f5e9")
RED          = colors.HexColor("#c0392b")
RED_LIGHT    = colors.HexColor("#fdecea")
ORANGE       = colors.HexColor("#e65100")
ORANGE_LIGHT = colors.HexColor("#fff3e0")
YELLOW       = colors.HexColor("#f9a825")
GRAY         = colors.HexColor("#616161")
GRAY_LIGHT   = colors.HexColor("#f5f5f5")
GRAY_MID     = colors.HexColor("#e0e0e0")
WHITE        = colors.white
BLACK        = colors.HexColor("#212121")

def get_level_name(level):
    names = {0: "SAFE", 1: "WATCH", 2: "WARNING", 3: "DANGER"}
    return names.get(level, "UNKNOWN")

def get_level_color(level):
    c = {0: GREEN, 1: YELLOW, 2: ORANGE, 3: RED}
    return c.get(level, GREEN)

def get_level_bg(level):
    c = {0: GREEN_LIGHT, 1: colors.HexColor("#fffde7"),
         2: ORANGE_LIGHT, 3: RED_LIGHT}
    return c.get(level, GREEN_LIGHT)

def generate_report(readings, alerts, baby_profile, period="daily"):
    os.makedirs("static/reports", exist_ok=True)
    now      = datetime.datetime.now()
    filename = f"static/reports/babybreath_{period}_{now.strftime('%Y%m%d_%H%M%S')}.pdf"

    doc = SimpleDocTemplate(
        filename, pagesize=A4,
        rightMargin=1.8*cm, leftMargin=1.8*cm,
        topMargin=1.5*cm,   bottomMargin=1.5*cm
    )

    story = []
    W     = 17.4 * cm   # usable width

    # ══════════════════════════════════════════════════════════
    # HEADER BANNER
    # ══════════════════════════════════════════════════════════
    period_label = "Daily Report" if period == "daily" else "Weekly Report"
    date_range   = (
        now.strftime("%B %d, %Y")
        if period == "daily"
        else f"{(now - datetime.timedelta(days=7)).strftime('%b %d')} — {now.strftime('%b %d, %Y')}"
    )

    header_data = [[
        Paragraph(
            f'<font size="22" color="white"><b>BabyBreath</b></font><br/>'
            f'<font size="11" color="#d7b8f0">{period_label}</font>',
            ParagraphStyle("hdr", alignment=TA_LEFT, leading=28)
        ),
        Paragraph(
            f'<font size="9" color="#d7b8f0">Generated</font><br/>'
            f'<font size="10" color="white"><b>{now.strftime("%b %d, %Y  %H:%M")}</b></font><br/><br/>'
            f'<font size="9" color="#d7b8f0">Period</font><br/>'
            f'<font size="10" color="white"><b>{date_range}</b></font>',
            ParagraphStyle("hdr2", alignment=TA_RIGHT, leading=16)
        )
    ]]
    header_table = Table(header_data, colWidths=[W*0.55, W*0.45])
    header_table.setStyle(TableStyle([
        ("BACKGROUND",  (0,0), (-1,-1), PURPLE_DARK),
        ("PADDING",     (0,0), (-1,-1), 16),
        ("ROUNDEDCORNERS", [8]),
        ("VALIGN",      (0,0), (-1,-1), "MIDDLE"),
    ]))
    story.append(header_table)
    story.append(Spacer(1, 18))

    # ══════════════════════════════════════════════════════════
    # BABY PROFILE SECTION
    # ══════════════════════════════════════════════════════════
    def section_title(text):
        return Paragraph(
            f'<font size="13" color="#7030A0"><b>{text}</b></font>',
            ParagraphStyle("sec", spaceBefore=4, spaceAfter=8,
                           borderPad=0, leading=18)
        )

    def divider():
        return HRFlowable(width="100%", thickness=1.5,
                          color=PURPLE_MID, spaceAfter=10, spaceBefore=2)

    if baby_profile:
        story.append(section_title("BABY PROFILE"))
        story.append(divider())

        dob = baby_profile.get("dob", "N/A")
        age_str = "N/A"
        if dob and dob != "N/A":
            try:
                dob_date = datetime.datetime.strptime(str(dob), "%Y-%m-%d")
                days_old = (datetime.datetime.now() - dob_date).days
                if days_old < 30:       age_str = f"{days_old} days"
                elif days_old < 365:    age_str = f"{days_old // 30} months"
                else:                   age_str = f"{days_old // 365} yrs {(days_old % 365)//30} mo"
            except:
                age_str = "N/A"

        def profile_cell(label, value):
            return Paragraph(
                f'<font size="8" color="#9e9e9e">{label}</font><br/>'
                f'<font size="11" color="#212121"><b>{value}</b></font>',
                ParagraphStyle("pc", leading=16, alignment=TA_LEFT)
            )

        profile_data = [[
            profile_cell("NAME",         baby_profile.get("name", "N/A")),
            profile_cell("GENDER",       baby_profile.get("gender", "N/A")),
            profile_cell("DATE OF BIRTH",str(dob)),
            profile_cell("AGE",          age_str),
            profile_cell("BIRTH WEIGHT", f"{baby_profile.get('birth_weight','N/A')} kg"),
        ]]
        col_w = W / 5
        pt = Table(profile_data, colWidths=[col_w]*5)
        pt.setStyle(TableStyle([
            ("BACKGROUND", (0,0), (-1,-1), PURPLE_LIGHT),
            ("PADDING",    (0,0), (-1,-1), 12),
            ("LINEAFTER",  (0,0), (-2,-1), 1, PURPLE_MID),
            ("ROUNDEDCORNERS", [6]),
        ]))
        story.append(pt)
        story.append(Spacer(1, 18))

    # ══════════════════════════════════════════════════════════
    # KPI CARDS
    # ══════════════════════════════════════════════════════════
    story.append(section_title("HEALTH SUMMARY"))
    story.append(divider())

    if readings:
        scores  = [r["health_score"]  for r in readings]
        temps   = [r["temperature"]   for r in readings]
        hums    = [r["humidity"]      for r in readings]
        levels  = [r["alert_level"]   for r in readings]

        avg_score     = round(sum(scores)/len(scores), 1)
        max_score     = max(scores)
        min_score     = min(scores)
        avg_temp      = round(sum(temps)/len(temps),   1)
        avg_hum       = round(sum(hums)/len(hums),     1)
        danger_count  = levels.count(3)
        warning_count = levels.count(2)
        safe_pct      = round(levels.count(0) / len(levels) * 100, 1)

        def kpi(label, value, unit="", bg=GRAY_LIGHT, val_color=BLACK):
            return Paragraph(
                f'<font size="8" color="#757575">{label}</font><br/>'
                f'<font size="20" color="{val_color.hexval() if hasattr(val_color,"hexval") else "#212121"}"><b>{value}</b></font>'
                f'<font size="10" color="#9e9e9e">{unit}</font>',
                ParagraphStyle("kpi", alignment=TA_CENTER, leading=24,
                               backColor=bg, borderPad=12)
            )

        score_color = (
            GREEN  if avg_score >= 80 else
            ORANGE if avg_score >= 60 else RED
        )

        kpi_data = [[
            kpi("AVG HEALTH SCORE", avg_score, "/100", PURPLE_LIGHT, PURPLE),
            kpi("SAFE TIME",        safe_pct,  "%",    GREEN_LIGHT,  GREEN),
            kpi("TOTAL READINGS",   len(readings), "",  GRAY_LIGHT,  BLACK),
            kpi("WARNING ALERTS",   warning_count, "",
                ORANGE_LIGHT if warning_count else GREEN_LIGHT,
                ORANGE       if warning_count else GREEN),
            kpi("DANGER ALERTS",    danger_count, "",
                RED_LIGHT if danger_count else GREEN_LIGHT,
                RED       if danger_count else GREEN),
        ]]
        col_w = W / 5
        kt = Table(kpi_data, colWidths=[col_w]*5, rowHeights=[2.2*cm])
        kt.setStyle(TableStyle([
            ("PADDING",      (0,0), (-1,-1), 10),
            ("LINEAFTER",    (0,0), (-2,-1), 1, GRAY_MID),
            ("ROUNDEDCORNERS", [6]),
            ("VALIGN",       (0,0), (-1,-1), "MIDDLE"),
        ]))
        story.append(kt)
        story.append(Spacer(1, 14))

        # ── Detailed Stats Table ──────────────────────────────
        def stat_row(label, value, status_color, status_text):
            return [
                Paragraph(f'<font size="10">{label}</font>',
                          ParagraphStyle("sr", alignment=TA_LEFT)),
                Paragraph(f'<font size="10"><b>{value}</b></font>',
                          ParagraphStyle("sr2", alignment=TA_CENTER)),
                Paragraph(
                    f'<font size="9" color="white"><b> {status_text} </b></font>',
                    ParagraphStyle("sr3", alignment=TA_CENTER,
                                   backColor=status_color, borderRadius=4)
                ),
            ]

        stat_data = [
            [Paragraph('<font size="10" color="white"><b>Metric</b></font>',
                       ParagraphStyle("sh", alignment=TA_LEFT)),
             Paragraph('<font size="10" color="white"><b>Value</b></font>',
                       ParagraphStyle("sh2", alignment=TA_CENTER)),
             Paragraph('<font size="10" color="white"><b>Status</b></font>',
                       ParagraphStyle("sh3", alignment=TA_CENTER))],

            stat_row("Highest Health Score", f"{max_score}/100",
                     GREEN, "GOOD"),
            stat_row("Lowest Health Score",  f"{min_score}/100",
                     GREEN if min_score>=80 else ORANGE if min_score>=60 else RED,
                     "GOOD" if min_score>=80 else "WATCH" if min_score>=60 else "DANGER"),
            stat_row("Average Temperature",  f"{avg_temp} C",
                     GREEN if 18<=avg_temp<=22 else ORANGE,
                     "NORMAL" if 18<=avg_temp<=22 else "OUT OF RANGE"),
            stat_row("Average Humidity",     f"{avg_hum}%",
                     GREEN if 40<=avg_hum<=60 else ORANGE,
                     "NORMAL" if 40<=avg_hum<=60 else "OUT OF RANGE"),
        ]

        st = Table(stat_data, colWidths=[W*0.5, W*0.25, W*0.25])
        st.setStyle(TableStyle([
            ("BACKGROUND",     (0,0), (-1,0),  PURPLE),
            ("PADDING",        (0,0), (-1,-1), 10),
            ("GRID",           (0,0), (-1,-1), 0.5, GRAY_MID),
            ("ROWBACKGROUNDS", (0,1), (-1,-1), [WHITE, GRAY_LIGHT]),
            ("VALIGN",         (0,0), (-1,-1), "MIDDLE"),
        ]))
        story.append(st)

    else:
        story.append(Paragraph("No readings found for this period.",
                               ParagraphStyle("n", fontSize=10, textColor=GRAY)))

    story.append(Spacer(1, 18))

    # ══════════════════════════════════════════════════════════
    # ALERT LOG
    # ══════════════════════════════════════════════════════════
    story.append(section_title("ALERT LOG"))
    story.append(divider())

    if alerts:
        alert_header = [
            Paragraph('<font size="9" color="white"><b>#</b></font>',
                      ParagraphStyle("ah", alignment=TA_CENTER)),
            Paragraph('<font size="9" color="white"><b>Timestamp</b></font>',
                      ParagraphStyle("ah2", alignment=TA_LEFT)),
            Paragraph('<font size="9" color="white"><b>Level</b></font>',
                      ParagraphStyle("ah3", alignment=TA_CENTER)),
            Paragraph('<font size="9" color="white"><b>Description</b></font>',
                      ParagraphStyle("ah4", alignment=TA_LEFT)),
            Paragraph('<font size="9" color="white"><b>WhatsApp</b></font>',
                      ParagraphStyle("ah5", alignment=TA_CENTER)),
            Paragraph('<font size="9" color="white"><b>Email</b></font>',
                      ParagraphStyle("ah6", alignment=TA_CENTER)),
        ]
        alert_rows = [alert_header]

        for i, alert in enumerate(alerts, 1):
            lvl    = alert["alert_level"]
            lvl_bg = get_level_bg(lvl)
            lvl_fg = get_level_color(lvl)

            alert_rows.append([
                Paragraph(f'<font size="9">{i}</font>',
                          ParagraphStyle("ar", alignment=TA_CENTER)),
                Paragraph(f'<font size="9">{str(alert["timestamp"])[:19]}</font>',
                          ParagraphStyle("ar2", alignment=TA_LEFT)),
                Paragraph(
                    f'<font size="8" color="white"><b> {get_level_name(lvl)} </b></font>',
                    ParagraphStyle("ar3", alignment=TA_CENTER,
                                   backColor=lvl_fg, borderRadius=3)
                ),
                Paragraph(f'<font size="9">{str(alert["description"])[:45]}</font>',
                          ParagraphStyle("ar4", alignment=TA_LEFT)),
                Paragraph(
                    f'<font size="10" color="{"#2e7d32" if alert["sms_sent"] else "#9e9e9e"}">{"Sent" if alert["sms_sent"] else "No"}</font>',
                    ParagraphStyle("ar5", alignment=TA_CENTER)
                ),
                Paragraph(
                    f'<font size="10" color="{"#2e7d32" if alert["email_sent"] else "#9e9e9e"}">{"Sent" if alert["email_sent"] else "No"}</font>',
                    ParagraphStyle("ar6", alignment=TA_CENTER)
                ),
            ])

        at = Table(alert_rows,
                   colWidths=[0.8*cm, 4.2*cm, 2.2*cm, 6.5*cm, 2*cm, 1.7*cm])
        at.setStyle(TableStyle([
            ("BACKGROUND",     (0,0), (-1,0),  PURPLE),
            ("PADDING",        (0,0), (-1,-1), 8),
            ("GRID",           (0,0), (-1,-1), 0.5, GRAY_MID),
            ("ROWBACKGROUNDS", (0,1), (-1,-1), [WHITE, GRAY_LIGHT]),
            ("VALIGN",         (0,0), (-1,-1), "MIDDLE"),
        ]))
        story.append(at)

    else:
        no_alert = Table([[
            Paragraph(
                '<font size="11" color="#2e7d32"><b>No alerts during this period — Baby was perfectly safe!</b></font>',
                ParagraphStyle("na", alignment=TA_CENTER)
            )
        ]], colWidths=[W])
        no_alert.setStyle(TableStyle([
            ("BACKGROUND", (0,0), (-1,-1), GREEN_LIGHT),
            ("PADDING",    (0,0), (-1,-1), 16),
            ("ROUNDEDCORNERS", [6]),
        ]))
        story.append(no_alert)

    story.append(Spacer(1, 20))

    # ══════════════════════════════════════════════════════════
    # FOOTER
    # ══════════════════════════════════════════════════════════
    footer_data = [[
        Paragraph(
            '<font size="9" color="white">BabyBreath Monitoring System</font>',
            ParagraphStyle("fl", alignment=TA_LEFT)
        ),
        Paragraph(
            f'<font size="9" color="#d7b8f0">Confidential — For Parents Only</font>',
            ParagraphStyle("fc", alignment=TA_CENTER)
        ),
        Paragraph(
            f'<font size="9" color="white">{now.strftime("%Y")}</font>',
            ParagraphStyle("fr", alignment=TA_RIGHT)
        ),
    ]]
    ft = Table(footer_data, colWidths=[W*0.4, W*0.4, W*0.2])
    ft.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,-1), PURPLE_DARK),
        ("PADDING",    (0,0), (-1,-1), 10),
        ("ROUNDEDCORNERS", [6]),
    ]))
    story.append(ft)

    doc.build(story)
    print(f"  [PDF] Report generated: {filename}")
    return filename