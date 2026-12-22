from engine.finance import AG, FA, FP, FPz, I0, PA, PAg, PFz
from engine.formatting import fac, money, num, pc
from engine.model import Field, H, InputError, K, O, reg


# ---------- Gradients ----------
def c_arith(v):
    i, n, A1, G, d, k, T, C0 = v["i"], v["N"], v["A1"], v["G"], v["dir"], v["k"], v["T"], v["C0"]
    sgn = 1 if d == "Increasing" else -1
    ag = AG(i, n)
    At = A1 + sgn * G * ag
    at_k = At * PA(i, n)
    pw = at_k * PFz(i, k)
    vT = pw * FPz(i, T)
    outs = [O("(A/G, i, N)", fac(ag)), O("G x (A/G, i, N)", money(G * ag)),
            K("Equivalent uniform series  A_total", money(At)),
            O("Value at t = k  (one period before 1st flow)", money(at_k)),
            K("Present worth at t = 0  (series only)", money(pw)),
            O("Future worth at t = k+N  (last flow)", money(At * FA(i, n))),
            O("Value of series at time T", money(vT)),
            K("Value at T including the t=0 flow", money(vT + C0 * FPz(i, T))),
            O("Present worth at t=0 including t=0 flow", money(pw + C0))]
    if abs(v["div"] - 1) > 1e-12 and v["div"] != 0:
        outs.append(K("Present worth per share / ticket  (PW / %s)" % num(v["div"], 0), money((pw + C0) / v["div"])))
    return outs, None

reg("Gradients", "Arithmetic Gradient  A' +/- G", "A_total, PW, FW, value at time T (2023 midterm style)",
    [Field("i", "Interest rate per period, i (%)", "3", "pct"),
     Field("N", "Number of flows in the series, N", "16", hint="Count every flow in the series, including the first"),
     Field("A1", "First flow of the series, A' ($)", "10000"), Field("G", "Gradient, G ($) (positive)", "500"),
     Field("dir", "Direction", opts=["Decreasing", "Increasing"], kind="choice"),
     Field("k", "Delay k (first flow at t = k+1)", "1", hint="Series from t=1 -> k=0; from t=2 -> k=1; from t=3 -> k=2"),
     Field("T", "Time T for equivalent value", "20", hint="T = 0 gives present worth"),
     Field("C0", "Extra flow at t=0 ($) (cost negative)", "-8000"),
     Field("div", "Divide PW by (tickets, shares...) (1 = skip)", "1")],
    c_arith,
    "A_total = A' + G(A/G,i,N)  (increasing)   or   A' - G(A/G,i,N)  (decreasing)\n"
    "P(t=k) = A_total (P/A,i,N)     P0 = P(t=k)(P/F,i,k)     F = A_total (F/A,i,N)\n"
    "Pure textbook gradient (0, G, 2G...): set A' = 0, Increasing, k = 0.",
    "Slide checks: default = 2023 midterm -> A_total 6,562.9, F20 = 130,102.7 (slide rounds factors; exact 130,105). "
    "Truck: 12%, N=5, A'=1000, G=250, Incr., k=0, T=0, C0=0 -> PW 5,204.07. "
    "Declining: 10%, N=5, A'=1200, G=200 -> A_total 837.98.",
    kw="linear gradient ag")


def c_arith_solve(v):
    i, n, G, d, k, PW = v["i"], v["N"], v["G"], v["dir"], v["k"], v["PW"]
    sgn = 1 if d == "Increasing" else -1
    ag = AG(i, n)
    At = PW / (PA(i, n) * (1 + i) ** (-k))
    return [O("(A/G, i, N)", fac(ag)), O("A_total needed", money(At)),
            K("First flow  A' needed", money(At - sgn * G * ag))], None

reg("Gradients", "Arithmetic: Solve for A'", "Given the present worth, find the first cash flow (Q9 2024)",
    [Field("i", "Interest rate per period, i (%)", "6", "pct"), Field("N", "Number of flows, N", "12"),
     Field("G", "Gradient, G ($) (positive)", "5000"),
     Field("dir", "Direction", opts=["Decreasing", "Increasing"], kind="choice"),
     Field("k", "Delay k (first flow at t = k+1)", "2"),
     Field("PW", "Target present worth at t=0 ($)", "715890.3")],
    c_arith_solve, "A_total = PW / [(P/A,i,N)(P/F,i,k)]      A' = A_total -/+ G(A/G,i,N)",
    "Slide check (Q9 2024): defaults -> A' = 120,000.")


def c_geo(v):
    i, g, n, A, k, T = v["i"], v["g"], v["N"], v["A"], v["k"], v["T"]
    f = PAg(i, g, n)
    at_k = A * f
    pw = at_k * (1 + i) ** (-k)
    return [O("Growth-adjusted rate  i° = (1+i)/(1+g) - 1", pc(i0 := I0(i, g), 5)),
            O("(P/A, g, i, N)", "%.5f" % f),
            O("Value at t = k  (one period before 1st flow)", money(at_k)),
            K("Present worth at t = 0", money(pw)),
            K("Future worth at t = k+N (last flow)", money(at_k * (1 + i) ** n)),
            O("Equivalent value at time T", money(pw * (1 + i) ** T)),
            O("Last cash flow  A(1+g)^(N-1)", money(A * (1 + g) ** (n - 1)))], None

