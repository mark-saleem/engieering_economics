"""Deterministic tools for the post-midterm GENG-3130 exam material."""
import math

from engine.finance import AF, AG, AP, FP, PA, PF, PAg, irr
from engine.formatting import money, num, pc
from engine.model import Field, H, InputError, K, N, O, reg


def c_payback(v):
    flows = v["cf"]
    if len(flows) < 2:
        raise InputError("Enter the initial cost and at least one later cash flow.")
    if flows[0] >= 0:
        raise InputError("Enter the initial investment as a negative cash flow at t=0.")
    rate = v["i"]
    regular = discounted = None
    cum = flows[0]
    dcum = flows[0]
    for t, flow in enumerate(flows[1:], 1):
        old = cum
        cum += flow
        if regular is None and cum >= 0 and flow > 0:
            regular = (t - 1) + max(0.0, -old) / flow
        oldd = dcum
        dcum += flow * PF(rate, t)
        if discounted is None and dcum >= 0 and flow > 0:
            discounted = (t - 1) + max(0.0, -oldd) / (flow * PF(rate, t))
    return [K("Simple payback", ("%.3f years" % regular) if regular is not None else "Not recovered in the listed period"),
            K("Discounted payback at the MARR", ("%.3f years" % discounted) if discounted is not None else "Not recovered in the listed period"),
            O("Undiscounted balance at the end", money(cum)), O("Present worth at the MARR", money(dcum)),
            N("Payback ignores cash flows after recovery and simple payback ignores interest. Use PW/AW or a rate-of-return method for the final investment decision.")], None


reg("Final Exam", "Payback (simple and discounted)", "Module 4: time to recover first cost from uneven cash flows",
    [Field("cf", "Cash flows at t=0,1,2,... (list)", "-20000, 5000, 6000, 7000, 8000", "list", wide=True,
           hint="Enter the first cost as negative. Use 0 for years without a flow."),
     Field("i", "MARR for discounted payback (%)", "10", "pct")], c_payback,
    "Simple: cumulative undiscounted cash flows. Discounted: cumulative CF(t)(P/F,i,t).",
    kw="payback discounted payback module 4 recovery period")


def _approx_err(flows, marr):
    last = len(flows) - 1
    receipts = sum(c * (1 + marr) ** (last - t) for t, c in enumerate(flows) if c > 0)
    costs = [(-c, last - t) for t, c in enumerate(flows) if c < 0]
    if not costs or receipts <= 0:
        return None

    def gap(r):
        return sum(c * (1 + r) ** n for c, n in costs) - receipts

    lo, hi = -0.999999, 1.0
    flo, fhi = gap(lo), gap(hi)
    while flo * fhi > 0 and hi < 1e6:
        hi = hi * 2 + 1
        fhi = gap(hi)
    if flo * fhi > 0:
        return None
    for _ in range(120):
        mid = (lo + hi) / 2
        fm = gap(mid)
        if flo * fm <= 0:
            hi, fhi = mid, fm
        else:
            lo, flo = mid, fm
    return (lo + hi) / 2


def c_returns(v):
    flows, marr = v["cf"], v["i"]
    if len(flows) < 2:
        raise InputError("Enter at least two cash flows, including t=0.")
    if not any(x < 0 for x in flows) or not any(x > 0 for x in flows):
        raise InputError("Cash flows must include at least one cost (negative) and one receipt (positive).")
    pw = sum(c * PF(marr, t) for t, c in enumerate(flows))
    rate = irr(flows)
    err = _approx_err(flows, marr)
    changes = sum(1 for a, b in zip(flows, flows[1:]) if a * b < 0)
    decision = "ACCEPT" if pw > 1e-8 else ("REJECT" if pw < -1e-8 else "Marginal")
    return [K("Present worth at MARR", money(pw)), K("PW decision", decision),
            O("IRR found by numerical search", pc(rate, 4) if rate is not None else "No root found in search range"),
            O("Approximate ERR", pc(err, 4) if err is not None else "No real solution found"),
            O("Cash-flow sign changes", str(changes)),
            N("If cash-flow signs change more than once, IRR can have multiple roots. The calculator reports one root only; use ERR or PW at the MARR to make the decision. Approximate ERR compounds receipts at the MARR and costs at the unknown ERR to the final period.")], None


reg("Final Exam", "IRR, approximate ERR, and PW", "Module 5: uneven cash flows, multiple-IRR warning, decision at MARR",
    [Field("cf", "Cash flows at t=0,1,2,... (list)", "-8000, 3000, 3000, 3000, 3000", "list", wide=True,
           hint="Negative = disbursement; positive = receipt."),
     Field("i", "MARR (%)", "12", "pct")], c_returns,
    "IRR: set sum[CF(t)(P/F,i*,t)] = 0. Approx. ERR: FW(receipts at MARR) = FW(disbursements at ERR).",
    kw="irr internal rate return err external multiple irr project balance marr module 5")


