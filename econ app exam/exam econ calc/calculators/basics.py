import math
from engine.diagram import CFDiagram
from engine.finance import AF, AG, AP, FA, FP, FPz, I0, PA, PAg, PF, PFz, irr, mv
from engine.formatting import fac, money, num, pc
from engine.model import Field, H, InputError, K, N, O, reg


# ---------- Factors ----------
def c_factors(v):
    i, n, g = v["i"], v["N"], v["g"]
    z = I0(i, g)
    return [
        H("Single payment"),
        O("Compound Amount  (F/P, i, N)", fac(FP(i, n))),
        O("Present Worth  (P/F, i, N)", fac(PF(i, n))),
        H("Annuity"),
        O("Sinking Fund  (A/F, i, N)", fac(AF(i, n))),
        O("Uniform Series Compound Amount  (F/A, i, N)", fac(FA(i, n))),
        O("Capital Recovery  (A/P, i, N)", fac(AP(i, n))),
        O("Series Present Worth  (P/A, i, N)", fac(PA(i, n))),
        H("Arithmetic gradient"),
        O("Gradient to Annuity  (A/G, i, N)", fac(AG(i, n))),
        O("Gradient to Present  (P/G) = (A/G)(P/A)", fac(AG(i, n) * PA(i, n))),
        O("Gradient to Future  (F/G) = (A/G)(F/A)", fac(AG(i, n) * FA(i, n))),
        H("Geometric gradient (uses g)"),
        O("Growth-adjusted rate  i° = (1+i)/(1+g) - 1", pc(z, 5)),
        O("Geometric to Present  (P/A, g, i, N)", fac(PAg(i, g, n))),
        N("Textbook check (i = 8%, N = 10):  F/P = 2.1589, P/A = 6.7101, A/G = 3.8713."),
    ], None

reg("Basics", "Interest Factors", "Every factor for ANY i and N (replaces the tables)",
    [Field("i", "Interest rate per period, i (%)", "8", "pct"),
     Field("N", "Number of periods, N", "10"),
     Field("g", "Growth rate g (%) (geometric only)", "3", "pct")],
    c_factors,
    "(F/P)=(1+i)^N   (P/F)=1/(1+i)^N   (A/F)=i/((1+i)^N-1)   (F/A)=((1+i)^N-1)/i\n"
    "(A/P)=i(1+i)^N/((1+i)^N-1)   (P/A)=((1+i)^N-1)/(i(1+i)^N)   (A/G)=1/i-N/((1+i)^N-1)\n"
    "i°=(1+i)/(1+g)-1   (P/A,g,i,N)=(P/A,i°,N)/(1+g)",
    kw="table factor fp pf af fa ap pa ag")


# ---------- Single payment ----------
def a_single(v):
    return {"F": {"P", "i", "N"}, "P": {"F", "i", "N"}, "i": {"P", "F", "N"}, "N": {"P", "F", "i"}}[v["solve"][0]]

def c_single(v):
    s = v["solve"][0]
    P, F, i, n = v["P"], v["F"], v["i"], v["N"]
    if s == "F":
        r = P * FP(i, n)
        return [K("Future amount  F = P(1+i)^N", money(r)), O("(F/P, i, N)", fac(FP(i, n))),
                O("Interest earned  F - P", money(r - P))], None
    if s == "P":
        r = F * PF(i, n)
        return [K("Present amount  P = F/(1+i)^N", money(r)), O("(P/F, i, N)", fac(PF(i, n)))], None
    if s == "i":
        r = (F / P) ** (1.0 / n) - 1
        return [K("Interest rate per period  i = (F/P)^(1/N) - 1", pc(r))], None
    ex = math.log(F / P) / math.log(1 + i)
    return [K("Number of periods  N = ln(F/P)/ln(1+i)", num(ex)),
            O("Whole periods needed (round up)", "%d" % math.ceil(ex - 1e-12))], None

