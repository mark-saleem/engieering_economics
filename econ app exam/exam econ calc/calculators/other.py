from engine.finance import AF, AG, AP, FA, FP, PA, PAg, PF, TBL
from engine.formatting import fac, money, pc
from engine.model import Field, H, InputError, K, N, O, reg


# ---------- Depreciation ----------
def a_dep(v):
    base = {"P", "S", "N", "n"}
    return base | ({"d"} if v["dsrc"] == "Given d" else set())

def c_dep(v):
    P, S, N, n = v["P"], v["S"], int(round(v["N"])), v["n"]
    d = v["d"] if v["dsrc"] == "Given d" else 1 - (S / P) ** (1.0 / N)
    sl = (P - S) / N
    bvs = P - n * sl
    bvd = P * (1 - d) ** n
    rows = []
    for t in range(0, N + 1):
        if t == 0:
            rows.append(["0", "", "", "%.2f" % P, "", "", "%.2f" % P])
        else:
            bd = P * (1 - d) ** t
            rows.append([str(t), "%.2f" % sl, "%.2f" % (t * sl), "%.2f" % (P - t * sl),
                         "%.2f" % (P * (1 - d) ** (t - 1) * d), "%.2f" % (P - bd), "%.2f" % bd])
    return [O("Declining-balance rate used, d", "%.6f" % d), H("Straight-line (SLD)"),
            O("Charge per year  (P-S)/N", money(sl)), K("Book value at end of year n", money(bvs)),
            O("Accumulated depreciation, year n", money(n * sl)), H("Declining-balance (DBD)"),
            O("Charge in year n  BV(n-1) x d", money(P * (1 - d) ** (n - 1) * d)),
            K("Book value at end of year n  P(1-d)^n", money(bvd)),
            K("Charge in the NEXT year (n+1)  BV(n) x d", money(bvd * d)),
            O("Accumulated depreciation, year n", money(P - bvd))], \
        (["Year", "SLD charge", "SLD accum", "SLD BV", "DBD charge", "DBD accum", "DBD BV"], rows)

reg("Other", "Depreciation (SLD and DBD)", "Book value, charge, accumulated, full schedule",
    [Field("P", "Purchase price, P ($)", "250000"), Field("S", "Salvage value, S ($)", "10000"),
     Field("N", "Useful life, N (years)", "6"),
     Field("dsrc", "Declining-balance rate d", opts=["From salvage value", "Given d"], kind="choice"),
     Field("d", "Given d (%) (if 'Given d')", "20", "pct"), Field("n", "Year n of interest", "4")],
    c_dep,
    "SLD: D = (P-S)/N     BV(n) = P - n(P-S)/N          DBD: BV(n) = P(1-d)^n     D(n) = BV(n-1) d\n"
    "d from salvage:  d = 1 - (S/P)^(1/N)",
    "Slide checks: P=14,000, S=3,000, N=7 -> SLD BV(1)=12,429, BV(4)=7,714 | d=20% (given): BV(1)=11,200, BV(4)=5,734, BV(7)=2,936.",
    active=a_dep, kw="book value sherbrooke")


def c_dep2(v):
    p, y, cv, h = v["p"], v["y"], v["cv"], v["h"]
    d = 1 - (cv / p) ** (1 / y)
    return [O("Estimated rate  d = 1 - (current/price)^(1/years)", "%.6f" % d), K("Projected book value at the horizon", money(p * (1 - d) ** h))], None

reg("Other", "Depreciation: Estimate d", "Find d from an observed value, then project (smokehouse)",
    [Field("p", "Original purchase price ($)", "245000"), Field("y", "Years since purchase", "3"),
     Field("cv", "Current value ($)", "180000"), Field("h", "Project value this many years after purchase", "20")],
    c_dep2, "d = 1 - (BV/P)^(1/n)        BV(h) = P(1-d)^h", "Slide check: d = 0.097663, value after 20 years = $31,372.")


