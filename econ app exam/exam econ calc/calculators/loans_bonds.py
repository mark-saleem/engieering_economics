import math
from engine.finance import AP, FPz, PA, PF, TBL
from engine.formatting import fac, money, num, pc
from engine.model import Field, InputError, K, N, O, reg


# ---------- Bonds ----------
def bond_price(face, c, i, n, now):
    if now:
        return c + c * PA(i, n - 1) + face * PF(i, n - 1)
    return c * PA(i, n) + face * PF(i, n)

PER_YEAR, PER_PERIOD = "Per year (annual)", "Per coupon period"

BOND_FIELDS = [Field("face", "Face (par) value ($)", "10000"),
               Field("cr", "Stated coupon rate (%)", "4.8", "pct"),
               Field("crp", "...the coupon rate above is", opts=[PER_YEAR, PER_PERIOD], kind="choice",
                     hint="'pays 1.5% each quarter' -> choose 'Per coupon period' and type 1.5"),
               Field("m", "Coupon payments per year", "4"),
               Field("yrs", "Years to maturity", "30", hint="Ignored when 'Number of coupon payments' below is above 0"),
               Field("npay", "Number of coupon payments (0 = use years)", "0",
                     hint="'26 interest payments remain' -> type 26 here"),
               Field("mr", "Market rate (%)", "6", "pct", hint="Compounded at the coupon frequency"),
               Field("mrp", "...the market rate above is", opts=[PER_YEAR, PER_PERIOD], kind="choice",
                     hint="'8% compounded quarterly' -> Per year (nominal).  '2% per quarter' -> Per coupon period"),
               Field("first", "First coupon paid", opts=["End of period 1", "Now (t=0)"], kind="choice")]


def bond_terms(v):
    """Coupon per period, market rate per period and number of coupon payments from the screen's fields."""
    face, m = v["face"], v["m"]
    if m <= 0:
        raise InputError("Coupon payments per year must be above 0.")
    c = face * v["cr"] * (1 if v["crp"] == PER_PERIOD else 1.0 / m)
    i = v["mr"] * (1 if v["mrp"] == PER_PERIOD else 1.0 / m)
    n = int(round(v["npay"])) if v["npay"] > 0 else int(round(v["yrs"] * m))
    if n < 1:
        raise InputError("The bond needs at least one coupon payment.")
    return c, i, n


def c_bond(v):
    face = v["face"]
    c, i, n = bond_terms(v)
    p = bond_price(face, c, i, n, v["first"].startswith("Now"))
    return [O("Coupon per period  C = Face x rate / m", money(c)), O("Market rate per period, i", pc(i, 4)),
            O("Number of coupon payments, n", "%d" % n), K("Bond present worth (price today)", money(p)),
            O("Premium or discount?", "Premium (above par)" if p > face + 1e-9 else ("Discount (below par)" if p < face - 1e-9 else "At par"))], None

reg("Loans & Bonds", "Bond Price", "PW of coupons + PW of face value",
    BOND_FIELDS, c_bond,
    "P = C(P/A,i,n) + Face(P/F,i,n)      C = Face x coupon rate / payments per year\n"
    "If the first coupon is paid NOW: P = C + C(P/A,i,n-1) + Face(P/F,i,n-1)",
    "Slide checks: T-bond (defaults) -> 8,335.04 | face 5000, coupon 6%/yr quarterly, 9 yrs, market 8%, first coupon NOW -> 4,450.08 "
    "(same bond, first coupon end of qtr 1 -> 4,362.76). The slides use rounded table factors; exact math gives 4,450.03 and 4,362.78.", kw="coupon face par premium discount")


def c_yield(v):
    face, m, price = v["face"], v["m"], v["price"]
    c, _, n = bond_terms(dict(v, mr=0.0, mrp=PER_YEAR))
    now = v["first"].startswith("Now")
    lo, hi = 1e-9, 5.0
    if bond_price(face, c, lo, n, now) < price:
        raise ValueError
    for _ in range(200):
        mid = (lo + hi) / 2
        if bond_price(face, c, mid, n, now) > price:
            lo = mid
        else:
            hi = mid
    i = (lo + hi) / 2
    return [O("Yield per period", pc(i, 5)), K("Nominal annual yield", pc(i * m, 4)),
            O("Effective annual yield", pc((1 + i) ** m - 1, 4))], None

reg("Loans & Bonds", "Bond Yield from Price", "Market rate implied by the price you pay",
    [f for f in BOND_FIELDS if f.key not in ("mr", "mrp")][:6] + [Field("price", "Price you would pay ($)", "8000"), BOND_FIELDS[-1]],
    c_yield, "Find i such that  price = C(P/A,i,n) + Face(P/F,i,n)   (solved numerically)",
    "Check: price from the Bond Price screen (8,335.04 for the defaults) returns 6.00% nominal.")