reg("Basics", "Single Payment: F, P, i or N", "One cash flow now and one later; solve for any one",
    [Field("solve", "Solve for", opts=["F (future)", "P (present)", "i (rate)", "N (periods)"], kind="choice"),
     Field("P", "Present amount, P ($)", "2000"), Field("F", "Future amount, F ($)", "4287.18"),
     Field("i", "Interest rate per period, i (%)", "10", "pct"), Field("N", "Number of periods, N", "8")],
    c_single,
    "F = P(1+i)^N     P = F/(1+i)^N     i = (F/P)^(1/N) - 1     N = ln(F/P) / ln(1+i)",
    "Slide checks: P=2000, 10%, N=8 -> F=4,287.18 | F=100,000 at 8%, N=10 -> P=46,319 | P=10, F=20, N=5 -> i=14.87% | "
    "P=6000, F=12000, 20% -> N=3.80 years.",
    active=a_single, kw="compound discount lump sum")


def c_simple(v):
    P, i, n = v["P"], v["i"], v["N"]
    s, c = P * (1 + i * n), P * (1 + i) ** n
    return [K("Simple interest   F = P(1 + iN)", money(s)), K("Compound interest   F = P(1+i)^N", money(c)),
            O("Difference", money(c - s))], None

reg("Basics", "Simple vs Compound Interest", "Compare the two for the same P, i and N",
    [Field("P", "Principal, P ($)", "100"), Field("i", "Interest rate per period, i (%)", "10", "pct"),
     Field("N", "Number of periods, N", "3")],
    c_simple, "Simple: F = P(1 + iN)      Compound: F = P(1+i)^N",
    "Slide check: $100, 10%, 3 years -> simple $130.00, compound $133.10.")


# ---------- Annuity ----------
def a_annuity(v):
    return {"F": {"A", "i", "N"}, "P": {"A", "i", "N"}, "AF": {"F", "i", "N"}, "AP": {"P", "i", "N"}}[
        {"F given A": "F", "P given A": "P", "A given F": "AF", "A given P": "AP"}[v["solve"]]]

def c_annuity(v):
    s = v["solve"]
    A, F, P, i, n = v["A"], v["F"], v["P"], v["i"], v["N"]
    if s == "F given A":
        return [K("Future worth at end of N   F = A(F/A,i,N)", money(A * FA(i, n))),
                O("Present worth at t=0   P = A(P/A,i,N)", money(A * PA(i, n))),
                O("(F/A, i, N)", fac(FA(i, n))), O("(P/A, i, N)", fac(PA(i, n)))], None
    if s == "P given A":
        return [K("Present worth at t=0   P = A(P/A,i,N)", money(A * PA(i, n))),
                O("Future worth at end of N   F = A(F/A,i,N)", money(A * FA(i, n))),
                O("(P/A, i, N)", fac(PA(i, n)))], None
    if s == "A given F":
        return [K("Payment each period   A = F(A/F,i,N)", money(F * AF(i, n))), O("(A/F, i, N)", fac(AF(i, n)))], None
    return [K("Payment each period   A = P(A/P,i,N)", money(P * AP(i, n))), O("(A/P, i, N)", fac(AP(i, n)))], None

reg("Basics", "Annuity: A, F or P", "Equal payments at the END of each period (first at t=1)",
    [Field("solve", "Solve for", opts=["F given A", "P given A", "A given F", "A given P"], kind="choice"),
     Field("A", "Payment each period, A ($)", "3000"), Field("F", "Future amount, F ($)", "50000"),
     Field("P", "Present amount, P ($)", "250000"),
     Field("i", "Interest rate per period, i (%)", "7", "pct"), Field("N", "Number of payments, N", "10")],
    c_annuity,
    "F = A(F/A,i,N)     P = A(P/A,i,N)     A = F(A/F,i,N)     A = P(A/P,i,N)\n"
    "First payment is at the END of period 1. A payment at t=0 is NOT part of the annuity.",
    "Slide checks: A=3000, 7%, N=10 -> F=41,449 | F=50,000, 10%, N=5 -> A=8,189.87 | P=250,000, 8%, N=6 -> A=54,079 "
    "(slide 54,080 uses rounded table).",
    active=a_annuity, kw="loan payment sinking fund capital recovery")