def c_economic_life(v):
    purchase, install, salvage, om, rate = v["P"], v["I"], v["S"], v["om"], v["i"]
    if not salvage or len(salvage) != len(om):
        raise InputError("Enter one salvage value for each year of operation and maintenance costs.")
    if any(s < 0 for s in salvage) or any(c < 0 for c in om):
        raise InputError("Salvage values and O&M costs should be zero or positive.")
    base = purchase + install
    rows, best = [], None
    for n in range(1, len(om) + 1):
        s = salvage[n - 1]
        capital_aw = (base - s) * AP(rate, n) + s * rate
        om_pw = sum(om[t - 1] * PF(rate, t) for t in range(1, n + 1))
        om_aw = om_pw * AP(rate, n)
        total = capital_aw + om_aw
        rows.append([str(n), money(s), money(capital_aw), money(om_aw), money(total)])
        if best is None or total < best[0]:
            best = (total, n)
    return [K("Economic life", "%d years" % best[1]), K("Minimum equivalent annual cost", money(best[0])),
            O("Decision basis", "Choose the service life with the lowest total EAC (capital + O&M)."),
            N("Capital EAC = (P - S)(A/P,i,N) + S·i. O&M EAC = PW of annual O&M costs × (A/P,i,N). Sunk costs of the defender are excluded from a replacement decision.")], \
        (["Years kept", "Salvage", "Capital EAC", "O&M EAC", "Total EAC"], rows)


reg("Final Exam", "Economic life of equipment", "Replacement decisions: find the service life that minimizes equivalent annual cost",
    [Field("P", "Purchase price ($)", "60000"), Field("I", "Installation cost ($)", "0"),
     Field("S", "Salvage value at end of each year (list)", "36000, 21600, 12960, 7776, 4666, 2799", "list", wide=True),
     Field("om", "Annual O&M cost in years 1,2,... (list)", "0, 5000, 10000, 15000, 18000, 20000", "list", wide=True),
     Field("i", "MARR (%)", "5", "pct")], c_economic_life,
    "EAC(total,N) = (P-S_N)(A/P,i,N) + S_N·i + [Σ O&M_t(P/F,i,t)](A/P,i,N)",
    "Matches the lecture's $60,000 equipment example structure.", kw="replacement economic life eac defender challenger module 6 replacement decision")


def c_financial(v):
    ca, cl, inv, prep = v["ca"], v["cl"], v["inv"], v["prep"]
    ta, tl, equity = v["ta"], v["tl"], v["eq"]
    sales, income = v["sales"], v["income"]
    if min(ca, cl, inv, prep, ta, tl, equity, sales) < 0:
        raise InputError("Statement amounts must be zero or positive.")
    ratios = [("Current ratio = current assets / current liabilities", ca / cl if cl else None),
              ("Acid-test ratio = (current assets - inventory - prepaid) / current liabilities", (ca - inv - prep) / cl if cl else None),
              ("Equity ratio = equity / total assets", equity / ta if ta else None),
              ("Inventory turnover = sales / inventory", sales / inv if inv else None),
              ("Return on assets = net income / total assets", income / ta if ta else None),
              ("Return on equity = net income / total equity", income / equity if equity else None)]
    out = [K("Working capital = current assets - current liabilities", money(ca - cl))]
    for label, val in ratios:
        shown = "undefined (denominator is zero)" if val is None else (pc(val) if "Return on" in label or "Equity ratio" in label else "%.3f" % val)
        out.append(O(label, shown))
    out += [O("Balance-sheet check: liabilities + equity", money(tl + equity)),
            O("Balance-sheet check: total assets", money(ta)),
            N("Interpret ratios against the firm’s history and industry. A ratio alone does not establish that performance is good or bad. Inventory turnover is sometimes calculated using cost of goods sold instead of sales.")]
    return out, None


reg("Final Exam", "Financial ratios", "Module 6: liquidity, debt management, efficiency, and profitability",
    [Field("ca", "Current assets ($)", "16470"), Field("cl", "Current liabilities ($)", "5000"),
     Field("inv", "Inventory ($)", "10000"), Field("prep", "Prepaid items ($)", "120"),
     Field("ta", "Total assets ($)", "28970"), Field("tl", "Total liabilities ($)", "13000"),
     Field("eq", "Total equity ($)", "15970"), Field("sales", "Sales ($)", "100000"),
     Field("income", "Net income ($)", "8000")], c_financial,
    "Working capital = CA - CL; current = CA/CL; acid test = (CA-inventory-prepaids)/CL; equity = equity/assets; inventory turnover = sales/inventory; ROA = NI/assets; ROE = NI/equity.",
    kw="financial statements ratios current acid test quick working capital equity debt inventory turnover return assets equity module 6")


def c_statements(v):
    prior, current = v["prior"], v["current"]
    if len(prior) != len(current) or not prior:
        raise InputError("Enter the same number of prior and current values.")
    base = v["base"]
    rows = []
    for j, (a, b) in enumerate(zip(prior, current), 1):
        delta = b - a
        change = "n/a (prior value is zero)" if a == 0 else pc(delta / abs(a))
        common = "n/a (base is zero)" if base == 0 else pc(b / base)
        rows.append(["Item %d" % j, money(a), money(b), money(delta), change, common])
    return [N("Horizontal analysis: dollar change = current - prior; percentage change = dollar change / prior. Vertical analysis: current item / selected base. Use sales as the income-statement base, or total assets for a balance sheet.")], \
        (["Item", "Prior", "Current", "$ change", "% change", "Current / base"], rows)