# ---------- Loans ----------
def c_loan(v):
    P, i, n = v["P"], v["i"], int(round(v["N"]))
    A = P * AP(i, n)
    bal, rows = P, []
    for k in range(1, min(n, 600) + 1):
        it = bal * i
        end = bal + it - A
        rows.append([str(k), "%.2f" % bal, "%.2f" % it, "%.2f" % A, "%.2f" % max(end, 0) if abs(end) > 1e-6 else "0.00"])
        bal = end
    return [K("Payment per period  A = P(A/P,i,N)", money(A)), O("(A/P, i, N)", fac(AP(i, n))),
            O("Total paid", money(A * n)), O("Total interest", money(A * n - P))], \
        (["#", "Begin balance", "Interest", "Payment", "End balance"], rows)

reg("Loans & Bonds", "Loan Payment + Schedule", "Payment per period and full amortization table",
    [Field("P", "Loan amount, P ($)", "50000"),
     Field("i", "Interest rate PER PAYMENT PERIOD (%)", "6/12", "pct", hint="6% nominal monthly -> type 6/12 (= 0.5% per month)"),
     Field("N", "Number of payments, N", "60")],
    c_loan, "A = P(A/P,i,N)      interest_k = balance_(k-1) x i",
    "Slide check: Mustang $50,000, 6%/12, 60 months -> 966.50 with TABLES (A/P = 0.01933), exact 966.64. At 5.9%: i = 0.059/12 -> ~964.3.",
    kw="mortgage car amortization")


def c_payoff(v):
    P, r, m, Np, A = v["P"], v["r"], v["m"], int(round(v["Np"])), v["A"]
    if m <= 0:
        raise InputError("Payments per year must be above 0.")
    i = r / m
    outs = [O("Rate per payment period  i = r/m", pc(i, 5))]
    if Np > 0:
        outs += [O("(A/P, i, %d)" % Np, fac(AP(i, Np))),
                 K("Planned payment  A = P(A/P,i,N)", money(P * AP(i, Np)))]
    if A <= 0:
        if Np > 0:
            outs.append(N("Type the payment you will actually make each period to get the number of payments and the last payment."))
            return outs, None
        raise InputError("Enter the payment you will actually make each period.")
    if A <= P * i + 1e-9:
        raise InputError("That payment (%s) does not even cover the interest (P x i = %s), so the debt is never paid off."
                         % (money(A), money(P * i)))
    target = P / A
    n_exact = -math.log(1 - P * i / A) / math.log(1 + i)
    # linear interpolation between the two table rows (P/A,i,N) that bracket P/A
    n0 = int(math.floor(n_exact))
    f0, f1 = (PA(i, n0) if n0 >= 1 else 0.0), PA(i, n0 + 1)
    n_interp = n0 + (target - f0) / (f1 - f0) if f1 != f0 else n_exact
    n_use = n_interp if TBL[0] else n_exact
    full = int(math.floor(n_use + 1e-12))
    pay = full + (0 if abs(n_use - full) < 1e-9 else 1)
    last = (P - A * (PA(i, full) if full >= 1 else 0.0)) * FPz(i, full + 1) if pay > full else A
    outs += [O("Target factor  (P/A, i, N) = P / A", "%.5f" % target),
             O("N by the formula  -ln(1 - P i/A) / ln(1+i)", num(n_exact)),
             O("N by linear interpolation in the (P/A) table", num(n_interp)),
             K("Number of payments needed  (round up)", "%d" % pay),
             O("... in years", num(pay / m, 2)),
             O("Full-size payments", "%d" % full),
             K("Last payment (period %d)" % pay, money(last))]
    return outs, None

reg("Loans & Bonds", "Loan Payment & Payoff Time", "Planned payment, how many payments at a bigger payment, and the last one",
    [Field("P", "Loan / investment amount, P ($)", "800000"),
     Field("r", "Nominal annual interest rate, r (%)", "5", "pct"),
     Field("m", "Payments (and compounding) per year, m", "1", hint="Annual payments -> 1. Monthly savings, 6% compounded monthly -> r = 6, m = 12"),
     Field("Np", "Planned number of payments (0 = skip)", "15"),
     Field("A", "Payment you actually make each period, A ($)", "100000")],
    c_payoff,
    "A = P(A/P,i,N)      (P/A, i, N) = P / A  ->  N = -ln(1 - P i/A)/ln(1+i)\n"
    "Last = [P - A(P/A,i,N_full)](F/P,i,N_full+1)      i = r/m",
    "Slide check (2023 Q6): 300,000 at 5%, 50,000/yr (planned 0) -> 8 payments, last payment 15,779.21 on the slide (rounded table factors); "
    "exact math gives 15,781.19. In TABLE mode, N comes from linear interpolation between the two (P/A) table rows.",
    kw="payoff payback recoup last payment loan solar panels")