def c_nonstd(v):
    A, i, s, e, T = v["A"], v["i"], v["s"], v["e"], v["T"]
    n = e - s + 1
    at = A * PA(i, n)
    pw0 = at * (1 + i) ** (-(s - 1))
    return [O("Number of payments  n = e - s + 1", "%g" % n),
            O("Value at t = s-1   A(P/A,i,n)", money(at)),
            K("Present worth at t = 0", money(pw0)),
            K("Equivalent value at time T", money(pw0 * (1 + i) ** T)),
            O("Future worth at t = e (last payment)   A(F/A,i,n)", money(A * FA(i, n)))], None

reg("Basics", "Annuity Not Starting at t=1", "Payments from period s to period e; value at any time",
    [Field("A", "Payment each period, A ($)", "1500"), Field("i", "Interest rate per period, i (%)", "5", "pct"),
     Field("s", "First payment at period, s", "7"), Field("e", "Last payment at period, e", "10"),
     Field("T", "Time T for equivalent value", "0", hint="T = 0 gives present worth")],
    c_nonstd,
    "P(s-1) = A(P/A,i,n)  then  P0 = P(s-1) (P/F,i,s-1)   ->  move to any time T with (F/P,i,T)",
    "Slide check: A=1500 for t=7..10 at 5% -> PW = 3,969.14 (add 1000 for t=1..6 -> total 9,044.84).",
    kw="delayed deferred")


def c_uneven(v):
    i, T, cf = v["i"], v["T"], v["cf"]
    if not cf:
        raise ValueError
    n = len(cf) - 1
    valT = sum(c * mv(i, T - t) for t, c in enumerate(cf))
    pw = sum(c * PFz(i, t) for t, c in enumerate(cf))
    r = irr(cf)
    outs = [K("Equivalent value at time T", money(valT)), K("Present worth at t = 0", money(pw)),
            O("Future worth at t = %d (last flow)" % n, money(pw * FPz(i, n))),
            O("Equivalent uniform amount over t=1..%d" % n, money(pw * AP(i, n)) if n > 0 else "n/a"),
            O("IRR of this stream (PW = 0)", pc(r) if r is not None else "none (needs + and - flows)")]
    rows = [[str(t), "%.2f" % c, "%.5f" % mv(i, T - t), "%.2f" % (c * mv(i, T - t))] for t, c in enumerate(cf)]
    return outs, (["t", "Cash flow", "(F/P or P/F) to T", "Value at T"], rows), CFDiagram(cf, mark=int(round(T)))

reg("Basics", "Uneven Cash Flows (any time)", "List the flow at t=0,1,2...; get value at any time T",
    [Field("i", "Interest rate per period, i (%)", "10", "pct"),
     Field("T", "Time T for equivalent value", "3"),
     Field("cf", "Cash flows at t=0,1,2,... (list)", "100, 80, 120, 150, 200, 100", "list",
           hint="Put 0 for periods with no flow. + = receipt, - = cost")],
    c_uneven, "V(T) = sum of CF(t) x (1+i)^(T-t)       (compounding forward if t < T, discounting if t > T)",
    "Slide check (Practice Problem 1): the default flows at 10%, T=3 -> $776.36. "
    "Module 4 'extreme MARR' example: -100000, 50000, 50000 at 5%, T=0 -> -7,029.", kw="equivalent irr")