# ---------- Varying rates ----------
def c_vary(v):
    rates, dep = v["rates"], v["dep"]
    n = len(rates)
    dep = dep + [0.0] * (n + 1 - len(dep))
    bal = dep[0]
    rows = [["0", "", "%.2f" % dep[0], "%.2f" % bal]]
    for t in range(1, n + 1):
        bal = bal * (1 + rates[t - 1]) + dep[t]
        rows.append([str(t), "%.4f%%" % (rates[t - 1] * 100), "%.2f" % dep[t], "%.2f" % bal])
    return [K("Balance at end of period %d" % n, money(bal)),
            N("Balance(t) = Balance(t-1) x (1 + rate of period t) + deposit(t).  Use negative numbers for withdrawals.")], \
        (["t", "Rate", "Deposit", "Balance"], rows)

reg("Other", "Varying Interest Rates", "Future value when the rate changes from period to period",
    [Field("rates", "Rate for periods 1,2,3... (% list)", "5, 6, 6, 4, 4", "plist", hint="One rate per period"),
     Field("dep", "Deposits at t=0,1,2,... (list)", "300, 0, 500, 0, 400", "list", hint="Missing entries count as 0")],
    c_vary, "Balance(t) = Balance(t-1)(1 + i_t) + deposit(t)",
    "The default numbers are PLACEHOLDERS (the slide example is an image) - type your own.", kw="different rates")


# ---------- Amanda Q2 ----------
def c_amanda(v):
    r, m, A1, G, Nq, g, Nw = v["r"], v["m"], v["A1"], v["G"], v["Nq"], v["g"], int(round(v["Nw"]))
    iq = r / m
    ie = (1 + iq) ** m - 1
    if TBL[0]:
        ie = round(ie, 6)      # TABLE mode: i_e is written down as 6.1364% (4 decimals of a percent) before it is used, like on paper
    At = A1 + G * AG(iq, Nq)
    F = At * FA(iq, Nq)
    X = F / PAg(ie, g, Nw)
    rows = []
    for k in range(1, Nw + 1):
        w = X * (1 + g) ** (k - 1)
        rows.append(["Year %g" % (Nq / m + k), "%.2f" % w, "%.2f" % (w / (1 + ie) ** k)])
    return [H("Part 1: amount accumulated right after the last deposit"),
            O("Rate per deposit period  i_q = r/m", pc(iq, 4)), O("A_total = A' + G(A/G,i_q,N)", money(At)),
            K("Accumulated amount  F = A_total (F/A,i_q,N)", money(F)),
            O("Last deposit  A' + (N-1)G", money(A1 + (Nq - 1) * G)),
            H("Part 2: first annual withdrawal X"),
            O("Effective annual rate  i_e = (1+i_q)^m - 1", pc(ie, 4)),
            O("(P/A, g, i_e, N)", "%.5f" % PAg(ie, g, Nw)),
            K("First withdrawal  X = F / (P/A,g,i_e,N)", money(X)),
            O("Last withdrawal  X(1+g)^(N-1)", money(X * (1 + g) ** (Nw - 1)))], \
        (["Withdrawal", "Amount", "PW at end of deposits"], rows)

reg("Other", "Quarterly Gradient -> Annual Withdrawals", "Quiz 5 Q2 (Amanda): deposits with G, then growing withdrawals",
    [Field("r", "Nominal annual rate, r (%)", "6", "pct"), Field("m", "Compounding / deposit periods per year", "4"),
     Field("A1", "First deposit, A' ($)", "12000"), Field("G", "Gradient per deposit, G ($)", "600"),
     Field("Nq", "Number of deposits", "60"), Field("g", "Annual growth of withdrawals, g (%)", "2", "pct"),
     Field("Nw", "Number of annual withdrawals", "15")],
    c_amanda,
    "i_q = r/m   A_total = A' + G(A/G,i_q,N)   F = A_total(F/A,i_q,N)\n"
    "i_e = (1+i_q)^m - 1   F = X (P/A,g,i_e,Nw)  ->  X = F / (P/A,g,i_e,Nw)",
    "Defaults = Amanda: F = 2,603,162 and X = 239,737 (exact).  TABLES mode rounds i_e to 6.1364% like the answer key: F = 2,603,173.80, X = 239,739.23.", kw="amanda quiz 5 q2")


