"""Independent brute-force check of every calculator with varied inputs (not just the question presets).
Each calculator's answer is rebuilt from explicit cash flows / month-by-month simulation.   Run:  python tests/test_calculators.py"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import calculators  # noqa: E402,F401
from engine.model import CALCS  # noqa: E402
from engine.session import Session, set_table_mode  # noqa: E402

C = {c.title: c for c in CALCS}
fails = [0]
count = [0]


def ev(title, **vals):
    s = Session(C[title])
    for k, v in vals.items():
        fl = [f for f in C[title].fields if f.key == k][0]
        if fl.kind == "choice":
            s.choice[k] = [j for j, o in enumerate(fl.opts) if o.startswith(v)][0]
        else:
            s.text[k] = str(v)
    r = s.evaluate()
    assert not r.err, "%s: %s" % (title, r.err)
    return r


def val(r, label):
    for o in r.outs:
        if o.label.startswith(label):
            t = o.value.replace("$", "").replace(",", "").replace("%", "")
            return float(t)
    raise KeyError(label)


def eq(name, got, want, tol=1e-6, cents=0.006):
    """cents = allowed absolute error; round-trip checks that feed a cent-rounded answer back in use a bigger one."""
    count[0] += 1
    if abs(got - want) > max(tol * abs(want), cents):
        fails[0] += 1
        print("FAIL %s: got %.6f want %.6f" % (name, got, want))


def npv_at(cf, T, rate_of):   # rate_of(k) = rate of period k (k = 1, 2, ...)
    tot = 0.0
    for t, c in enumerate(cf):
        f = 1.0
        if t <= T:
            for k in range(t + 1, T + 1):
                f *= 1 + rate_of(k)
        else:
            for k in range(T + 1, t + 1):
                f /= 1 + rate_of(k)
        tot += c * f
    return tot


def run():
    set_table_mode(False)
    rnd = random.Random(7)
    for _ in range(25):
        i = rnd.choice([3, 5, 7.5, 10, 12])
        n = rnd.randint(3, 15)
        ii = i / 100

        # ---- arithmetic gradient: explicit flows
        A1, G, k, T, C0 = rnd.randint(1000, 9000), rnd.randint(100, 900), rnd.randint(0, 3), rnd.randint(0, 25), rnd.choice([0, -5000])
        for d in ("Increasing", "Decreasing"):
            sg = 1 if d == "Increasing" else -1
            cf = [C0] + [0] * (k + n)
            for j in range(n):
                cf[k + 1 + j] += A1 + sg * G * j
            r = ev("Arithmetic Gradient  A' +/- G", i=i, N=n, A1=A1, G=G, dir=d, k=k, T=T, C0=C0, div=1)
            eq("arith PW %s" % d, val(r, "Present worth at t=0 including"), npv_at(cf, 0, lambda x: ii))
            eq("arith T %s" % d, val(r, "Value at T including"), npv_at(cf, T, lambda x: ii))
            r2 = ev("Arithmetic: Solve for A'", i=i, N=n, G=G, dir=d, k=k, PW=npv_at(cf, 0, lambda x: ii) - C0)
            eq("arith solve A' %s" % d, val(r2, "First flow"), A1, 1e-7)

        # ---- geometric gradient
        g = rnd.choice([2, 3, 5, 8, 15, i])
        gg = g / 100
        A, k, T = rnd.randint(1000, 9000), rnd.randint(0, 3), rnd.randint(0, 20)
        cf = [0] * (k + n + 1)
        for j in range(n):
            cf[k + 1 + j] = A * (1 + gg) ** j
        r = ev("Geometric Gradient  A, A(1+g)...", i=i, g=g, N=n, A=A, k=k, T=T)
        eq("geo PW", val(r, "Present worth at t = 0"), npv_at(cf, 0, lambda x: ii))
        eq("geo FW", val(r, "Future worth at t = k+N"), npv_at(cf, k + n, lambda x: ii))
        eq("geo T", val(r, "Equivalent value at time T"), npv_at(cf, T, lambda x: ii))
        r = ev("Geometric: Solve for First Deposit", mode="F", F=npv_at(cf, k + n, lambda x: ii), i=i, g=g, N=n, k=k)
        eq("geo solve F", val(r, "First cash flow"), A, 1e-7)
        r = ev("Geometric: Solve for First Deposit", mode="P", P=npv_at(cf, 0, lambda x: ii), i=i, g=g, N=n, k=k)
        eq("geo solve P", val(r, "First cash flow"), A, 1e-7)

        # ---- annuity not starting at t=1
        s = rnd.randint(1, 8)
        e = s + rnd.randint(0, 8)
        T = rnd.randint(0, 20)
        cf = [0] * (e + 1)
        for t in range(s, e + 1):
            cf[t] = 1500
        r = ev("Annuity Not Starting at t=1", A=1500, i=i, s=s, e=e, T=T)
        eq("nonstd PW", val(r, "Present worth at t = 0"), npv_at(cf, 0, lambda x: ii))
        eq("nonstd T", val(r, "Equivalent value at time T"), npv_at(cf, T, lambda x: ii))
        eq("nonstd FW", val(r, "Future worth at t = e"), npv_at(cf, e, lambda x: ii))

        # ---- uneven flows
        cf = [rnd.randint(-500, 800) for _ in range(rnd.randint(3, 9))]
        T = rnd.randint(0, 12)
        r = ev("Uneven Cash Flows (any time)", i=i, T=T, cf=", ".join(map(str, cf)))
        eq("uneven T", val(r, "Equivalent value"), npv_at(cf, T, lambda x: ii))
        eq("uneven PW", val(r, "Present worth at t = 0"), npv_at(cf, 0, lambda x: ii))

        # ---- varying rates net sum
        cf = [rnd.randint(-5000, 8000) for _ in range(rnd.randint(4, 9))]
        rates = [rnd.choice([3, 5, 7, 9]) for _ in range(len(cf) - 1)]
        T = rnd.randint(0, len(cf) - 1)
        r = ev("Net Sum at Time T (varying rates)", cf=", ".join(map(str, cf)), rates=", ".join(map(str, rates)), T=T)
        eq("netsum T", val(r, "Net sum at time T"), npv_at(cf, T, lambda x: rates[x - 1] / 100))
        eq("netsum PW", val(r, "Present worth at t = 0"), npv_at(cf, 0, lambda x: rates[x - 1] / 100))

        # ---- varying interest rates (account balance)
        dep = [rnd.randint(0, 900) for _ in range(len(rates) + 1)]
        bal = dep[0]
        for t in range(1, len(rates) + 1):
            bal = bal * (1 + rates[t - 1] / 100) + dep[t]
        r = ev("Varying Interest Rates", rates=", ".join(map(str, rates)), dep=", ".join(map(str, dep)))
        eq("varying", val(r, "Balance at end"), bal)

        # ---- annuity segments
        amts = [rnd.randint(1000, 9000) for _ in range(3)]
        ss, es = [1, 6, 12], [5, 10, 17]
        T = rnd.randint(0, 25)
        cf = [0] * 18
        for a, s_, e_ in zip(amts, ss, es):
            for t in range(s_, e_ + 1):
                cf[t] += a
        r = ev("Annuity Segments, Value at Time T", i=i, amts=", ".join(map(str, amts)), ss="1,6,12", es="5,10,17", Ts="0, %d" % T)
        eq("segments PW", val(r, "PW at t = 0"), npv_at(cf, 0, lambda x: ii))
        eq("segments T", val(r, "Net sum at time T = %d" % T), npv_at(cf, T, lambda x: ii))

        # ---- deposits to fund withdrawals / goal
        ds, de, ws = rnd.randint(1, 3), rnd.randint(8, 12), rnd.randint(14, 20)
        we = ws + rnd.randint(0, 5)
        W = rnd.randint(5000, 40000)
        r = ev("Deposits to Fund Later Withdrawals", i=i, ds=ds, de=de, W=W, ws=ws, we=we)
        Ad = val(r, "Deposit each period")
        cf = [0] * (we + 1)
        for t in range(ds, de + 1):
            cf[t] += Ad
        for t in range(ws, we + 1):
            cf[t] -= W
        eq("fund balance zero", npv_at(cf, we, lambda x: ii), 0.0, 1e-9, cents=1.0)
        F, P0 = rnd.randint(20000, 60000), rnd.randint(0, 15000)
        r = ev("Equal Deposits to Reach a Goal", F=F, P0=P0, i=i, N=n)
        Ad = val(r, "Equal deposit")
        cf = [P0] + [Ad] * n
        eq("goal", npv_at(cf, n, lambda x: ii), F, cents=1.0)

        # ---- non-standard annuity (every k) all three methods
        kk = rnd.choice([2, 3, 4, 5])
        cnt = rnd.randint(2, 8)
        N_ = kk * cnt
        cf = [0] * (N_ + 1)
        for t in range(kk, N_ + 1, kk):
            cf[t] = 1000
        r = ev("Non-Standard Annuity (every k periods)", A=1000, i=i, k=kk, N=N_)
        eq("nsann M1", val(r, "Method 1"), npv_at(cf, N_, lambda x: ii))
        eq("nsann M2", val(r, "Method 2"), npv_at(cf, N_, lambda x: ii))
        eq("nsann M3", val(r, "Method 3"), npv_at(cf, N_, lambda x: ii))
        eq("nsann PW", val(r, "PW at t = 0"), npv_at(cf, 0, lambda x: ii))

        # ---- loans / payoff
        P = rnd.randint(10000, 900000)
        rr = rnd.choice([4, 6, 9])
        m = rnd.choice([1, 4, 12])
        i_ = rr / 100 / m
        Np = rnd.randint(5, 40)
        A = P * i_ / (1 - (1 + i_) ** -Np) * rnd.choice([1.05, 1.3, 2.0])
        r = ev("Loan Payment & Payoff Time", P=P, r=rr, m=m, Np=Np, A=A)
        bal, cnt_ = P, 0
        while bal > 1e-9:
            cnt_ += 1
            bal = bal * (1 + i_)
            pay = min(A, bal)
            bal -= pay
            last = pay
        eq("payoff count", val(r, "Number of payments needed"), cnt_)
        eq("payoff last", val(r, "Last payment"), last, 1e-7)
        eq("loan payment", val(r, "Planned payment"), P * i_ / (1 - (1 + i_) ** -Np))

        # ---- bonds + yield round trip
        face, cr, mm, yrs, mr = rnd.choice([1000, 5000, 10000]), rnd.choice([3, 4.8, 6]), rnd.choice([1, 2, 4]), rnd.randint(2, 20), rnd.choice([4, 6, 8])
        for first in ("End", "Now"):
            c, ib, nb = face * cr / 100 / mm, mr / 100 / mm, yrs * mm
            if first == "End":
                price = sum(c / (1 + ib) ** t for t in range(1, nb + 1)) + face / (1 + ib) ** nb
            else:
                price = sum(c / (1 + ib) ** t for t in range(0, nb)) + face / (1 + ib) ** (nb - 1)
            r = ev("Bond Price", face=face, cr=cr, m=mm, yrs=yrs, mr=mr, first=first)
            eq("bond %s" % first, val(r, "Bond present worth"), price)
            r = ev("Bond Yield from Price", face=face, cr=cr, m=mm, yrs=yrs, price=price, first=first)
            eq("yield %s" % first, val(r, "Nominal annual yield"), mr, 1e-6)

        # ---- depreciation
        P_, S_, N_ = rnd.randint(50000, 900000), rnd.randint(0, 40000), rnd.randint(4, 12)
        nn = rnd.randint(1, N_)
        dd = rnd.choice([10, 15, 20])
        r = ev("Depreciation (SLD and DBD)", P=P_, S=S_, N=N_, dsrc="Given", d=dd, n=nn)
        bv = P_
        for t in range(1, nn + 1):
            ch = bv * dd / 100
            bv -= ch
        eq("dbd BV", val(r, "Book value at end of year n  P"), bv)
        eq("dbd charge", val(r, "Charge in year n"), ch)
        eq("sld BV", val(r, "Book value at end of year n"), P_ - nn * (P_ - S_) / N_)
        r = ev("DBD Rate that Matches SLD", P=P_, S=S_, N=N_, n=nn)
        d_ = val(r, "d as a decimal")
        eq("match d", P_ * (1 - d_) ** nn, P_ - nn * (P_ - S_) / N_, 1e-5)

        # ---- compare alternatives (unequal lives): replacement by explicit cash flows
        n1, n2 = rnd.choice([3, 4, 5, 6]), rnd.choice([2, 3, 4, 8])
        P1, A1_, S1 = rnd.randint(5000, 20000), rnd.randint(1000, 5000), rnd.randint(0, 3000)
        P2, A2_, S2 = rnd.randint(5000, 20000), rnd.randint(1000, 5000), rnd.randint(0, 3000)
        L = n1 * n2 // math.gcd(n1, n2)

        def pw_rep(P_, A_, S_, n_):
            cf = [0.0] * (L + 1)
            for t in range(0, L, n_):
                cf[t] -= P_
            for t in range(1, L + 1):
                cf[t] += A_
            for t in range(n_, L + 1, n_):
                cf[t] += S_
            return npv_at(cf, 0, lambda x: ii)
        r = ev("Compare Two Alternatives (PW / AW)", P1=P1, A1=A1_, S1=S1, N1=n1, P2=P2, A2=A2_, S2=S2, N2=n2, i=i)
        eq("compare PW1", val(r, "PW of Alternative 1"), pw_rep(P1, A1_, S1, n1))
        eq("compare PW2", val(r, "PW of Alternative 2"), pw_rep(P2, A2_, S2, n2))

        # ---- PW of a project
        r = ev("PW of a Project (accept / reject)", P=P1, A=A1_ * 3, S=S1, N=n1, i=i)
        cf = [-P1] + [A1_ * 3] * n1
        cf[-1] += S1
        eq("pwproj", val(r, "Present worth  PW"), npv_at(cf, 0, lambda x: ii))

        # ---- account with deposits, extras, growing fee: month-by-month
        rr, mm = rnd.choice([6, 9, 12]), 12
        k = rnd.choice([3, 4, 6])
        Nn = k * rnd.randint(4, 12)
        P0, A, B, F1, G = rnd.randint(0, 5000), rnd.randint(50, 400), rnd.randint(500, 3000), rnd.randint(5, 20), rnd.randint(0, 3)
        bal = P0
        for t in range(1, Nn + 1):
            bal = bal * (1 + rr / 100 / mm) + A - (F1 + G * (t - 1)) + (B if t % k == 0 else 0)
        r = ev("Account: Deposits, Extras and Fees", r=rr, m=mm, N=Nn, P0=P0, A=A, B=B, k=k, F1=F1, G=G)
        eq("account", val(r, "Balance at the end"), bal)

        # ---- salary raise + gift
        sal, sp, g, rr, m, Y, X, xs, xm = rnd.randint(40000, 90000), 10, rnd.choice([2, 3, 4]), rnd.choice([6, 12]), rnd.choice([4, 12]), rnd.randint(2, 8), rnd.randint(500, 4000), 50, None
        xm = rnd.randint(1, m)
        iq = rr / 100 / m
        tot = 0.0
        for y in range(Y):
            dep_ = sal * (1 + g / 100) ** y / m * sp / 100
            for j in range(1, m + 1):
                tot += dep_ * (1 + iq) ** ((Y - y) * m - j)
            tot += X * xs / 100 * (1 + iq) ** ((Y - y) * m - xm)
        r = ev("Monthly Savings + Yearly Raise + Yearly Gift", sal=sal, sp=sp, g=g, r=rr, m=m, N=Y, X=X, xs=xs, xm=xm)
        eq("salgrow", val(r, "Total saved"), tot)

        # ---- weekday deposits, daily interest
        d, W_ = rnd.randint(1, 7), rnd.randint(2, 20)
        idv = 0.08 / 365
        tot = 0.0
        for w in range(W_):
            for j in range(d):
                day = w * 7 + j                     # start of that day
                tot += 22.5 * (1 + idv) ** (W_ * 7 - day)
        r = ev("Weekday Deposits, Daily Interest", C=0.25, ppl=90, r=8, d=d, W=W_)
        eq("daily", val(r, "Total saved"), tot)

        # ---- Amanda: quarterly gradient deposits then growing annual withdrawals
        iq = 0.06 / 4
        Nq, Nw, g = 4 * rnd.randint(5, 20), rnd.randint(5, 20), rnd.choice([0, 2, 3])
        Fq = 0.0
        for j in range(1, Nq + 1):
            Fq += (12000 + 600 * (j - 1)) * (1 + iq) ** (Nq - j)
        ie = (1 + iq) ** 4 - 1
        r = ev("Quarterly Gradient -> Annual Withdrawals", r=6, m=4, A1=12000, G=600, Nq=Nq, g=g, Nw=Nw)
        eq("amanda F", val(r, "Accumulated amount"), Fq)
        X = val(r, "First withdrawal")
        bal = Fq
        for y in range(1, Nw + 1):
            bal = bal * (1 + ie) - X * (1 + g / 100) ** (y - 1)
        eq("amanda X empties account", bal, 0.0, 1e-7, cents=1.0)

        # ---- capitalized cost / toll, capital recovery, max price
        Cc, M = rnd.randint(10, 200) * 1e6, rnd.randint(1, 20) * 1e5
        r = ev("Capitalized Cost & Toll Recovery", C=Cc, M=M, i=i, N=n)
        pc_ = Cc + M / ii
        eq("capcost PC", val(r, "Present cost"), pc_)
        toll = val(r, "Toll each year")
        eq("toll pays PC", sum(toll / (1 + ii) ** t for t in range(1, n + 1)), pc_, 1e-9, cents=50.0)
        P_, S_ = rnd.randint(10000, 900000), rnd.randint(0, 9000)
        r = ev("Capital Recovery Cost", P=P_, S=S_, N=n, i=i, B=0)
        a = val(r, "Capital recovery cost")
        eq("caprec", -P_ + sum(a / (1 + ii) ** t for t in range(1, n + 1)) + S_ / (1 + ii) ** n, 0.0, 1e-9, cents=1.0)
        r = ev("Maximum Price to Pay", A=a, S=S_, N=n, i=i)
        eq("maxprice", val(r, "Maximum price"), sum(a / (1 + ii) ** t for t in range(1, n + 1)) + S_ / (1 + ii) ** n)

        # ---- effective / nominal rates
        rr, m = rnd.choice([4, 6, 9, 12, 24]), rnd.choice([2, 4, 12, 52, 365])
        r = ev("Nominal -> Effective Rate", r=rr, m=m)
        eq("EAR", val(r, "Effective annual rate") / 100, (1 + rr / 100 / m) ** m - 1, 1e-6)
        r = ev("Effective -> Nominal Rate", ie=((1 + rr / 100 / m) ** m - 1) * 100, m=m)
        eq("nominal", val(r, "Nominal annual rate") if False else val(r, "Rate per compounding") * m, rr, 1e-5)

    # ---- bond typed the way a question words it: coupon per QUARTER, a number of payments, market rate per period
    for first in ("End", "Now"):
        a = ev("Bond Price", face=5000, cr=1.5, crp="Per coupon period", m=4, npay=26, mr=8, mrp="Per year", first=first)
        b = ev("Bond Price", face=5000, cr="1.5*4", m=4, yrs="26/4", mr=8, first=first)
        c = ev("Bond Price", face=5000, cr=1.5, crp="Per coupon period", m=4, npay=26, mr=2, mrp="Per coupon period", first=first)
        eq("bond per-period coupon == annual form (%s)" % first, val(a, "Bond present worth"), val(b, "Bond present worth"))
        eq("bond per-period market rate (%s)" % first, val(c, "Bond present worth"), val(b, "Bond present worth"))
        y = ev("Bond Yield from Price", face=5000, cr=1.5, crp="Per coupon period", m=4, npay=26, price=val(a, "Bond present worth"), first=first)
        eq("bond yield with per-period inputs (%s)" % first, val(y, "Nominal annual yield"), 8.0, 1e-6)
    r = ev("Loan Payment & Payoff Time", P=24000, r=6, m=12, Np=60, A=0)          # no payment typed: planned payment still shown
    eq("payoff without A still shows planned payment", val(r, "Planned payment"), 24000 * 0.005 / (1 - 1.005 ** -60))

    # ---- every calculator opens with its default numbers in both modes without an error
    for table in (False, True):
        set_table_mode(table)
        for c in CALCS:
            res = Session(c).evaluate()
            count[0] += 1
            if res.err:
                fails[0] += 1
                print("FAIL default screen (%s) %s: %s" % ("tables" if table else "equations", c.title, res.err))
    set_table_mode(False)

    print("%d checks, %d failed" % (count[0], fails[0]))
    return fails[0]


if __name__ == "__main__":
    sys.exit(1 if run() else 0)