def c_nsann(v):
    A, i, k, N_ = v["A"], v["i"], int(round(v["k"])), int(round(v["N"]))
    if k < 1 or N_ < k or N_ % k:
        raise InputError("N must be a whole multiple of k (a payment every k periods).")
    cnt = N_ // k
    rows, tot = [], 0.0
    for j in range(1, cnt + 1):
        t = j * k
        f = FP(i, N_ - t)
        tot += A * f
        rows.append([str(t), "%.2f" % A, fac(f), "%.2f" % (A * f)])
    ie = (1 + i) ** k - 1
    m2 = A * FA(ie, cnt)
    a3 = A * AF(i, k)
    m3 = a3 * FA(i, N_)
    pw = a3 * PA(i, N_)
    return [H("Future value at the end of period %d" % N_),
            K("Method 2: change the rate  F = A(F/A, i_e, N/k)", money(m2)),
            O("Method 1: add up each payment separately", money(tot)),
            K("Method 3: equivalent regular annuity", money(m3)),
            O("Effective rate per k periods  i_e = (1+i)^k - 1", pc(ie, 4)),
            O("Equivalent payment every period  A(A/F,i,k)", money(a3)),
            H("Present worth"),
            K("PW at t = 0  =  A(A/F,i,k)(P/A,i,N)", money(pw))], \
        (["t", "Payment", "(F/P,i,N-t)", "Value at N"], rows)

reg("Basics", "Non-Standard Annuity (every k periods)", "Payment every k periods but compounding every period: all 3 methods",
    [Field("A", "Payment, A ($)", "1000"), Field("i", "Interest rate per compounding period, i (%)", "4", "pct"),
     Field("k", "A payment every k periods, k", "4"), Field("N", "Total periods, N (multiple of k)", "20")],
    c_nsann,
    "M1: F = sum of A(F/P,i,N-t)      M2: i_e = (1+i)^k - 1,  F = A(F/A,i_e,N/k)\n"
    "M3: A_eq = A(A/F,i,k),  F = A_eq(F/A,i,N),  PW = A_eq(P/A,i,N)",
    "Slide checks: $1000 every 4 years for 20 years at 4% -> 7,013 (methods 1 and 2), 7,012 with table factors (method 3). "
    "Airport runway: 5,000,000 every 3 years, 60 years, 5% -> PW about 30,022,340.",
    kw="non standard nonstandard maintenance runway every fourth year periodic")


def c_daily(v):
    C, ppl, r, d, W = v["C"], v["ppl"], v["r"], int(round(v["d"])), int(round(v["W"]))
    if not 1 <= d <= 7 or W < 1:
        raise InputError("Deposit days per week must be 1 to 7, and weeks must be at least 1.")
    amt = C * ppl
    idv = r / 365.0
    iw = (1 + idv) ** 7 - 1
    wk = amt * (1 + idv) ** (8 - d) * FA(idv, d)
    F = wk * FA(iw, W)
    return [O("Contribution per day (all people)", money(amt)),
            O("Interest rate per day  r/365", pc(idv, 6)),
            O("Effective rate per week  (1 + r/365)^7 - 1", pc(iw, 5)),
            O("One week's deposits, valued at the end of that week", money(wk)),
            O("(F/A, i_week, W)", fac(FA(iw, W))),
            K("Total saved when withdrawn (start of week W+1)", money(F)),
            O("Total contributed (no interest)", money(amt * d * W))], None

reg("Basics", "Weekday Deposits, Daily Interest", "Deposit d days a week, interest every day (class-party savings)",
    [Field("C", "Deposit per person per day ($)", "0.25"), Field("ppl", "Number of people", "90"),
     Field("r", "Nominal annual rate, compounded daily (365), r (%)", "8", "pct"),
     Field("d", "Deposit days per week (Mon first, start of day)", "5"), Field("W", "Number of full weeks of deposits", "14")],
    c_daily,
    "Week value (Sunday evening) = C(1+r/365)^(8-d)(F/A,r/365,d)       i_week = (1+r/365)^7 - 1       F = week value (F/A,i_week,W)",
    "Slide check (EE class party): defaults -> about $1,592.56.", kw="class party weekly daily weekday")


# ---------- nominal rate: future / present value ----------
def a_nomfv(v):
    return {"F": {"P", "r", "m", "yrs"}, "P": {"F", "r", "m", "yrs"}}[v["solve"][0]]