# ---------- Interest table ----------
def c_table(v):
    i, nmax = v["i"], min(int(v["Nmax"]), 600)
    rows = [[str(n), "%.5f" % FP(i, n), "%.5f" % PF(i, n), "%.5f" % AF(i, n), "%.5f" % FA(i, n),
             "%.5f" % AP(i, n), "%.5f" % PA(i, n), "%.5f" % AG(i, n)] for n in range(1, nmax + 1)]
    return [N("Appendix A style table for i = %s. Scroll with the mouse wheel." % pc(i, 4))], \
        (["N", "(F/P)", "(P/F)", "(A/F)", "(F/A)", "(A/P)", "(P/A)", "(A/G)"], rows)

reg("Other", "Interest Table (any rate)", "Appendix A table for any rate you type, N = 1..max",
    [Field("i", "Interest rate per period, i (%)", "5", "pct", hint="Any rate works, e.g. 0.492 or 4.67"),
     Field("Nmax", "Largest N to show", "40")],
    c_table, "Columns: (F/P) (P/F) (A/F) (F/A) (A/P) (P/A) (A/G)", kw="appendix lookup")


# ---------- Cheat sheet ----------
def c_cheat(v):
    L = [
        H("Factor formulas"),
        O("(F/P,i,N)", "(1+i)^N"), O("(P/F,i,N)", "1/(1+i)^N"), O("(A/F,i,N)", "i/((1+i)^N - 1)"),
        O("(F/A,i,N)", "((1+i)^N - 1)/i"), O("(A/P,i,N)", "i(1+i)^N/((1+i)^N - 1)"),
        O("(P/A,i,N)", "((1+i)^N - 1)/(i(1+i)^N)"), O("(A/G,i,N)", "1/i - N/((1+i)^N - 1)"),
        O("i° and (P/A,g,i,N)", "(1+i)/(1+g)-1 ;  (P/A,i°,N)/(1+g)"),
        O("Capitalized value", "P = A/i"), O("Capital recovery", "A = (P-S)(A/P,i,N) + S i"),
        O("Effective rate", "(1+r/m)^m - 1   |   e^r - 1"),
        H("Timing rules that cost marks"),
        N("1. Annuity: first payment at the END of period 1. A payment at t=0 is not part of the series. For a series that "
          "starts later, use (P/A,i,n) then discount (s-1) periods."),
        N("2. Arithmetic gradient: the textbook gradient is 0 at t=1 and G at t=2. For A' +/- G convert first: "
          "A_total = A' +/- G(A/G,i,N), then use A_total as an ordinary annuity."),
        N("3. Convert at the START of the series (one period before the first flow), then move to the time you need."),
        N("4. Geometric gradient: if g = i use P = N A/(1+g). If g > i, i° is negative - formula only, not in the tables."),
        N("5. Quarterly deposits with annual withdrawals: i_q = r/4 for deposits, but the EFFECTIVE annual rate "
          "(1+i_q)^4 - 1 for annual flows."),
        N("6. Bonds: coupon uses the stated coupon rate; discounting uses the market rate. Check whether the first coupon "
          "is NOW (t=0) or at the end of period 1."),
        N("7. 'How many years' answers: round UP to whole periods, but remember the last payment is smaller."),
        N("8. Table factors are rounded to 4-5 digits, so answers can differ from this program by a few cents/dollars. "
          "Report to the precision your prof asks for."),
    ]
    return L, None

reg("Other", "Formula Cheat Sheet", "All formulas and the timing rules that cost marks", [], c_cheat, "", kw="help formulas rules")


