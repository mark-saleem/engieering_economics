import math
from engine.finance import AF, AP, PA, PF, irr
from engine.formatting import fac, money, num, pc
from engine.model import Field, H, InputError, K, N, O, reg


def c_pwproj(v):
    P, A, S, n, i = v["P"], v["A"], v["S"], v["N"], v["i"]
    pa, pf = PA(i, n), PF(i, n)
    ben = A * pa + S * pf
    pw = -P + ben
    yrs = int(round(n))
    flows = [-P] + [A] * yrs
    if yrs >= 1:
        flows[-1] += S
    r = irr(flows) if yrs >= 1 else None
    dec = "ACCEPT  (PW > 0)" if pw > 1e-9 else ("REJECT  (PW < 0)" if pw < -1e-9 else "Marginally acceptable  (PW = 0)")
    return [K("Present worth  PW = -P + A(P/A,i,N) + S(P/F,i,N)", money(pw)),
            K("Decision at this MARR", dec),
            O("PW of the benefits (what investors would pay)", money(ben)),
            O("Annual worth  AW = PW (A/P,i,N)", money(pw * AP(i, n))),
            O("(P/A, i, N)", fac(pa)), O("(P/F, i, N)", fac(pf)),
            O("Break-even rate (IRR: the MARR where PW = 0)", pc(r) if r is not None else "none")], None

reg("Comparison", "PW of a Project (accept / reject)", "Module 4: PW at the MARR from first cost, net annual benefit, salvage",
    [Field("P", "First cost, P ($)", "650000"),
     Field("A", "Net annual benefit, A ($)  (benefits - costs)", "162500"),
     Field("S", "Salvage value, S ($)", "0"), Field("N", "Life, N (years)", "8"),
     Field("i", "MARR, i (%)", "15", "pct")],
    c_pwproj,
    "PW = -P + A(P/A,i,N) + S(P/F,i,N)      PW > 0 accept  |  PW < 0 reject  |  PW = 0 marginal\n"
    "If the benefit is a cost reduction:  A = old annual cost - new annual cost.",
    "Slide checks: XL Chemicals (defaults; 215,500 - 53,000 = 162,500) -> 79,187 (table) | Steve's network: 70,000 / 30,000 / 0 / 5 / 20% "
    "-> 19,718, investors would pay 89,718 | Margaret: 28,000 / 5,000 / 3,000 / 10 / 15% -> -2,164 | "
    "Automation: 15,000 / 2,800 (= 9,200 - 6,400) / 0 / 10 / 9% -> 2,970.",
    kw="marr accept reject independent module 4 present worth project xl chemicals steve margaret")


def _alt(P, A, S, n, i, L):
    cyc = -P + A * PA(i, n) + S * PF(i, n)
    reps = L // n
    pw = cyc * (1 + sum(PF(i, r * n) for r in range(1, reps)))
    aw = -P * AP(i, n) + A + S * AF(i, n)
    return pw, aw, reps

def c_compare(v):
    i = v["i"]
    n1, n2 = int(round(v["N1"])), int(round(v["N2"]))
    if n1 < 1 or n2 < 1:
        raise InputError("Both lives must be at least 1 year.")
    L = n1 * n2 // math.gcd(n1, n2)
    if L > 600:
        raise InputError("The lives need a common study period over 600 years - compare by annual worth by hand.")
    pw1, aw1, r1 = _alt(v["P1"], v["A1"], v["S1"], n1, i, L)
    pw2, aw2, r2 = _alt(v["P2"], v["A2"], v["S2"], n2, i, L)
    best = "Alternative 1" if pw1 > pw2 else ("Alternative 2" if pw2 > pw1 else "Tie")
    return [H("Study period"),
            O("Common study period (LCM of the two lives)", "%d years" % L),
            O("Repeats of Alt 1 / Alt 2 in that period", "%d / %d" % (r1, r2)),
            H("Present worth (largest wins)"),
            K("PW of Alternative 1", money(pw1)), K("PW of Alternative 2", money(pw2)),
            H("Annual worth (largest wins)"),
            O("AW of Alternative 1 (own life)", money(aw1)), O("AW of Alternative 2 (own life)", money(aw2)),
            K("Better alternative", best), O("Difference in PW", money(abs(pw1 - pw2))),
            N("Costs are negative numbers, so for a cost-only comparison the winner is the LEAST negative PW "
              "(= smallest present cost). Replacements repeat the first cost and salvage every N years.")], None

reg("Comparison", "Compare Two Alternatives (PW / AW)", "Mutually exclusive projects, equal or unequal lives (repeated to the LCM)",
    [Field("P1", "Alt 1: first cost, P1 ($)", "0"), Field("A1", "Alt 1: net annual benefit ($) (a cost = negative)", "-9200"),
     Field("S1", "Alt 1: salvage, S1 ($)", "0"), Field("N1", "Alt 1: life, N1 (years)", "10"),
     Field("P2", "Alt 2: first cost, P2 ($)", "15000"), Field("A2", "Alt 2: net annual benefit ($) (a cost = negative)", "-6400"),
     Field("S2", "Alt 2: salvage, S2 ($)", "0"), Field("N2", "Alt 2: life, N2 (years)", "10"),
     Field("i", "MARR, i (%)", "9", "pct")],
    c_compare,
    "PW = -P + A(P/A,i,N) + S(P/F,i,N)     AW = -P(A/P,i,N) + A + S(A/F,i,N)\n"
    "Unequal lives: repeat each alternative until the lives match (LCM), then compare PW.",
    "Slide check (materials handling): Alt 1 PW = -59,042.84, Alt 2 PW = -56,073.28 at 9%, 10 years -> Alt 2 is cheaper (table factors).",
    kw="mutually exclusive alternatives lcm unequal lives cost compare")