def c_nomfv(v):
    P, F, r, m, yrs = v["P"], v["F"], v["r"], v["m"], v["yrs"]
    if m <= 0 or yrs < 0:
        raise InputError("Compounding periods per year must be above 0 and the time cannot be negative.")
    i, n = r / m, m * yrs
    ear = (1 + i) ** m - 1
    outs = [O("Nominal annual rate, r", pc(r, 4)), O("Rate per compounding period  i = r/m", pc(i, 5)),
            O("Number of periods  N = m x years", "%g" % n)]
    if v["solve"][0] == "F":
        f = FP(i, n)
        outs += [O("(F/P, i, N)", "%.5f" % f), K("Future amount  F = P(F/P,i,N) = P(1+i)^N", money(P * f)),
                 O("Interest earned  F - P", money(P * f - P))]
    else:
        f = PF(i, n)
        outs += [O("(P/F, i, N)", "%.5f" % f), K("Present amount  P = F(P/F,i,N) = F/(1+i)^N", money(F * f))]
    outs += [H("Rates"), K("Nominal annual rate", pc(r, 4)), K("Effective annual rate  i_e = (1+r/m)^m - 1", pc(ear, 4))]
    return outs, None

reg("Basics", "Compound Interest with Nominal Rate", "F or P from a nominal rate, compounding frequency and years (also gives the EAR)",
    [Field("solve", "Solve for", opts=["F (future value)", "P (present value)"], kind="choice"),
     Field("P", "Present amount, P ($)", "100000"), Field("F", "Future amount, F ($)", "1000000"),
     Field("r", "Nominal annual rate, r (%)", "6", "pct"),
     Field("m", "Compounding periods per year, m", "4", hint="Monthly 12, quarterly 4, semi-annual 2, weekly 52, daily 365"),
     Field("yrs", "Time, in years", "5")],
    c_nomfv, "i = r/m      N = m x years      F = P(1+i)^N = P(F/P,i,N)      P = F/(1+i)^N = F(P/F,i,N)      i_e = (1+r/m)^m - 1",
    "Check: $100,000 at 6% compounded quarterly for 5 years -> F = 134,685.50, EAR 6.1364%.  "
    "TABLE mode needs i and N in the printed table (e.g. 1.5% x 20 quarters); otherwise the exact formula is used.",
    active=a_nomfv, kw="gic deposit accumulate discounting nominal effective")


# ---------- compare options by EAR ----------
def c_funds(v):
    rs, ms, P, yrs = v["rs"], v["ms"], v["P"], v["yrs"]
    if not rs or len(rs) != len(ms):
        raise InputError("Type one compounding number for every nominal rate (you have %d rates and %d m values)." % (len(rs), len(ms)))
    if any(m <= 0 for m in ms):
        raise InputError("Every compounding number m must be above 0.")
    ears = [(1 + r / m) ** m - 1 for r, m in zip(rs, ms)]
    hi = v["goal"].startswith("Highest")
    pick = max if hi else min
    best = pick(range(len(ears)), key=lambda k: ears[k])
    outs = [H("Effective annual rate (EAR) of each option")]
    for k, (r, m, e) in enumerate(zip(rs, ms, ears)):
        outs.append((K if k == best else O)("Option %d:  r = %s, m = %g" % (k + 1, pc(r, 3), m), pc(e, 3)))
    i, n = rs[best] / ms[best], ms[best] * yrs
    f = FP(i, n)
    outs += [H("Best option"),
             K("%s EAR  ->  Option %d" % ("Highest" if hi else "Lowest", best + 1), pc(ears[best], 3)),
             O("(F/P, i, N)   i = r/m = %s,  N = %g" % (pc(i, 5), n), "%.5f" % f),
             K("%s after %g years at the best option" % ("Value of the investment" if hi else "Amount owed", yrs), money(P * f))]
    rows = [[str(k + 1), pc(r, 3), "%g" % m, pc(r / m, 5), pc(e, 3), pc(e, 4), "<- best" if k == best else ""]
            for k, (r, m, e) in enumerate(zip(rs, ms, ears))]
    return outs, (["Option", "r", "m", "r/m", "EAR 3dp", "EAR 4dp", ""], rows)