reg("Gradients", "Geometric Gradient  A, A(1+g)...", "Growing/shrinking series: PW, FW, value at T",
    [Field("i", "Interest rate per period, i (%)", "1.5", "pct"), Field("g", "Growth rate per period, g (%)", "0.25", "pct"),
     Field("N", "Number of flows, N", "24"), Field("A", "First cash flow, A ($)", "8000"),
     Field("k", "Delay k (first flow at t = k+1)", "0"), Field("T", "Time T for equivalent value", "24")],
    c_geo,
    "i° = (1+i)/(1+g) - 1      (P/A,g,i,N) = (P/A,i°,N)/(1+g)      P = A (P/A,g,i,N)\n"
    "If g = i then i° = 0 and P = N A/(1+g).   g > i gives a NEGATIVE i° - use the formula, not a table.",
    "Slide checks: Tru-Test (defaults) -> PW 164,580 (slide rounds i° to 1.25%; exact 164,643). "
    "A=54,600, g=7%, i=12%, N=5 -> 222,937. A=380, g=8%, i=5%, N=4 -> 1,511. "
    "A=5500, g=3%, i=12%, N=30, k=0, T=30 -> FW 1,682,235. "
    "Reginald: A=10,000, g=10%, i=20%, N=10, k=0, T=10 -> 359,801 (g=20%, i=10% -> 359,790).",
    kw="growth inflation reginald")


def a_geosolve(v):
    return {"F": {"F"}, "P": {"P"}}[v["mode"][0]] | {"i", "g", "N", "k"}

def c_geosolve(v):
    i, g, n, k = v["i"], v["g"], v["N"], v["k"]
    f = PAg(i, g, n)
    if v["mode"][0] == "F":
        A = v["F"] / (f * (1 + i) ** n)
    else:
        A = v["P"] * (1 + i) ** k / f
    return [O("(P/A, g, i, N)", "%.5f" % f), K("First cash flow  A needed", money(A))], None

reg("Gradients", "Geometric: Solve for First Deposit", "Given a future (or present) target, find A",
    [Field("mode", "Target is", opts=["F (future worth at end)", "P (present worth at t=0)"], kind="choice"),
     Field("F", "Target future worth, F ($)", "1000000"), Field("P", "Target present worth, P ($)", "164580"),
     Field("i", "Interest rate per period, i (%)", "8", "pct"), Field("g", "Growth rate per period, g (%)", "6", "pct"),
     Field("N", "Number of deposits, N", "20"), Field("k", "Delay k (first flow at t = k+1)", "0")],
    c_geosolve, "F = A (P/A,g,i,N)(F/P,i,N)  ->  A = F / [(P/A,g,i,N)(F/P,i,N)]        P0 = A (P/A,g,i,N)(P/F,i,k)",
    "Slide check (retirement): F=1,000,000, i=8%, g=6%, N=20 -> A = 13,757.", active=a_geosolve, kw="retirement")


def c_salgrow(v):
    sal, sp, g, r, m, N_ = v["sal"], v["sp"], v["g"], v["r"], int(round(v["m"])), int(round(v["N"]))
    X, xs, xm = v["X"], v["xs"], v["xm"]
    if m < 1 or N_ < 1:
        raise InputError("Deposits per year and years must be at least 1.")
    iq = r / m
    ie = (1 + iq) ** m - 1
    dep = sal / m * sp
    y1 = dep * FA(iq, m)
    f = PAg(ie, g, N_)
    P0 = y1 * f
    Fs = P0 * FP(ie, N_)
    xd = X * xs
    Fx = xd * FA(ie, N_) * (1 + iq) ** (m - xm)
    return [H("Salary savings (geometric gradient from year to year)"),
            O("Deposit each period in year 1", money(dep)),
            O("Rate per deposit period  r/m", pc(iq, 4)),
            O("Year 1 deposits accumulated at end of year 1  A(F/A,i,m)", money(y1)),
            O("Effective annual rate  i_e = (1+r/m)^m - 1", pc(ie, 4)),
            O("(P/A, g, i_e, N)", "%.5f" % f),
            O("Present worth of the yearly totals", money(P0)),
            K("Salary savings at end of year N", money(Fs)),
            H("Yearly gift (annuity every year)"),
            O("Amount saved from each gift", money(xd)),
            K("Gift savings at end of year N", money(Fx)),
            H("Total"), K("Total saved at the end of year N", money(Fs + Fx))], None

reg("Gradients", "Monthly Savings + Yearly Raise + Yearly Gift", "Example A: monthly deposits, salary rises g% a year, plus a yearly gift",
    [Field("sal", "Take-home pay in year 1 ($ per year)", "66000"), Field("sp", "Portion of salary saved (%)", "10", "pct"),
     Field("g", "Yearly raise, g (%)", "3", "pct"), Field("r", "Nominal annual rate, r (%)", "12", "pct"),
     Field("m", "Deposits and compounding per year, m", "12"), Field("N", "Number of years, N", "5"),
     Field("X", "Yearly gift ($)", "2000"), Field("xs", "Portion of the gift saved (%)", "50", "pct"),
     Field("xm", "Gift arrives at the end of month", "6", hint="June = 6")],
    c_salgrow,
    "A1 = deposit(F/A,i,m)    i_e = (1+i)^m - 1    P0 = A1(P/A,g,i_e,N)    F = P0(F/P,i_e,N)\n"
    "Gift: F = X(F/A,i_e,N)(1+i)^(m - month)",
    "Slide check (Example A): defaults -> salary 47,361 + gifts 6,836 = 54,197.", kw="example a salary raise birthday gift retirement")
