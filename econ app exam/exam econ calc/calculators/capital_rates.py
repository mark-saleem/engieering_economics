import math
from engine.finance import AF, AP, PA, PF
from engine.formatting import fac, money, num, pc
from engine.model import Field, K, N, O, reg


# ---------- Capital recovery etc ----------
def c_caprec(v):
    P, S, n, i, B = v["P"], v["S"], v["N"], v["i"], v["B"]
    A = (P - S) * AP(i, n) + S * i
    outs = [K("Capital recovery cost = required net annual savings", money(A)),
            O("Check  P(A/P) - S(A/F)", money(P * AP(i, n) - S * AF(i, n))),
            O("(A/P, i, N)", fac(AP(i, n)))]
    if B:
        outs += [O("Actual net annual benefit", money(B)), O("Benefit - capital recovery cost", money(B - A)),
                 K("Justified?", "YES" if B >= A else "NO")]
    return outs, None

reg("Capital & Rates", "Capital Recovery Cost", "Required annual savings to justify a purchase (ABC-Plastic)",
    [Field("P", "Purchase price, P ($)", "800000"), Field("S", "Salvage value, S ($)", "150000"),
     Field("N", "Useful life, N", "8"), Field("i", "Interest rate per period, i (%)", "9", "pct"),
     Field("B", "Actual net annual benefit ($) (0 = skip)", "0")],
    c_caprec, "A = (P - S)(A/P,i,N) + S i        (same as P(A/P) - S(A/F))",
    "Slide checks: 71,000 / 8,000 / 5 yrs / 15% -> 19,994 (table) | 500,000 / 100,000 / 10 yrs / 6% -> 60,348.",
    kw="abc plastic injection molding savings equivalent annual cost")


def c_maxprice(v):
    A, S, n, i = v["A"], v["S"], v["N"], v["i"]
    return [O("PW of the savings   A(P/A,i,N)", money(A * PA(i, n))), O("PW of the salvage   S(P/F,i,N)", money(S * PF(i, n))),
            K("Maximum price you can afford", money(A * PA(i, n) + S * PF(i, n)))], None

reg("Capital & Rates", "Maximum Price to Pay", "Annual savings + salvage -> most you should pay now",
    [Field("A", "Annual savings, A ($)", "80000"), Field("S", "Salvage value, S ($)", "100000"),
     Field("N", "Life, N", "10"), Field("i", "Interest rate per period, i (%)", "8", "pct")],
    c_maxprice, "P = A(P/A,i,N) + S(P/F,i,N)",
    "Slide checks: 80,000/yr, 8%, 10 yrs -> 536,808 with no salvage; with 100,000 salvage -> 583,127 (slide uses rounded table factors; exact 583,126).", kw="wave soldering")


def c_capval(v):
    A, i, F0 = v["A"], v["i"], v["F0"]
    return [K("Capitalized value  A / i", money(A / i)), K("Total PW = first cost + A / i", money(F0 + A / i))], None

reg("Capital & Rates", "Capitalized Value (N -> infinity)", "Perpetuities: P = A / i",
    [Field("A", "Recurring amount per period, A ($)", "15000"), Field("i", "Interest rate per period, i (%)", "10", "pct"),
     Field("F0", "First cost at t = 0 ($) (0 if none)", "1500000")],
    c_capval, "P = A / i",
    "Slide checks: Tucson reservoir (1.5M + 15,000 at 10%) -> 1,650,000 | bypass (500,000 - 125,000 at 10%, no first cost) "
    "-> 3,750,000 | lottery: 1000/week at 0.14% -> 714,285.7.", kw="perpetuity infinite")


def a_eff(v):
    return {"r"} if v.get("_cont") else {"r", "m"}

def c_eff(v):
    r, m = v["r"], v["m"]
    cols = [0.06, 0.10, 0.12, 0.20, 0.24, 0.25]
    rows = []
    for mm in (1, 2, 4, 12, 52, 365):
        rows.append([str(mm)] + ["%.4f%%" % (((1 + c / mm) ** mm - 1) * 100) for c in cols])
    rows.append(["cont."] + ["%.4f%%" % ((math.exp(c) - 1) * 100) for c in cols])
    tab = (["m \\ r"] + ["%d%%" % round(c * 100) for c in cols], rows)
    if v.get("_cont"):
        return [N("Continuous compounding is ON  (m -> infinity, so m is not used)."),
                K("Effective annual rate  i_e = e^r - 1", pc(math.exp(r) - 1)),
                O("e^r", "%.6f" % math.exp(r)),
                O("For comparison: daily compounding (m = 365)", pc((1 + r / 365) ** 365 - 1)),
                N("Table: effective annual rate for nominal rate (columns) and m per year (rows).")], tab
    return [O("Rate per compounding period  i_s = r/m", pc(r / m, 6)),
            K("Effective annual rate  i_e = (1+r/m)^m - 1", pc((1 + r / m) ** m - 1)),
            O("For comparison: continuous compounding  i_e = e^r - 1", pc(math.exp(r) - 1)),
            N("Table: effective annual rate for nominal rate (columns) and m per year (rows).")], tab