reg("Final Exam", "Horizontal and vertical analysis", "Module 6: compare statement values over time and as a share of a base",
    [Field("prior", "Prior-period values (list)", "100, 65, 20, 15", "list", wide=True),
     Field("current", "Current-period values (list)", "108, 70, 22, 16", "list", wide=True),
     Field("base", "Current-period common-size base (e.g. sales or total assets)", "108")], c_statements,
    "$ change = current - prior; % change = (current - prior) / prior; common size % = current item / base.",
    kw="horizontal vertical common size trend analysis financial statement percent change module 6")


def c_review(v):
    topic = v["topic"]
    guides = {
        "Rate-of-return comparisons": [
            "Independent project: accept if IRR ≥ MARR; also check PW/AW at the MARR.",
            "Mutually exclusive projects: order by first cost, then compare incremental cash flows; accept an increment when its IRR ≥ MARR.",
            "A non-simple cash-flow pattern can have multiple IRRs. Use ERR or PW/AW for the decision.",
            "Approximate ERR: move receipts to the final period at MARR, move disbursements there at unknown ERR, then equate the future worths."],
        "Replacement decisions": [
            "Defender = asset currently in place; challenger = proposed replacement. Exclude sunk costs.",
            "For a repeating challenger, compare its minimum-life EAC with the defender’s EAC for the remaining useful life.",
            "Replace now when defender EAC > challenger EAC. For an old defender with increasing O&M, the one-year principle may apply."],
        "Preventive maintenance": [
            "Block replacement: replace all units at fixed intervals and replace failed units between blocks. Compare expected cost per unit time across candidate intervals.",
            "Age replacement: replace on failure or at a predetermined age, whichever comes first. Reliability and expected cycle length are needed.",
            "Downtime minimization is a separate objective when availability matters more than direct maintenance cost."],
        "Financial statements and business plans": [
            "Balance sheet is a snapshot: assets = liabilities + equity. Income statement reports revenue and expense over a period.",
            "Horizontal analysis compares dollars and percentage changes over time; vertical analysis expresses line items as a share of sales or total assets.",
            "Use financial ratios together with trends and industry comparisons. Common business-plan sections include executive summary, company description, market analysis, organization, funding, and marketing."],
        "Sales forecasting models": [
            "Sales potential estimates the size of a market from eligible customers and likely purchase behavior.",
            "Bass diffusion models adoption over time using innovators (p) and imitation (q). Rogers’ factors: relative advantage, compatibility, complexity, trialability, observability.",
            "ATAR: awareness × trial × availability × repeat (applied to the relevant market base); check units and the time horizon before calculating."],
        "Project risk and public infrastructure": [
            "Case themes in the lecture: optimism bias, P3/contract disputes, consultation and legal requirements, regulation/political gridlock, construction/inflation/supply risks, and governance/accountability.",
            "A cost overrun is (outturn - original estimate) / original estimate. Keep the baseline, scope, price year, and project status consistent when comparing projects.",
            "A sunk cost has already been incurred and does not change with today’s choice; include only future incremental costs and benefits in the decision."],
    }
    lines = guides[topic]
    return [H(topic)] + [N(line) for line in lines], None


reg("Final Exam", "Post-midterm topic guide", "Keyword-searchable reminders for the lecture concepts and decision rules",
    [Field("topic", "Choose a topic", "Rate-of-return comparisons", "choice", opts=[
        "Rate-of-return comparisons", "Replacement decisions", "Preventive maintenance",
        "Financial statements and business plans", "Sales forecasting models", "Project risk and public infrastructure"])],
    c_review, "Review the model assumptions and decision rule before entering numbers.",
    kw="concept theory guide module 4 module 5 module 6 module 7 bass atar rogers p3 public infrastructure")


# Tutorial-focused calculators use the same fields as the final exam versions,
# while covering the multi-part tutorial problems directly.
def c_contracts(v):
    i = v["i"]
    a = v["a1"] * PA(i, v["n1"]) + v["a2"] * PA(i, v["n2"]) * PF(i, v["n1"])
    b = sum((v["b0"] + (t - 1) * v["g"]) * PF(i, t) for t in range(1, int(round(v["n"])) + 1))
    winner = "Contract A" if a > b else ("Contract B" if b > a else "Tie")
    return [K("Present worth of Contract A", money(a)), K("Present worth of Contract B", money(b)),
            K("Preferred contract (higher PW)", winner)], None


reg("Tutorials", "Tutorial: compare two payment contracts", "Tutorial 6 Problem 1: segmented payments versus an arithmetic gradient",
    [Field("a1", "Contract A annual payment, first block ($)", "12000"), Field("n1", "Number of years in first block", "4"),
     Field("a2", "Contract A annual payment, second block ($)", "25000"), Field("n2", "Years in second block", "6"),
     Field("b0", "Contract B first payment ($)", "12000"), Field("g", "Annual increase ($)", "3500"),
     Field("n", "Number of payments", "10"), Field("i", "MARR (%)", "10", "pct")], c_contracts,
    "Compare PWA = A1(P/A,i,n1) + A2(P/A,i,n2)(P/F,i,n1) with PWB = Σ[B0+(t-1)G](P/F,i,t).",
    kw="tutorial 6 contract offers gradient segmented payments")