reg("Basics", "Compare Nominal Rates (EAR)", "EAR of 2 or more offers (funds, banks) -> best one, then the value after N years",
    [Field("rs", "Nominal annual rates of the options (% list)", "8.5, 8.2, 8.7", "plist", wide=True),
     Field("ms", "Compounding periods per year for each (list)", "2, 365, 4", "list", wide=True,
           hint="Same order as the rates: semi-annual 2, quarterly 4, monthly 12, daily 365"),
     Field("goal", "Best option is the", opts=["Highest EAR (investing)", "Lowest EAR (borrowing)"], kind="choice"),
     Field("P", "Amount invested / borrowed, P ($)", "500000"), Field("yrs", "Years", "3")],
    c_funds, "EAR = (1 + r/m)^m - 1          value after N years = P(1 + r/m)^(m x N)",
    "Check: 8.5% semi-annual 8.681%, 8.2% daily 8.545%, 8.7% quarterly 8.988% (best); $500,000 for 3 years at the best one -> $647,300.23.",
    kw="ear funds banks loan compare best mutual")


# ---------- cash flow diagram ----------
def c_cfd(v):
    cf, upto = v["cf"], int(round(v["upto"]))
    if not cf:
        raise InputError("Enter the cash flows at t = 0, 1, 2, ...")
    rec = sum(c for c in cf if c > 0)
    pay = -sum(c for c in cf if c < 0)
    outs = [K("Net sum of the flows (no interest)", money(rec - pay)),
            O("Total received (up arrows)", money(rec)), O("Total paid (down arrows)", money(pay)),
            O("Periods drawn", "%d" % max(len(cf) - 1, upto)),
            N("Up arrow = you receive money, down arrow = you pay money. Copy the picture onto your answer sheet.")]
    rows = [[str(t), "Receive" if c > 0 else ("Pay" if c < 0 else "-"), "%.2f" % abs(c)] for t, c in enumerate(cf)]
    return outs, (["t", "Arrow", "Amount"], rows), CFDiagram(cf, upto=upto)

reg("Basics", "Cash Flow Diagram", "Draws the arrows for a list of receipts and payments (t = 0, 1, 2, ...)",
    [Field("cf", "Cash flows at t=0,1,2,... (list)", "1000, -4000, -4000, 5000, 5000, 5000, -6000", "list", wide=True,
           hint="Receive = positive, pay = negative, no flow = 0"),
     Field("upto", "Show the axis up to period (0 = auto)", "7")],
    c_cfd, "", "Check (Tutorial 1 #4): receive 1,000 at t=0, pay 4,000 at t=1 and 2, receive 5,000 at t=3, 4, 5, pay 6,000 at t=6.",
    notable=True, kw="draw diagram arrows prepare")


# ---------- equal deposits to reach a goal ----------
def c_goal(v):
    F, P0, i, n = v["F"], v["P0"], v["i"], v["N"]
    fp, af = FP(i, n), AF(i, n)
    grow = P0 * fp
    need = F - grow
    return [O("(F/P, i, N)", fac(fp)), O("Today's deposit grows to  P(F/P,i,N)", money(grow)),
            O("Still needed from the deposits  F - P(F/P,i,N)", money(need)), O("(A/F, i, N)", fac(af)),
            K("Equal deposit each period  A = [F - P(F/P,i,N)](A/F,i,N)", money(need * af)),
            O("Check by present worth  [F(P/F,i,N) - P](A/P,i,N)", money((F * PF(i, n) - P0) * AP(i, n)))], None

reg("Basics", "Equal Deposits to Reach a Goal", "Goal in N years, some money today, equal end-of-period deposits: find the deposit",
    [Field("F", "Goal amount, F ($)", "25000"), Field("P0", "Amount deposited today, P ($)", "10000"),
     Field("i", "Interest rate per period, i (%)", "3", "pct"), Field("N", "Number of equal deposits, N", "5")],
    c_goal, "A = [F - P(F/P,i,N)] (A/F,i,N)      (the first deposit is at the END of period 1; the last is at time N)",
    "Check (Tutorial 3 #1): $25,000 goal, $10,000 today, 3%, 5 years -> about $2,525 per year.", kw="savings trip fund")