def c_profile(v):
    cf, i, top, step = v["cf"], v["i"], v["top"], v["step"]
    if len(cf) < 2:
        raise InputError("Enter at least two cash flows (t = 0, 1, ...).")
    if step <= 0 or top < 0:
        raise InputError("The step must be above 0 and the top rate must not be negative.")

    def pw(r):
        return cf[0] + sum(c * PF(r, t) for t, c in enumerate(cf) if t > 0)
    r0 = irr(cf)
    rows = []
    for k in range(min(int(top / step + 1e-9), 400) + 1):
        r = k * step
        x = pw(r)
        rows.append(["%g%%" % round(r * 100, 4), "%.2f" % x, "Accept" if x > 0 else ("Reject" if x < 0 else "Marginal")])
    x = pw(i)
    return [K("PW at the MARR", money(x)),
            K("Decision", "ACCEPT" if x > 1e-9 else ("REJECT" if x < -1e-9 else "Marginal")),
            O("Break-even interest rate (IRR)", pc(r0) if r0 is not None else "none"),
            O("PW at 0%  (just the sum of the flows)", money(sum(cf))),
            N("Accept while the MARR is below the break-even rate; reject above it.")], \
        (["i (%)", "PW(i)", "At this MARR"], rows)

reg("Comparison", "PW Profile and Break-even Rate", "PW at the MARR plus a table of PW at many rates (Tiger Machine Tool)",
    [Field("cf", "Cash flows at t=0,1,2,... (list)", "-75000, 24400, 27340, 55760", "list", wide=True,
           hint="Negative = cost, positive = receipt. Put 0 for years with no flow."),
     Field("i", "MARR, i (%)", "15", "pct"),
     Field("top", "Table runs up to (%)", "40", "pct"), Field("step", "Table step (%)", "2", "pct")],
    c_profile, "PW(i) = sum of CF(t)(P/F,i,t)       Break-even rate: the i where PW(i) = 0",
    "Slide checks: Tiger (defaults) -> PW(15%) = 3,553 | PW(0%) = 32,500 | PW(20%) = -3,412 | break-even 17.45%. "
    "'Extreme MARR': -100000, 50000, 50000 at 5% -> -7,029.",
    kw="profile irr break-even tiger machine extreme marr")


def c_marr(v):
    costs, rates, B = v["costs"], v["rates"], v["B"]
    n = len(costs)
    if n == 0 or len(rates) != n:
        raise InputError("Need the same number of costs and rates (you have %d costs and %d rates)." % (n, len(rates)))
    order = sorted(range(n), key=lambda k: -rates[k])
    cum, spent, ok, first_rej, last_ok, rows = 0.0, 0.0, True, None, None, []
    for rank, k in enumerate(order, 1):
        cum += costs[k]
        if ok and cum <= B + 1e-9:
            status, spent, last_ok = "Fund", cum, k
        else:
            if ok:
                ok, first_rej = False, k
            status = "Reject"
        rows.append([str(rank), str(k + 1), num(costs[k], 2), pc(rates[k], 2), num(cum, 2), status])
    funded = sum(1 for r in rows if r[5] == "Fund")
    outs = [K("Projects funded", "%d of %d" % (funded, n)), O("Total spent of the budget", "%s of %s" % (num(spent, 2), num(B, 2)))]
    if last_ok is not None:
        outs.append(O("Lowest rate still funded", pc(rates[last_ok], 2)))
    if first_rej is not None:
        outs.append(K("MARR = rate of the best project NOT funded", pc(rates[first_rej], 2)))
    outs.append(N("Projects are ranked by rate of return and funded until the budget runs out. The slides draw the MARR at the "
                  "first project the budget cannot pay for."))
    return outs, (["Rank", "Project #", "Cost", "Rate", "Cumulative", "Decision"], rows)

reg("Comparison", "MARR from a Budget (Independent Projects)", "Rank projects by rate of return, accumulate cost, find the cut-off",
    [Field("costs", "Project costs, in input order (list)", "150, 50, 50, 100, 200, 100, 200, 250, 300, 300, 400", "list", wide=True),
     Field("rates", "Rates of return (% list, same order)", "30, 45, 38, 40, 35, 28, 18, 25, 20, 10, 15", "plist", wide=True),
     Field("B", "Total budget available", "1200")],
    c_marr, "Sort by rate of return (highest first) -> cumulative cost -> fund until the budget is used -> MARR = next rate down",
    "Slide check (budget 1,200 in $1000): fund the 8 best projects (45% down to 20%) -> MARR 18%.",
    kw="marr budget hurdle rate independent ranking cumulative")