# ---------- DBD rate matching SLD ----------
def c_dbmatch(v):
    P, S, N_, n = v["P"], v["S"], v["N"], v["n"]
    if P <= 0 or N_ <= 0 or n <= 0:
        raise InputError("Cost, life and the year must all be above 0.")
    sl = (P - S) / N_
    bv = P - n * sl
    if bv <= 0:
        raise InputError("The straight-line book value is zero or negative, so no declining-balance rate can match it.")
    d = 1 - (bv / P) ** (1.0 / n)
    return [O("SLD charge per year  (P - S)/N", money(sl)),
            K("SLD book value at end of year n   P - n(P-S)/N", money(bv)),
            K("DBD rate with the same book value   d = 1 - (BV/P)^(1/n)", pc(d, 4)),
            O("d as a decimal", "%.6f" % d), O("Check: P(1-d)^n", money(P * (1 - d) ** n))], None

reg("Other", "DBD Rate that Matches SLD", "Book value by straight-line, then the declining-balance rate that gives the same book value",
    [Field("P", "Purchase price, P ($)", "600000"), Field("S", "Salvage value, S ($)", "100000"),
     Field("N", "Useful life, N (years)", "10"), Field("n", "Year n where the book values match", "6")],
    c_dbmatch, "SLD: BV(n) = P - n(P-S)/N          DBD: BV(n) = P(1-d)^n  ->  d = 1 - (BV(n)/P)^(1/n)",
    "Check (Quiz 2 Q1): 600,000 / 100,000 / 10 yrs / year 6 -> BV 300,000 and d = 10.9101%.", notable=True, kw="windsor tool press")


# ---------- account with several kinds of flows ----------
def c_account(v):
    r, m, n, P0, A, B, k, F1, G = (v["r"], v["m"], int(round(v["N"])), v["P0"], v["A"], v["B"],
                                   int(round(v["k"])), v["F1"], v["G"])
    if m <= 0 or n < 1 or k < 1 or n % k:
        raise InputError("N must be a whole multiple of k (extra deposits every k periods, the last one at time N).")
    i = r / m
    fa = FA(i, n)
    p0 = P0 * FP(i, n)
    a_ = A * fa
    aeq = B * AF(i, k)
    b_ = aeq * fa
    f_ = F1 * fa
    ag = AG(i, n)
    g_ = G * ag * fa
    return [O("Rate per period  i = r/m", pc(i, 5)), O("(F/A, i, N)", fac(fa)),
            H("Money going in"),
            O("Starting balance  P(F/P,i,N)", money(p0)), O("Regular deposits  A(F/A,i,N)", money(a_)),
            O("Extra deposit paid every k periods as an equal amount  B(A/F,i,k)", money(aeq)),
            O("Extra deposits  B(A/F,i,k)(F/A,i,N)", money(b_)),
            H("Money going out (fees)"),
            O("Fee of the first period  F1 (F/A,i,N)", money(f_)),
            O("(A/G, i, N)", fac(ag)), O("Fee increase  G(A/G,i,N)(F/A,i,N)", money(g_)),
            H("Balance"), K("Balance at the end of period N", money(p0 + a_ + b_ - f_ - g_))], None

reg("Other", "Account: Deposits, Extras and Fees", "Start balance + monthly deposits + extra deposit every k months - growing monthly fee",
    [Field("r", "Nominal annual rate, r (%)", "6", "pct"), Field("m", "Compounding periods per year, m", "12"),
     Field("N", "Number of periods in total, N", "60"), Field("P0", "Starting balance at t=0 ($)", "3000"),
     Field("A", "Regular deposit every period ($)", "200"),
     Field("B", "Extra deposit amount ($)", "3000"), Field("k", "Extra deposit every k periods (last at N)", "6"),
     Field("F1", "Fee in period 1 ($)", "10"), Field("G", "Fee goes up by G each period ($)", "1")],
    c_account,
    "F = P(F/P,i,N) + A(F/A,i,N) + B(A/F,i,k)(F/A,i,N) - F1(F/A,i,N) - G(A/G,i,N)(F/A,i,N)\n"
    "B every k periods = B(A/F,i,k) every period.   Fee F1, F1+G, F1+2G ... = F1 + G(A/G,i,N)  as an equal yearly amount.",
    "Check (Tutorial 5 #5): defaults -> $49,800.34 (checked month by month; $49,801.45 with tables).", kw="kobe monthly management fee gradient")
