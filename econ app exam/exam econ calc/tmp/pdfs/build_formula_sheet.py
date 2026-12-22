from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (BaseDocTemplate, Frame, PageTemplate, PageBreak, Paragraph,
                                Spacer, Table, TableStyle, KeepTogether)

OUT = r"C:\Users\mark_\Desktop\Projects\econ_app\econ app exam\exam econ calc\GENG3130_Post_Midterm_Formula_Sheet.pdf"
NAVY = colors.HexColor("#17324D")
BLUE = colors.HexColor("#246A9A")
PALE = colors.HexColor("#F2F6FA")
INK = colors.HexColor("#18222D")
MUTED = colors.HexColor("#526273")

styles = getSampleStyleSheet()
title = ParagraphStyle("title", parent=styles["Title"], fontName="Helvetica-Bold", fontSize=20,
                       leading=23, textColor=NAVY, alignment=TA_LEFT, spaceAfter=3)
sub = ParagraphStyle("sub", parent=styles["Normal"], fontSize=8.2, leading=11, textColor=MUTED)
section = ParagraphStyle("section", parent=styles["Heading2"], fontName="Helvetica-Bold", fontSize=12,
                         leading=14, textColor=BLUE, spaceBefore=2, spaceAfter=5)
label = ParagraphStyle("label", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=8.4,
                       leading=10.3, textColor=NAVY)
mathstyle = ParagraphStyle("math", parent=styles["Normal"], fontName="Helvetica", fontSize=10.4,
                           leading=13, textColor=INK, alignment=TA_CENTER)
smallmath = ParagraphStyle("smallmath", parent=mathstyle, fontSize=9.1, leading=11.5)
meaning = ParagraphStyle("meaning", parent=styles["Normal"], fontSize=7.5, leading=9.3,
                         textColor=MUTED)
note = ParagraphStyle("note", parent=styles["Normal"], fontSize=7.6, leading=9.5,
                      textColor=INK)


def P(text, style=mathstyle):
    return Paragraph(text, style)


def frac(top, bottom, style=mathstyle):
    t = Table([[P(top, style)], [P(bottom, style)]], hAlign="CENTER")
    t.setStyle(TableStyle([
        ("LINEBELOW", (0, 0), (-1, 0), 0.8, INK),
        ("LEFTPADDING", (0, 0), (-1, -1), 3), ("RIGHTPADDING", (0, 0), (-1, -1), 3),
        ("TOPPADDING", (0, 0), (-1, 0), 0), ("BOTTOMPADDING", (0, 0), (-1, 0), 1),
        ("TOPPADDING", (0, 1), (-1, 1), 1), ("BOTTOMPADDING", (0, 1), (-1, 1), 0),
    ]))
    return t


def eq(*parts, compact=False):
    st = smallmath if compact else mathstyle
    cells = [frac(a, b, st) if isinstance(x, tuple) else P(x, st) for x in parts for a, b in ([x] if isinstance(x, tuple) else [(None, None)])]
    t = Table([cells], hAlign="CENTER")
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                           ("LEFTPADDING", (0, 0), (-1, -1), 2), ("RIGHTPADDING", (0, 0), (-1, -1), 2),
                           ("TOPPADDING", (0, 0), (-1, -1), 1), ("BOTTOMPADDING", (0, 0), (-1, -1), 1)]))
    return t


def card(name, equation, desc, compact=False):
    content = [P(name, label), Spacer(1, 2), equation, Spacer(1, 2), P(desc, meaning)]
    t = Table([[content]], colWidths=[3.48 * inch], hAlign="LEFT")
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), PALE),
                           ("BOX", (0, 0), (-1, -1), 0.45, colors.HexColor("#C9D5E0")),
                           ("LEFTPADDING", (0, 0), (-1, -1), 7), ("RIGHTPADDING", (0, 0), (-1, -1), 7),
                           ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]))
    return KeepTogether([t, Spacer(1, 6)])


def group(head, cards):
    return [P(head, section)] + cards


pages = []

