TBL = [False]         # True while a calculation runs with factors rounded like the printed tables
MISS = [False]        # set when a factor was asked for a rate / N that the printed tables don't contain
TABLE_MODE = [False]  # the user's choice (header button): False = equations, True = printed table factors


def table_ok(i, n):
    """Would the printed interest tables contain this rate and N?"""
    p = i * 100
    return 0 < p <= 50 and abs(p * 4 - round(p * 4)) < 1e-7 and abs(n - round(n)) < 1e-9 and 1 <= n <= 100


def table_round(v):
    """A factor as printed in the interest tables: 5 significant digits (10.380, 1.3469), but factors below 1 keep
    5 DECIMALS (0.01933, not 0.019333) - this is what reproduces the slide / answer-key values."""
    return float("%.5g" % v) if abs(v) >= 1 else round(v, 5)


def _t(v, i, n):
    if TBL[0]:
        if table_ok(i, n):
            return table_round(v)
        MISS[0] = True
    return v


def FP(i, n): return _t((1 + i) ** n, i, n)
def PF(i, n): return _t((1 + i) ** (-n), i, n)
def AF(i, n): return _t(1.0 / n if i == 0 else i / ((1 + i) ** n - 1), i, n)
def FA(i, n): return _t(float(n) if i == 0 else ((1 + i) ** n - 1) / i, i, n)
def AP(i, n): return _t(1.0 / n if i == 0 else i * (1 + i) ** n / ((1 + i) ** n - 1), i, n)
def PA(i, n): return _t(float(n) if i == 0 else ((1 + i) ** n - 1) / (i * (1 + i) ** n), i, n)
def AG(i, n): return _t((n - 1) / 2.0 if i == 0 else 1.0 / i - n / ((1 + i) ** n - 1), i, n)
def I0(i, g): return (1 + i) / (1 + g) - 1


def FPz(i, n): return 1.0 if n == 0 else FP(i, n)
def PFz(i, n): return 1.0 if n == 0 else PF(i, n)


def mv(i, n):
    """Factor that moves a value n periods LATER (n > 0, F/P) or EARLIER (n < 0, P/F)."""
    return FPz(i, n) if n >= 0 else PF(i, -n)


def PAg(i, g, n):
    """(P/A, g, i, N): geometric gradient to present worth."""
    z = I0(i, g)
    if abs(z) < 1e-12:
        return n / (1 + g)
    return PA(z, n) / (1 + g)


def irr(flows, lo=-0.95, hi=5.0):
    """Rate where NPV = 0 (first sign change found by scanning), or None."""
    def npv(r):
        return sum(c / (1 + r) ** t for t, c in enumerate(flows))
    steps = 6000
    prev_r, prev_v = lo, npv(lo)
    for k in range(1, steps + 1):
        r = lo + (hi - lo) * k / steps
        try:
            val = npv(r)
        except ZeroDivisionError:
            continue
        if prev_v == 0:
            return prev_r
        if prev_v * val < 0:
            a, b = prev_r, r
            for _ in range(100):
                m = (a + b) / 2
                if npv(a) * npv(m) <= 0:
                    b = m
                else:
                    a = m
            return (a + b) / 2
        prev_r, prev_v = r, val
    return None