reg("Capital & Rates", "Nominal -> Effective Rate", "i_e from r and m; has a continuous-compounding switch (top corner)",
    [Field("r", "Nominal annual rate, r (%)", "24", "pct"), Field("m", "Compounding periods per year, m", "365")],
    c_eff, "i_e = (1 + r/m)^m - 1          continuous: i_e = e^r - 1",
    "Slide checks: 24% daily -> 27.11% | 12% continuous -> 12.75% | 25% semi-annual 26.56%, quarterly 27.44%, continuous 28.40%. "
    "Click 'Continuous compounding' in the top corner (or Ctrl+K) to switch the answer to e^r - 1.",
    active=a_eff, notable=True, contbtn=True, kw="ear effective apr continuous")


def c_eff2nom(v):
    ie, m = v["ie"], v["m"]
    s = (1 + ie) ** (1 / m) - 1
    return [O("Rate per compounding period", pc(s, 6)), K("Nominal annual rate  r = m[(1+i_e)^(1/m) - 1]", pc(m * s))], None

reg("Capital & Rates", "Effective -> Nominal Rate", "Find r when you know i_e and m",
    [Field("ie", "Effective annual rate, i_e (%)", "8.2432", "pct"), Field("m", "Compounding periods per year, m", "4")],
    c_eff2nom, "r = m[(1 + i_e)^(1/m) - 1]", "Check: 8% nominal compounded quarterly = 8.2432% effective (slide rounds to 8.24%), so 8.2432 -> 8.0000%.")


def c_payper(v):
    r, m, k = v["r"], v["m"], v["k"]
    return [K("Effective rate per payment period  (1+r/m)^(m/k) - 1", pc((1 + r / m) ** (m / k) - 1, 6)),
            N("Use this as 'i' in every factor when cash flows come once per payment period "
              "(e.g. quarterly deposits with annual withdrawals).")], None

reg("Capital & Rates", "Rate per Payment Period", "Compounding differs from payment frequency",
    [Field("r", "Nominal annual rate, r (%)", "6", "pct"), Field("m", "Compounding periods per year, m", "4"),
     Field("k", "Payments per year, k", "1")],
    c_payper, "i = (1 + r/m)^(m/k) - 1", "Example: 6% compounded quarterly with annual payments -> 6.1364%.")


def c_double(v):
    i = v["i"]
    return [O("Simple interest   N = 1/i", num(1 / i)), K("Compound annually   N = ln2/ln(1+i)", num(math.log(2) / math.log(1 + i))),
            O("Continuous (nominal r = i)   N = ln2/ln(e^r)", num(math.log(2) / i)),
            O("Rule of 72   N = 72/(i in %)", num(72 / (i * 100)))], None

reg("Capital & Rates", "Doubling Time", "How long to double an amount (simple / compound / continuous)",
    [Field("i", "Interest rate per year, i (%)", "11", "pct")],
    c_double, "Simple N=1/i    Compound N=ln2/ln(1+i)    Continuous N=ln2/r    Rule of 72: N=72/i%",
    "Slide check (11%): simple 9.09 yrs, compound 6.64 (doubles in year 7), continuous 6.30 yrs.")


# ---------- capitalized cost and toll ----------
def c_capcost(v):
    C, M, i, n = v["C"], v["M"], v["i"], v["N"]
    cap = M / i
    pcost = C + cap
    toll = pcost * AP(i, n)
    return [O("Maintenance forever  A / i", money(cap)), K("Present cost  (construction + maintenance forever)", money(pcost)),
            O("(A/P, i, N)", fac(AP(i, n))), K("Toll each year to recover it in N years  A = PC(A/P,i,N)", money(toll)),
            O("Total tolls over N years (no interest)", money(toll * n))], None

reg("Capital & Rates", "Capitalized Cost & Toll Recovery", "Construction + endless maintenance = present cost, then the yearly toll to recover it",
    [Field("C", "Construction cost today, ($)", "100000000", hint="$100 million = 100000000  (or type 100*1000000)"),
     Field("M", "Maintenance every year, forever ($)", "800000"),
     Field("i", "Interest rate per year, i (%)", "5", "pct"), Field("N", "Years to recover the cost", "15")],
    c_capcost, "Present cost = C + M/i          Toll = Present cost x (A/P,i,N)",
    "Check (Tutorial 5 #2): $100M + $0.8M/yr at 5% -> present cost $116,000,000; toll over 15 years about $11.18 million per year.",
    kw="bypass toronto perpetuity")