# Page 1: time value and interest factors.
left1 = group("1. Time value of money", [
    card("Single-payment future worth (F/P)", eq("F = P", "(1 + i)<super>N</super>"),
         "Move present amount P forward N periods at periodic rate i."),
    card("Single-payment present worth (P/F)", eq("P = ", ("F", "(1 + i)<super>N</super>")),
         "Discount a future amount F back N periods."),
    card("Uniform-series future worth (F/A)", eq("F = A", frac("(1 + i)<super>N</super> - 1", "i")),
         "A is a constant end-of-period payment for N periods."),
    card("Uniform-series present worth (P/A)", eq("P = A", frac("(1 + i)<super>N</super> - 1", "i(1 + i)<super>N</super>")),
         "Present worth of equal end-of-period amounts."),
    card("Capital recovery / annual amount (A/P)", eq("A = P", frac("i(1 + i)<super>N</super>", "(1 + i)<super>N</super> - 1")),
         "Convert a present amount to an equivalent uniform amount."),
    card("Sinking fund / annual deposit (A/F)", eq("A = F", frac("i", "(1 + i)<super>N</super> - 1")),
         "Uniform deposit required to accumulate future amount F."),
])
right1 = group("2. Gradients and rate conversion", [
    card("Arithmetic-gradient annual-worth factor (A/G)", eq("A<sub>G</sub> = G", ("1", "i"), " - ", ("N", "(1 + i)<super>N</super> - 1")),
         "For a gradient 0, G, 2G, ...; add the base uniform amount separately."),
    card("Geometric-gradient present worth (P/A<sub>1</sub>)", eq("P = A<sub>1</sub>", frac("1 - ((1 + g)/(1 + i))<super>N</super>", "i - g"), compact=True),
         "A<sub>1</sub> is the first end-of-period amount, growing by g each period; i is not equal to g.", compact=True),
    card("Effective rate from nominal rate", eq("i<sub>eff</sub> =", frac("(1 + r/m)<super>m</super> - 1", "1")),
         "r is nominal annual rate; m is compounding periods per year. Periodic rate = r/m."),
    card("Effective annual rate from periodic rate", eq("i<sub>annual</sub> = (1 + i<sub>period</sub>)<super>m</super> - 1"),
         "Use when cash-flow periods are monthly, quarterly, etc."),
    card("Real rate after inflation", eq("i<sub>real</sub> =", ("1 + i<sub>market</sub>", "1 + f"), " - 1"),
         "f is the inflation rate; keep dollars and interest rates on the same basis."),
])
pages.append(("Interest factors", left1, right1,
              "Notation: P = present amount; F = future amount; A = equal periodic amount; G = arithmetic increase; i = effective rate per period; N = number of periods."))

# Page 2: project comparison and returns.
left2 = group("3. Project worth and selection", [
    card("Present worth of any cash-flow series", eq("PW =", ("CF<sub>0</sub>", "1"), " + ", ("CF<sub>1</sub>", "(1 + i)"), " + ... + ", ("CF<sub>N</sub>", "(1 + i)<super>N</super>"), compact=True),
         "Equivalent form: PW = Σ CF<sub>t</sub>/(1+i)<super>t</super>. Include costs as negative and benefits as positive."),
    card("Annual worth and future worth", eq("AW = PW", "(A/P, i, N)"),
         "AW = PW × [i(1+i)<super>N</super>/((1+i)<super>N</super>-1)]. FW = PW(1+i)<super>N</super>."),
    card("Equivalent annual cost with salvage", eq("EAC = (P - S)(A/P, i, N) + Si"),
         "For a first cost P, end-of-life salvage S, and N-year life."),
    card("Incremental analysis", eq("ΔCF<sub>t</sub> = CF<sub>challenger,t</sub> - CF<sub>defender,t</sub>"),
         "Order mutually exclusive options by first cost. Accept an increment when its IRR ≥ MARR."),
    card("Break-even salvage value", eq("S<super>*</super> =", frac("PW<sub>A</sub> - PW<sub>B, no salvage</sub>", "(P/F, i, N)")),
         "Set the alternatives' PW equal and solve for salvage S received at period N."),
])
right2 = group("4. Payback and rates of return", [
    card("Simple payback with partial-year recovery", eq("Payback = (t - 1) +", frac("unrecovered cost after year t-1", "cash inflow during year t"), compact=True),
         "Use the first year t in which cumulative undiscounted cash flow reaches zero."),
    card("Discounted payback", eq("Cumulative PW through t =", ("CF<sub>0</sub>", "1"), " + Σ ", ("CF<sub>k</sub>", "(1 + i)<super>k</super>")),
         "The discounted cumulative total first reaches zero at the recovery time. This is not a complete investment decision rule."),
    card("Internal rate of return (IRR)", eq("0 =", ("CF<sub>0</sub>", "1"), " + Σ ", ("CF<sub>t</sub>", "(1 + IRR)<super>t</super>")),
         "Solve the rate that makes PW zero. Accept an independent project if IRR ≥ MARR; multiple sign changes can create multiple IRRs."),
    card("Approximate external rate of return (ERR)", eq("Σ Receipts<sub>t</sub>(1 + MARR)<super>N-t</super> = Σ Costs<sub>t</sub>(1 + ERR)<super>N-t</super>", compact=True),
         "Compound positive flows at MARR and negative flows at ERR to the common final period; solve for ERR.", compact=True),
])
pages.append(("Project evaluation", left2, right2,
              "For mutually exclusive alternatives use incremental analysis. For independent projects, PW ≥ 0 at MARR is the standard acceptance test."))