def c_house(v):
    p, a, s, i, n = v["P"], v["A"], v["S"], v["i"], int(round(v["N"]))
    aw = -p * AP(i, n) + a + s * AF(i, n)
    return [K("Equivalent net monthly worth", money(aw)),
            K("Decision", "BUY" if aw > 0 else ("Do not buy" if aw < 0 else "Marginal")),
            O("Monthly interest rate", pc(i)), O("Number of monthly periods", str(n))], None


reg("Tutorials", "Tutorial: monthly house investment", "Tutorial 6 Problem 2: monthly annual-worth calculation including resale",
    [Field("P", "Purchase price ($)", "500000"), Field("A", "Net monthly income ($)", "1500"),
     Field("S", "Sale price after the study period ($)", "600000"), Field("i", "Monthly interest rate (%)", "6/12", "pct"),
     Field("N", "Number of months", "60")], c_house,
    "AW/month = -P(A/P,i,N) + monthly income + S(A/F,i,N).",
    kw="tutorial 6 house monthly rent monthly annual worth resale")


def c_three_projects(v):
    i, n = v["i"], int(round(v["N"]))
    if n < 2 or n % 2:
        raise InputError("Use an even project life so the two benefit blocks have the same length.")
    p1 = -v["P1"] + v["A1"] * PA(i, n)
    p2 = -v["P2"] + v["A21"] * PA(i, n // 2) + v["A22"] * PA(i, n // 2) * PF(i, n // 2)
    p3 = -v["P3"] + (v["A3"] + v["G3"] * AG(i, n)) * PA(i, n)
    vals = [("Project 1", p1), ("Project 2", p2), ("Project 3", p3)]
    winner = max(vals, key=lambda x: x[1])[0]
    return [K("PW of Project 1", money(p1)), K("PW of Project 2", money(p2)), K("PW of Project 3", money(p3)),
            K("Preferred alternative (largest PW)", winner)], None


reg("Tutorials", "Tutorial: compare three projects by PW", "Tutorial 6 Problem 3: level, segmented, and arithmetic-gradient benefits",
    [Field("P1", "Project 1 initial cost ($)", "290000"), Field("A1", "Project 1 annual benefit ($)", "60000"),
     Field("P2", "Project 2 initial cost ($)", "310000"), Field("A21", "Project 2 annual benefit, first half ($)", "50000"),
     Field("A22", "Project 2 annual benefit, second half ($)", "100000"),
     Field("P3", "Project 3 initial cost ($)", "300000"), Field("A3", "Project 3 first annual benefit ($)", "30000"),
     Field("G3", "Project 3 annual increase ($)", "5000"), Field("N", "Common project life (years)", "20"),
     Field("i", "MARR (%)", "6", "pct")], c_three_projects,
    "Calculate all PW values over the common life. Project 2 uses two equal-length blocks; Project 3 uses an arithmetic gradient.",
    kw="tutorial 6 compare three projects gradient pw")


def c_extruders(v):
    i = v["i"]
    h_om = v["h_om"] * PAg(i, v["h_g"], v["h_n"]) * AP(i, v["h_n"])
    h_aw = -v["h_P"] * AP(i, v["h_n"]) + v["h_save"] - h_om + v["h_S"] * AF(i, v["h_n"])
    m_om = v["m_om"] + v["m_g"] * AG(i, v["m_n"])
    m_aw = -v["m_P"] * AP(i, v["m_n"]) + v["m_save"] - m_om + v["m_S"] * AF(i, v["m_n"])
    winner = "HTC Extruder" if h_aw > m_aw else ("MOQ Extruder" if m_aw > h_aw else "Tie")
    return [K("HTC Extruder annual worth", money(h_aw)), O("HTC annual O&M equivalent", money(h_om)),
            K("MOQ Extruder annual worth", money(m_aw)), O("MOQ annual O&M equivalent", money(m_om)),
            K("Preferred extruder (larger AW)", winner)], None


reg("Tutorials", "Tutorial: compare extruders by AW", "Tutorial 6 Problem 4: geometric and arithmetic maintenance gradients",
    [Field("h_P", "HTC first cost ($)", "275000"), Field("h_save", "HTC annual savings ($)", "60000"),
     Field("h_om", "HTC first-year O&M ($)", "5000"), Field("h_g", "HTC O&M growth per year (%)", "10", "pct"),
     Field("h_n", "HTC life (years)", "15"), Field("h_S", "HTC salvage value ($)", "20000"),
     Field("m_P", "MOQ first cost ($)", "175000"), Field("m_save", "MOQ annual savings ($)", "50000"),
     Field("m_om", "MOQ first-year O&M ($)", "5000"), Field("m_g", "MOQ annual O&M increase ($)", "500"),
     Field("m_n", "MOQ life (years)", "10"), Field("m_S", "MOQ salvage value ($)", "15000"),
     Field("i", "MARR (%)", "7", "pct")], c_extruders,
    "For the geometric O&M series, convert its PW to AW. For arithmetic O&M, AW = first-year cost + increase(A/G).",
    kw="tutorial 6 extruder annual worth geometric gradient maintenance")


def c_unknown_annual(v):
    n, rate = int(round(v["N"])), v["i"]
    if n < 1:
        raise InputError("The service life must be at least one period.")
    annual = (v["PW"] + v["P"]) / PA(rate, n)
    flows = [-v["P"]] + [annual] * n
    return [K("Implied equal annual receipt", money(annual)),
            O("IRR of the implied cash flow", pc(irr(flows), 4) if irr(flows) is not None else "No root found"),
            O("Cash flows", "-%s at t=0, then %s per year for %d years" % (money(v["P"]), money(annual), n))], None


reg("Tutorials", "Tutorial: recover missing annual cash flow and IRR", "Tutorial 8 Problem 2: infer an annuity from PW, then solve its IRR",
    [Field("PW", "Known present worth ($)", "49399"), Field("P", "First cost ($)", "350000"),
     Field("N", "Service life (years)", "10"), Field("i", "Rate used for the known PW (%)", "10", "pct")], c_unknown_annual,
    "PW = -P + A(P/A,i,N); solve A, then solve -P + A(P/A,IRR,N) = 0.",
    kw="tutorial 8 unknown receipt lost cash flow known pw annuity irr")


def c_salvage_break_even(v):
    n, i = int(round(v["N"])), v["i"]
    pw_n = v["Pn"] + v["An"] * PA(i, n)
    pw_t_before_salvage = v["Pt"] + v["At"] * PA(i, n)
    pf = PF(i, n)
    salvage = (pw_t_before_salvage - pw_n) / pf
    return [K("Break-even salvage value at year %d" % n, money(salvage)),
            O("If TMG salvage is above this value", "TMG is preferred"),
            O("If TMG salvage is below this value", "Nordic is preferred"),
            O("Study-period PW of Nordic costs", money(pw_n)),
            O("TMG cost PW before salvage credit", money(pw_t_before_salvage))], None


reg("Tutorials", "Tutorial: break-even salvage value", "Tutorial 7 Problem 1(c): find the salvage value that changes the choice",
    [Field("Pn", "Nordic first cost ($)", "3700"), Field("An", "Nordic annual operating cost ($)", "350"),
     Field("Pt", "TMG first cost ($)", "4500"), Field("At", "TMG annual operating cost ($)", "470"),
     Field("N", "Study period (years)", "8"), Field("i", "MARR (%)", "7", "pct")], c_salvage_break_even,
    "Set Nordic PW of costs = TMG PW of costs - X(P/F,i,N); solve for X.",
    kw="tutorial 7 break even salvage value snowblower tmg nordic")


def c_balance_sheet(v):
    bldg = v["bldg_p"] - v["bldg_age"] * (v["bldg_p"] - v["bldg_s"]) / v["bldg_n"]
    equip = v["equip_p"] * (1 - v["d"]) ** v["equip_age"]
    assets = v["land"] + v["ca"] + bldg + equip
    long_term_liabs = v["tl_equity"] - v["current_liabs"] - v["equity"]
    debt = long_term_liabs - v["other_ltl"] - v["current_debt"]
    return [K("Total assets", money(assets)), O("Building and plant book value (SLD)", money(bldg)),
            O("Equipment book value (DBD)", money(equip)), O("Long-term debt", money(debt)),
            N("Assets = liabilities + equity. Long-term debt is found after subtracting current liabilities, equity, other long-term liabilities, and any current portion of long-term debt from total liabilities and equity.")], None


reg("Tutorials", "Tutorial: complete a balance sheet", "Tutorial 9 Problem 1: calculate asset book values, total assets, and long-term debt",
    [Field("land", "Land book value ($)", "2000000"), Field("ca", "Current assets ($)", "2900000"),
     Field("bldg_p", "Building and plant original cost ($)", "4000000"), Field("bldg_s", "Building and plant salvage ($)", "1000000"),
     Field("bldg_n", "Building and plant useful life (years)", "20"), Field("bldg_age", "Building and plant age (years)", "5"),
     Field("equip_p", "Equipment original cost ($)", "2500000"), Field("d", "Equipment DBD rate (%)", "7", "pct"),
     Field("equip_age", "Equipment age (years)", "5"), Field("tl_equity", "Total liabilities and equity ($)", "9889221"),
     Field("current_liabs", "Current liabilities ($)", "6889221"), Field("equity", "Total equity ($)", "2000000"),
     Field("other_ltl", "Other long-term liabilities ($)", "0"), Field("current_debt", "Current portion of long-term debt ($)", "250000")], c_balance_sheet,
    "SLD book value = cost - age[(cost-salvage)/life]. DBD book value = cost(1-d)^age.",
    kw="tutorial 9 balance sheet total assets long term debt depreciation sld dbd")


def c_ratio_strategy(v):
    return [H("Current ratio"), N("Pay back short-term loans."),
            H("Quick / acid-test ratio"), N("Reduce inventory or pay back short-term loans."),
            H("Equity ratio"), N("Reduce inventory, pay back short-term loans, or increase retained earnings."),
            K("Most broadly effective single strategy", "Pay back short-term loans"),
            N("This follows the tutorial's stated subtotal assumptions. Check the balance-sheet entries and the precise ratio definitions if the question changes how a transaction is recorded.")], None


reg("Tutorials", "Tutorial: improve financial ratios", "Tutorial 9 Problem 3: choose changes that improve current, quick, and equity ratios",
    [], c_ratio_strategy,
    "Current = current assets/current liabilities; quick = (current assets-inventory)/current liabilities; equity = equity/assets.",
    kw="tutorial 9 ratio strategy reduce inventory loan retained earnings current quick equity")


def c_incremental_ladder(v):
    rates, marr = v["rates"], v["i"]
    candidates = ["C", "D", "E", "F"]
    if len(rates) != len(candidates):
        raise InputError("Enter one incremental IRR for each challenger C, D, E, and F, in that order.")
    winner, rows = v["start"], []
    for candidate, rate in zip(candidates, rates):
        current = winner
        if rate >= marr:
            winner = candidate
        rows.append([current, candidate, pc(rate), pc(marr), "Replace current winner" if winner != current else "Keep current winner", winner])
    return [K("Selected project", winner), N("At each step, compare the next challenger incrementally with the current winner. Keep the current winner when incremental IRR < MARR.")], \
        (["Current winner", "Challenger", "Incremental IRR", "MARR", "Decision", "Winner after step"], rows)


reg("Tutorials", "Tutorial: incremental project selection", "Tutorial 8 Problem 1(c): update the winner using incremental IRRs",
    [Field("start", "Winner before the listed challenges", "B", "choice", opts=["B", "C", "D", "E"]),
     Field("rates", "Incremental IRR for C, D, E, F in that order (%)", "11, 9, 8, 13", "plist", wide=True),
     Field("i", "MARR (%)", "10", "pct")], c_incremental_ladder,
    "Move through alternatives in order. Replace the current winner only when the incremental IRR is at least the MARR.",
    kw="tutorial 8 incremental irr project ladder mutually exclusive selection")


def c_compare_flows(v):
    a, b, i = v["a"], v["b"], v["i"]
    if len(a) != len(b) or len(a) < 2:
        raise InputError("Enter both alternatives at the same times, including t=0, with at least two periods.")
    n = len(a) - 1
    pa = sum(c * PF(i, t) for t, c in enumerate(a))
    pb = sum(c * PF(i, t) for t, c in enumerate(b))
    aw_a, aw_b = pa * AP(i, n), pb * AP(i, n)
    fw_a, fw_b = pa * FP(i, n), pb * FP(i, n)
    winner = "Alternative A" if pa > pb else ("Alternative B" if pb > pa else "Tie")
    return [K("PW of A", money(pa)), K("PW of B", money(pb)), K("Preferred by PW", winner),
            O("AW of A / B", "%s / %s" % (money(aw_a), money(aw_b))),
            O("FW of A / B at year %d" % n, "%s / %s" % (money(fw_a), money(fw_b)))], None


reg("Final Exam", "Compare two complete cash-flow lists", "Module 4: compare alternatives by PW, AW, and FW at a common study life",
    [Field("a", "Alternative A cash flows at t=0,1,2,...", "-10000, 2000, 2000, 2000", "list", wide=True),
     Field("b", "Alternative B cash flows at the same times", "0, 3000, 3000, 3000", "list", wide=True),
     Field("i", "Interest rate / MARR (%)", "10", "pct")], c_compare_flows,
    "PW = Σ CF(t)(P/F,i,t). AW = PW(A/P,i,N). FW = PW(F/P,i,N).",
    kw="module 4 compare project plans cash flow future worth annual worth present worth")


def _normal_cdf(x, mean, sd):
    return 0.5 * (1.0 + math.erf((x - mean) / (sd * math.sqrt(2.0))))


def c_pm(v):
    mean, sd, cp, cf = v["mean"], v["sd"], v["cp"], v["cf"]
    times, policy = v["times"], v["policy"]
    if mean <= 0 or sd <= 0 or cp < 0 or cf < 0 or not times or any(t <= 0 for t in times):
        raise InputError("Use positive lifetime, standard deviation, and candidate replacement ages, and non-negative costs.")
    rows, best = [], None
    for tp in times:
        if policy == "Constant interval (block replacement)":
            # Expected number of failures in the interval is the renewal sum.
            expected = 0.0
            k = 1
            while k * mean <= tp + 8 * math.sqrt(k) * sd and k <= 500:
                expected += _normal_cdf(tp, k * mean, math.sqrt(k) * sd)
                k += 1
            expected_cycle = tp
            cost = (cp + cf * expected) / expected_cycle
        else:
            reliability = 1.0 - _normal_cdf(tp, mean, sd)
            # Numerically integrate reliability from age 0 to tp (trapezoids).
            steps = 500
            dx = tp / steps
            area = 0.5 * (1.0 + reliability)
            for j in range(1, steps):
                area += 1.0 - _normal_cdf(j * dx, mean, sd)
            expected_cycle = area * dx
            expected = 1.0 - reliability
            cost = (cp * reliability + cf * expected) / expected_cycle if expected_cycle else float("inf")
        rows.append([num(tp, 2), num(expected, 5), num(expected_cycle, 2), money(cost)])
        if best is None or cost < best[0]:
            best = (cost, tp)
    return [K("Lowest expected cost per time", "%s per time unit" % money(best[0])),
            K("Preferred replacement interval / age", num(best[1], 2)),
            N("For constant intervals, expected failures use the normal renewal sum. For predetermined age, replace on failure or at the selected age, whichever comes first. This model assumes independent identically distributed normal lifetimes and uses numerical integration.")], \
        (["Candidate age", "Expected failures / failure probability", "Expected cycle length", "Expected cost per time"], rows)


reg("Final Exam", "Preventive replacement policy optimizer", "Module 6: compare constant-interval or predetermined-age policies using normal lifetimes",
    [Field("policy", "Policy", "Constant interval (block replacement)", "choice", opts=["Constant interval (block replacement)", "Replace at predetermined age"]),
     Field("mean", "Mean component lifetime", "1000000"), Field("sd", "Lifetime standard deviation", "100000"),
     Field("cp", "Preventive replacement cost ($)", "50"), Field("cf", "Failure replacement cost ($)", "100"),
     Field("times", "Candidate intervals / ages (list)", "500000, 600000, 700000, 800000, 900000, 1000000", "list", wide=True)], c_pm,
    "Constant interval: (Cp + Cf M(tp)) / tp. Predetermined age: [Cp R(tp) + Cf(1-R(tp))] / integral_0^tp R(t)dt.",
    kw="module 6 preventive maintenance component replacement normal reliability block predetermined age")


def c_purchase_intent(v):
    shares, conversion = v["shares"], v["conversion"]
    if not shares or len(shares) != len(conversion):
        raise InputError("Enter the same number of purchase-intention shares and conversion rates.")
    if any(x < 0 for x in shares + conversion) or sum(shares) > 1.000001 or any(x > 1 for x in conversion):
        raise InputError("Shares and conversion rates must be between 0 and 100%; category shares may total at most 100%.")
    base_share = sum(s * c for s, c in zip(shares, conversion))
    forecast = base_share * v["aware"] * v["available"]
    units = forecast * v["market"]
    return [K("Purchase share, assuming full awareness and availability", pc(base_share)),
            K("Adjusted forecast share", pc(forecast)), O("Expected buyers in the target market", num(units, 0)),
            N("Each intent category is weighted by the historical fraction of people in that category who actually buy. The result is then adjusted for awareness and product availability.")], None


reg("Final Exam", "Purchase-intent sales forecast", "Module 6: translate stated purchase intentions into sales potential",
    [Field("shares", "Purchase-intention category shares (%)", "5, 36, 33, 26, 0", "plist", wide=True),
     Field("conversion", "Historical actual-purchase rate for each category (%)", "90, 40, 10, 0, 0", "plist", wide=True),
     Field("aware", "Market awareness (%)", "60", "pct"), Field("available", "Product availability (%)", "80", "pct"),
     Field("market", "Size of target market (people or buying units)", "10000")], c_purchase_intent,
    "Potential share = Σ(category share × historical conversion). Forecast share = potential share × awareness × availability.",
    kw="module 6 sales potential purchase intention forecast awareness availability")


def c_bass(v):
    M, cum, p, q = v["M"], v["K"], v["p"], v["q"]
    if M <= 0 or cum < 0 or cum > M or p < 0 or q < 0:
        raise InputError("Use M > 0, cumulative adopters between 0 and M, and non-negative p and q.")
    probability = p + q * cum / M
    adopters = probability * (M - cum)
    return [K("Purchase probability among remaining non-adopters", pc(probability)),
            K("Expected new adopters this period", num(adopters, 2)),
            O("Cumulative adopters after this period", num(cum + adopters, 2)),
            N("The Bass model combines external influence (innovation coefficient p) and internal social influence (imitation coefficient q). It assumes a fixed market potential and does not include repeat purchases.")], None


reg("Final Exam", "Bass diffusion forecast", "Module 6: forecast new adopters from innovation and imitation effects",
    [Field("M", "Market potential, M", "100000"), Field("K", "Cumulative adopters before this period, K", "10000"),
     Field("p", "External influence coefficient, p (%)", "2", "pct"),
     Field("q", "Internal influence coefficient, q (%)", "30", "pct")], c_bass,
    "New adopters = (p + qK/M)(M-K).",
    kw="module 6 bass model innovation imitation diffusion adopters")


def c_atar(v):
    buyers = v["market"] * v["aware"] * v["trial"] * v["available"]
    units = buyers * v["repeat"] * v["units"]
    unit_profit = v["price"] - v["cost"]
    return [K("Buying units reaching repeat purchase", num(buyers * v["repeat"], 2)),
            K("Annual units sold under the slide's repeat-sales model", num(units, 2)),
            K("Profit per unit", money(unit_profit)), K("Forecast annual profit", money(units * unit_profit)),
            N("This follows the lecture's ATAR factors: market, awareness, trial, availability, repeat purchase, and units bought by repeaters. It does not add first-trial units separately.")], None


reg("Final Exam", "ATAR sales and profit forecast", "Module 6: forecast repeat sales and profit using awareness, trial, availability, and repeat purchase",
    [Field("market", "Number of buying units in market", "100000"), Field("aware", "Aware of product (%)", "60", "pct"),
     Field("trial", "Would try if available (%)", "20", "pct"), Field("available", "Product availability (%)", "80", "pct"),
     Field("repeat", "Triers who repeat purchase (%)", "30", "pct"), Field("units", "Units repeaters buy per year", "2"),
     Field("price", "Revenue per unit ($)", "50"), Field("cost", "Cost per unit ($)", "30")], c_atar,
    "Units sold = market × awareness × trial × availability × repeat × units per repeater. Profit = units sold × (revenue - cost).",
    kw="module 6 atar awareness trial availability repeat profit sales forecast")


def c_project_ranking(v):
    costs, benefits, lives, salvage, i = v["P"], v["A"], v["N"], v["S"], v["i"]
    if not costs or not (len(costs) == len(benefits) == len(lives) == len(salvage)):
        raise InputError("Enter the same number of first costs, annual benefits, lives, and salvage values.")
    rows, best = [], None
    for idx, (p, a, n, s) in enumerate(zip(costs, benefits, lives, salvage), 1):
        n = int(round(n))
        if n < 1:
            raise InputError("Every project life must be at least one period.")
        aw = -p * AP(i, n) + a + s * AF(i, n)
        pw = aw * PA(i, n)
        rows.append(["Project %d" % idx, money(p), money(a), str(n), money(s), money(aw), money(pw)])
        if best is None or aw > best[0]:
            best = aw, idx
    return [K("Best alternative by AW", "Project %d" % best[1]), K("Highest annual worth", money(best[0])),
            N("For cost-only options, the least-negative AW is preferred. For benefit projects, the largest AW is preferred. Mutually exclusive alternatives are compared one at a time.")], \
        (["Project", "First cost", "Annual benefit", "Life", "Salvage", "AW", "PW over own life"], rows)


reg("Final Exam", "Rank multiple projects by AW", "Compare many level-benefit projects with different lives and salvage values",
    [Field("P", "First costs, in project order ($ list)", "100000, 150000, 200000, 255000", "list", wide=True),
     Field("A", "Net annual benefits in the same order ($ list)", "25000, 34000, 46000, 55000", "list", wide=True),
     Field("N", "Lives in the same order (periods list)", "10, 10, 10, 10", "list", wide=True),
     Field("S", "Salvage values in the same order ($ list)", "0, 0, 0, 0", "list", wide=True),
     Field("i", "Interest rate / MARR (%)", "15", "pct")], c_project_ranking,
    "AW = -P(A/P,i,N) + A + S(A/F,i,N).",
    kw="module 4 multiple projects rank alternatives fly by night lathes annual worth")


def c_break_even_salvage(v):
    a, b, i, t = v["a"], v["b"], v["i"], int(round(v["t"]))
    if len(a) != len(b) or len(a) < 2 or t < 1 or t >= len(a):
        raise InputError("Enter equal-length cash-flow lists and a salvage period within the study period.")
    pwa = sum(x * PF(i, k) for k, x in enumerate(a))
    pwb = sum(x * PF(i, k) for k, x in enumerate(b))
    salvage = (pwa - pwb) / PF(i, t)
    return [K("Break-even salvage value for Alternative B", money(salvage)),
            O("If actual salvage is above break-even", "Alternative B has the higher PW"),
            O("If actual salvage is below break-even", "Alternative A has the higher PW"),
            O("PW of Alternative A", money(pwa)), O("PW of B before salvage", money(pwb))], None


def c_quiz6_common_life(v):
    lives = [int(round(x)) for x in v["lives"]]
    b_life = int(round(v["b_life"]))
    if not lives or any(n < 1 for n in lives) or b_life < 1:
        raise InputError("Enter positive whole-number service lives.")
    common = math.lcm(*lives)
    return [K("Common replacement-study period (LCM)", "%d years" % common),
            K("Model B life for its AW calculation", "%d years" % b_life),
            O("Rule", "Annualize each model over its own service life; use the LCM as the common repeatability horizon when comparing lives.")], None


reg("Final Exam", "Quiz 6: common life and AW basis", "Quiz 6 Question 1: common replacement period and Model B annual-worth period",
    [Field("lives", "Model service lives (years list)", "4, 6, 7", "list", wide=True),
     Field("b_life", "Model B service life for AW (years)", "6")], c_quiz6_common_life,
    "Common period = LCM of the model lives. AW for each model is calculated over its own service life.",
    kw="quiz 6 stenco AGV common life least common multiple annual worth period")


reg("Final Exam", "Break-even salvage from two cash-flow lists", "Module 4: solve the salvage value that makes two alternatives equivalent",
    [Field("a", "Alternative A cash flows (list)", "-15000, -6400, -6400, -6400", "list", wide=True),
     Field("b", "Alternative B cash flows before salvage (list)", "-25000, -5625, -5625, -5625", "list", wide=True),
     Field("i", "Interest rate / MARR (%)", "9", "pct"), Field("t", "Period receiving salvage", "3")], c_break_even_salvage,
    "Solve PW(A) = PW(B without salvage) + S(P/F,i,t).",
    kw="module 4 break even salvage value study period rental purchase")