# ---------- annuity segments ----------
def c_segments(v):
    i, amts, ss, es, Ts = v["i"], v["amts"], v["ss"], v["es"], v["Ts"]
    if not amts or not (len(amts) == len(ss) == len(es)):
        raise InputError("Type the same number of amounts, first periods and last periods (you have %d / %d / %d)."
                         % (len(amts), len(ss), len(es)))
    segs = []
    for A, s, e in zip(amts, ss, es):
        s, e = int(round(s)), int(round(e))
        if s < 1 or e < s:
            raise InputError("Each segment needs  1 <= first period <= last period.")
        segs.append((A, s, e))
    rows, pw0 = [], 0.0
    for idx, (A, s, e) in enumerate(segs):
        n = e - s + 1
        at = A * PA(i, n)
        p0 = at * PFz(i, s - 1)
        pw0 += p0
        rows.append([str(idx + 1), "%.2f" % A, str(s), str(e), str(n), "%.5f" % PA(i, n), "%.2f" % at, "%.2f" % p0])
    outs = [H("Present worth"), K("PW at t = 0 (all segments)", money(pw0))]
    if Ts:
        outs.append(H("Value at the times you asked for"))
    for T in Ts:
        T = int(round(T))
        tot = 0.0
        for A, s, e in segs:
            n = e - s + 1
            if T >= e:     # block is over: its value at its LAST payment, (F/A), then carried forward - the textbook / answer-key way
                tot += A * FA(i, n) * FPz(i, T - e)
            else:          # block not finished yet: its value one period before the first payment, (P/A), then moved to T
                tot += A * PA(i, n) * mv(i, T - (s - 1))
        outs.append(K("Net sum at time T = %d" % T, money(tot)))
    outs.append(N("Before / during a block: A(P/A,i,n) is its value ONE period before its first payment (time s-1); "
                  "it is moved to T with (F/P) or (P/F).  After a block has ended (T >= last payment): A(F/A,i,n)(F/P,i,T-e)."))
    return outs, (["Seg", "Amount", "From", "To", "n", "(P/A,i,n)", "Value at s-1", "PW at t=0"], rows)

reg("Basics", "Annuity Segments, Value at Time T", "Several level payment blocks (e.g. 50k for years 1-5, 70k for 6-10): PW and value at any time",
    [Field("i", "Interest rate per period, i (%)", "5", "pct"),
     Field("amts", "Payment of each block (list)", "10000, 20000", "list", wide=True),
     Field("ss", "First payment period of each block (list)", "6, 31", "list", wide=True),
     Field("es", "Last payment period of each block (list)", "20, 45", "list", wide=True),
     Field("Ts", "Times T where you want the value (list)", "2, 55", "list", wide=True, hint="T = 0 is the present worth")],
    c_segments, "Block value at s-1 = A(P/A,i,n),  n = last - first + 1      value at T = that x (F/P,i,T-(s-1))  or  (P/F,i,(s-1)-T)\n"
    "If T is at or after the block's last payment e:   A(F/A,i,n)(F/P,i,T-e)   (same number with exact equations; matches the key with tables)",
    "Checks: Tutorial 3 #2 -> 50,000 (yrs 1-5) + 70,000 (yrs 6-10) at 5% -> PW 453,931.91 (453,935.52 with tables).  "
    "Quiz 3 Q1 -> P2 = 142,623.28 with TABLES (142,619.08 exact); F55 = 1,893,298.30 with TABLES (matches the answer key; exact 1,893,261.01).", kw="deferred annuity two stage phonto net sum")