# Page 3: replacement and maintenance.
left3 = group("5. Replacement decisions", [
    card("Capital recovery cost", eq("CR = (P - S<sub>N</sub>)(A/P, i, N) + iS<sub>N</sub>"),
         "Annual equivalent of purchase and resale value over a candidate service life."),
    card("Total equivalent annual cost", eq("EAC<sub>N</sub> = CR +", ("Σ<sub>t=1</sub><super>N</super> OM<sub>t</sub>(P/F, i, t)", "1"), " × (A/P, i, N)", compact=True),
         "Find EAC for each candidate life; economic life minimizes capital plus O&M annual cost."),
    card("Defender versus challenger", eq("Replace when EAC<sub>defender</sub> &gt; EAC<sub>challenger</sub>"),
         "Use future costs and benefits. Exclude sunk costs already incurred."),
])
right3 = group("6. Preventive maintenance", [
    card("Reliability and failure probability", eq("R(t) = 1 - F(t)"),
         "R(t) is probability a component survives beyond t; F(t) is cumulative failure probability."),
    card("Normal lifetime model", eq("z =", ("t - μ", "σ"), ";   F(t) = Φ(z);   R(t) = 1 - Φ(z)", compact=True),
         "μ is mean life, σ is standard deviation, and Φ is the standard normal cumulative distribution."),
    card("Constant-interval / block replacement cost rate", eq("C(t<sub>p</sub>) =", frac("C<sub>p</sub> + C<sub>f</sub>M(t<sub>p</sub>)", "t<sub>p</sub>")),
         "M(t<sub>p</sub>) = Σ<sub>k=1</sub>∞ F<sub>k</sub>(t<sub>p</sub>) is expected failures in the interval. Choose t<sub>p</sub> with lowest cost per unit time."),
    card("Predetermined-age replacement cost rate", eq("C(t<sub>p</sub>) =", frac("C<sub>p</sub>R(t<sub>p</sub>) + C<sub>f</sub>[1 - R(t<sub>p</sub>)]", "∫<sub>0</sub><super>t<sub>p</sub></super> R(t) dt"), compact=True),
         "Replace on failure or at age t<sub>p</sub>, whichever comes first. Choose age with lowest expected cost per unit time.", compact=True),
])
pages.append(("Replacement and maintenance", left3, right3,
              "C<sub>p</sub> = preventive replacement cost; C<sub>f</sub> = failure replacement cost; OM<sub>t</sub> = operating and maintenance cost in period t."))

# Page 4: business analysis and forecasts.
left4 = group("7. Financial statement analysis", [
    card("Accounting identity", eq("Assets = Liabilities + Equity"),
         "Balance sheet identity at a point in time."),
    card("Working capital and liquidity ratios", eq("Working capital = Current assets - Current liabilities"),
         "Current ratio = Current assets / Current liabilities."),
    card("Acid-test (quick) ratio", eq("Quick ratio =", frac("Current assets - Inventory - Prepaid items", "Current liabilities"), compact=True),
         "A stricter short-term liquidity measure."),
    card("Equity ratio and returns", eq("Equity ratio =", frac("Equity", "Total assets"), compact=True),
         "ROA = Net income / Total assets. ROE = Net income / Total equity."),
    card("Inventory turnover", eq("Inventory turnover =", frac("Sales (or COGS)", "Average inventory"), compact=True),
         "Use the numerator specified by the question; some courses use COGS."),
    card("Horizontal analysis", eq("Dollar change = Current - Prior"),
         "% change = (Current - Prior) / Prior × 100%."),
    card("Vertical / common-size analysis", eq("Common-size % =", ("Statement item", "Base amount"), " × 100%"),
         "Income statement base is usually sales; balance-sheet base is usually total assets."),
])
right4 = group("8. Sales forecasting", [
    card("Purchase-intent forecast", eq("Forecast share = Σ(s<sub>j</sub>c<sub>j</sub>) × Awareness × Availability", compact=True),
         "Expected buyers = target market × forecast share. s<sub>j</sub> is intent-group share; c<sub>j</sub> is its historical conversion rate."),
    card("Bass diffusion: new adopters", eq("n(t) = (p + q", ("K(t)", "M"), ")(M - K(t))")),
         "M = market potential; K(t) = cumulative adopters before this period; p = innovation; q = imitation."),
    card("ATAR repeat sales and profit", eq("Units = Market × Awareness × Trial × Availability × Repeat × Units per repeater", compact=True),
         "Profit = units × (revenue per unit - cost per unit). Convert percentage inputs to decimals."),
    card("Percentage input reminder", eq("x% =", frac("x", "100")),
         "Enter 60% as 0.60 in a manual equation. Keep time period and rate period consistent."),
])
pages.append(("Financial analysis and forecasting", left4, right4,
              "Check units, time periods, sign conventions, and the exact base amount before substituting values."))


def draw_page(canvas, doc):
    canvas.saveState()
    w, h = letter
    if doc.page == 1:
        canvas.setFillColor(NAVY)
        canvas.rect(0, h - 13, w, 13, fill=1, stroke=0)
    canvas.setStrokeColor(colors.HexColor("#D5DEE7"))
    canvas.line(doc.leftMargin, 29, w - doc.rightMargin, 29)
    canvas.setFont("Helvetica", 7)
    canvas.setFillColor(MUTED)
    canvas.drawString(doc.leftMargin, 18, "GENG-3130 | Post-midterm engineering economics formulas")
    canvas.drawRightString(w - doc.rightMargin, 18, "Page %d" % doc.page)
    canvas.restoreState()


doc = BaseDocTemplate(OUT, pagesize=letter, leftMargin=0.55*inch, rightMargin=0.55*inch,
                      topMargin=0.50*inch, bottomMargin=0.48*inch,
                      title="GENG-3130 Post-Midterm Formula Sheet", author="OpenAI")
col_gap = 0.22 * inch
col_w = (letter[0] - doc.leftMargin - doc.rightMargin - col_gap) / 2
frame1 = Frame(doc.leftMargin, doc.bottomMargin, col_w, letter[1]-doc.topMargin-doc.bottomMargin,
               leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0, id="left")
frame2 = Frame(doc.leftMargin+col_w+col_gap, doc.bottomMargin, col_w,
               letter[1]-doc.topMargin-doc.bottomMargin,
               leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0, id="right")
doc.addPageTemplates([PageTemplate(id="two-col", frames=[frame1, frame2], onPage=draw_page)])

story = []
for pi, (head, left, right, footer_note) in enumerate(pages):
    if pi:
        story.append(PageBreak())
    header = [P("GENG-3130 Post-Midterm Formula Sheet", title),
              P(head + " | Typeset equations and quick variable reminders", sub), Spacer(1, 7)]
    # A two-cell table keeps each topic's formulas together in its own column.
    left_content = header + left + [Spacer(1, 5), P(footer_note, note)]
    right_content = right
    columns = Table([[left_content, right_content]], colWidths=[col_w, col_w], hAlign="LEFT")
    columns.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"),
                                 ("LEFTPADDING", (0, 0), (-1, -1), 0),
                                 ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                                 ("TOPPADDING", (0, 0), (-1, -1), 0),
                                 ("BOTTOMPADDING", (0, 0), (-1, -1), 0)]))
    story.append(columns)
doc.build(story)
print(OUT)