# ---------- net sum with varying rates ----------
def c_netsum(v):
    cf, rates, T = v["cf"], v["rates"], int(round(v["T"]))
    n = len(cf) - 1
    if n < 1:
        raise InputError("Enter at least two cash flows (t = 0 and t = 1).")
    if T < 0:
        raise InputError("T cannot be negative.")
    need = max(n, T)
    if len(rates) == 1:
        rates = rates * need
    if len(rates) < need:
        raise InputError("Type an interest rate for each of the %d periods (you typed %d). One rate alone is used for all periods."
                         % (need, len(rates)))
    tot, pw0, rows = 0.0, 0.0, []
    for t, c in enumerate(cf):
        f = 1.0
        if t <= T:
            for k in range(t, T):
                f *= 1 + rates[k]
        else:
            for k in range(T, t):
                f /= 1 + rates[k]
        d0 = 1.0
        for k in range(0, t):
            d0 /= 1 + rates[k]
        tot += c * f
        pw0 += c * d0
        if c != 0:
            rows.append([str(t), "%.2f" % c, "%.5f" % f, "%.2f" % (c * f)])
    outs = [K("Net sum at time T = %d" % T, money(tot)), O("Present worth at t = 0 (same rates)", money(pw0)),
            N("Flows before T are compounded forward through each period's own rate; flows after T are discounted back with the "
              "rates of the periods between T and the flow.")]
    return outs, (["t", "Cash flow", "Factor to T", "Value at T"], rows), CFDiagram(cf, rates[:need], mark=T)

reg("Basics", "Net Sum at Time T (varying rates)", "Cash flow diagram where every period has its own interest rate",
    [Field("cf", "Cash flows at t=0,1,2,... (list)", "-3000, 0, 0, 5000, 0, 0, 0, -3000, 6000", "list", wide=True,
           hint="Put 0 for periods with no arrow"),
     Field("rates", "Interest rate of period 1,2,3,... (% list)", "3, 3, 3, 7, 7, 7, 8, 8", "plist", wide=True,
           hint="Period k is between time k-1 and time k. Typing one rate uses it for every period."),
     Field("T", "Find the net sum at time T", "6")],
    c_netsum, "Value at T = sum of CF(t) x product of (1 + i_k) for t < T      and      CF(t) / product of (1 + i_k) for t > T",
    "Check (Quiz 2 Q2): defaults -> F6 = $4,475.56 (matches the quiz key).", notable=True, kw="various period interest rates cash flow diagram f6 f5")


# ---------- deposits to fund later withdrawals ----------
def c_fund(v):
    i, ds, de, W, ws, we = v["i"], int(round(v["ds"])), int(round(v["de"])), v["W"], int(round(v["ws"])), int(round(v["we"]))
    if ds < 1 or de < ds or we < ws or ws < 1:
        raise InputError("Each 'last period' must not be before its 'first period', and periods start at 1.")
    nd, nw = de - ds + 1, we - ws + 1
    pwW = W * PA(i, nw) * PFz(i, ws - 1)
    dep = PA(i, nd) * PFz(i, ds - 1)
    A = pwW / dep
    return [O("Withdrawals / deposits", "%d / %d" % (nw, nd)),
            O("(P/A, i, %d)  withdrawals" % nw, fac(PA(i, nw))), O("(P/F, i, %d)" % (ws - 1), fac(PFz(i, ws - 1))),
            O("PW of the withdrawals at t=0  W(P/A)(P/F)", money(pwW)),
            O("(P/A, i, %d)  deposits" % nd, fac(PA(i, nd))),
            K("Deposit each period  A = PW(withdrawals) / [(P/A,i,N_d)(P/F,i,s_d-1)]", money(A)),
            O("Balance right after the last deposit  A(F/A,i,N_d)", money(A * FA(i, nd)))], None

reg("Basics", "Deposits to Fund Later Withdrawals", "Equal deposits now, equal withdrawals later: find the deposit (education fund)",
    [Field("i", "Interest rate per period, i (%)", "5", "pct"),
     Field("ds", "First deposit at period", "1"), Field("de", "Last deposit at period", "10"),
     Field("W", "Withdrawal each period ($)", "30000"),
     Field("ws", "First withdrawal at period", "18"), Field("we", "Last withdrawal at period", "21")],
    c_fund, "PW(deposits) = PW(withdrawals):    A(P/A,i,N_d)(P/F,i,s_d-1) = W(P/A,i,N_w)(P/F,i,s_w-1)",
    "Check (Tutorial 3 #5): 30,000 at years 18-21, deposits years 1-10, 5% -> A is about $6,011.", kw="education fund john ella")
