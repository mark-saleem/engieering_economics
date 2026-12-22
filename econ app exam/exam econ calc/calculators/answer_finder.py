import math
from engine.finance import AF, AG, AP, FA, FP, I0, MISS, PA, PAg, PF, TBL
from engine.formatting import fac, money, num, pc
from engine.model import Field, H, K, N, O, reg


FUNS = {"FP": FP, "PF": PF, "AF": AF, "FA": FA, "AP": AP, "PA": PA, "AG": AG}

FLBL = {"FP": "F/P", "PF": "P/F", "AF": "A/F", "FA": "F/A", "AP": "A/P", "PA": "P/A", "AG": "A/G"}

MSET = (2, 4, 12, 52, 365)

def _ps(i):
    s = ("%.4f" % (i * 100)).rstrip("0").rstrip(".")
    return (s or "0") + "%"

def _fn(x):
    if x == 0:
        return "0"
    d = max(0, 4 - int(math.floor(math.log10(abs(x)))))
    return "%.*f" % (min(d, 8), x)

def _astr(a):
    return ("{:,.4f}".format(a)).rstrip("0").rstrip(".")

def _valstr(kind, x):
    return {"$": money, "%": lambda z: pc(z, 4), "n": num, "f": _fn}[kind](x)

def _cv(kind, x):
    return x * 100.0 if kind == "%" else x

def mk(parts):
    """Recipe from parts [(sign, amount, [(factor, i, n), ...]), ...]; fn(txt) -> (value, text or None)."""
    def fn(txt):
        tot, s1, s2 = 0.0, [], []
        for k, (sg, amt, fl) in enumerate(parts):
            prod = amt
            fsym = fnu = ""
            for nm, i, n in fl:
                f = FUNS[nm](i, n)
                prod *= f
                if txt:
                    fsym += "(%s,%s,%g)" % (FLBL[nm], _ps(i), n)
                    fnu += "(%s)" % _fn(f)
            tot += sg * prod
            if txt:
                eff = sg if amt >= 0 else -sg
                sgn = ("-" if eff < 0 else "") if k == 0 else (" - " if eff < 0 else " + ")
                s1.append(sgn + money(abs(amt)) + fsym)
                s2.append(sgn + money(abs(amt)) + fnu)
        return tot, (("%s = %s = %s" % ("".join(s1), "".join(s2), money(tot))) if txt else None)
    return fn

def _cu(val, text):
    """Formula-only recipe (no table factors): val() -> number, text(x) -> string."""
    def fn(txt):
        x = val()
        return x, (text(x) if txt else None)
    return fn

def _facfn(nm, i, n):
    def fn(txt):
        x = FUNS[nm](i, n)
        return x, ("(%s,%s,%g) = %s" % (FLBL[nm], _ps(i), n, _fn(x)) if txt else None)
    return fn

def _geo(X, i, g, n, fut):
    def fn(txt):
        z = I0(i, g)
        f = PAg(i, g, n)
        x = X * f * (FP(i, n) if fut else 1.0)
        if not txt:
            return x, None
        return x, "i° = (1+i)/(1+g) - 1 = %s ;  (P/A,g,i,N) = (P/A,i°,N)/(1+g) = %s ;  %s = %s" % (
            pc(z, 4), fac(f), "F = A(P/A,g,i,N)(F/P,i,N)" if fut else "P = A(P/A,g,i,N)", money(x))
    return fn

def finder_recipes(am, rs, ns, pairs_ok, triples_ok):
    R = []

    def add(kind, title, fn):
        R.append((kind, title, fn))

    ints = [int(n) for n in ns if n == int(n) and n > 1]
    ms = sorted(set(MSET) | set(ints))

    def ctx(i, n):
        return "@%s, N=%g" % (_ps(i), n)

    # ---- rate conversions
    for r in rs:
        for m in ms:
            add("%", "Effective rate from nominal %s, m=%d" % (_ps(r), m),
                _cu(lambda r=r, m=m: (1 + r / m) ** m - 1,
                    lambda x, r=r, m=m: "i_e = (1 + r/m)^m - 1 = (1 + %s/%d)^%d - 1 = %s" % (_ps(r), m, m, pc(x, 4))))
            add("%", "Nominal rate from effective %s, m=%d" % (_ps(r), m),
                _cu(lambda r=r, m=m: m * ((1 + r) ** (1.0 / m) - 1),
                    lambda x, r=r, m=m: "r = m[(1+i_e)^(1/m) - 1] = %d[(1 + %s)^(1/%d) - 1] = %s" % (m, _ps(r), m, pc(x, 4))))
        add("%", "Continuous: effective rate from nominal %s" % _ps(r),
            _cu(lambda r=r: math.exp(r) - 1, lambda x, r=r: "i_e = e^r - 1 = e^%s - 1 = %s" % (_ps(r), pc(x, 4))))
        add("%", "Continuous: nominal rate from effective %s" % _ps(r),
            _cu(lambda r=r: math.log(1 + r), lambda x, r=r: "r = ln(1 + i_e) = ln(1 + %s) = %s" % (_ps(r), pc(x, 4))))
        add("n", "Doubling time, compound @%s" % _ps(r),
            _cu(lambda r=r: math.log(2) / math.log(1 + r), lambda x, r=r: "N = ln2 / ln(1+i) = %s" % num(x)))
        for m, k in ((2, 1), (4, 1), (12, 1), (4, 2), (12, 4), (12, 2), (12, 6), (365, 52)):
            add("%", "Rate per payment period: r=%s, m=%d, k=%d" % (_ps(r), m, k),
                _cu(lambda r=r, m=m, k=k: (1 + r / m) ** (m / float(k)) - 1,
                    lambda x, r=r, m=m, k=k: "i = (1 + r/m)^(m/k) - 1 = (1 + %s/%d)^(%d/%d) - 1 = %s" % (_ps(r), m, m, k, pc(x, 4))))
        for g in rs:
            if g != r:
                add("%", "Growth-adjusted rate i° (i=%s, g=%s)" % (_ps(r), _ps(g)),
                    _cu(lambda r=r, g=g: I0(r, g),
                        lambda x, r=r, g=g: "i° = (1+i)/(1+g) - 1 = (1+%s)/(1+%s) - 1 = %s" % (_ps(r), _ps(g), pc(x, 5))))

    # ---- the factors themselves
    for i in rs:
        for n in ns:
            for nm in FUNS:
                add("f", "Factor (%s, %s, N=%g)" % (FLBL[nm], _ps(i), n), _facfn(nm, i, n))

    # ---- one dollar amount
    SINGLE = (("F given P", ("FP",)), ("P given F", ("PF",)), ("A given F", ("AF",)), ("F given A", ("FA",)),
              ("A given P", ("AP",)), ("P given A", ("PA",)), ("A given G", ("AG",)),
              ("P given G", ("AG", "PA")), ("F given G", ("AG", "FA")))
    for X in am:
        xs = money(X)
        for i in rs:
            add("$", "Capitalized value A/i  [%s @%s]" % (xs, _ps(i)),
                _cu(lambda X=X, i=i: X / i, lambda x, X=X, i=i: "P = A/i = %s / %s = %s" % (money(X), _ps(i), money(x))))
            for n in ns:
                c = ctx(i, n)
                for lab, fl in SINGLE:
                    add("$", "%s  [%s %s]" % (lab, xs, c), mk([(1, X, [(nm, i, n) for nm in fl])]))
                add("$", "Simple interest F=P(1+iN)  [%s %s]" % (xs, c),
                    _cu(lambda X=X, i=i, n=n: X * (1 + i * n),
                        lambda x, X=X, i=i, n=n: "F = P(1 + iN) = %s(1 + %s x %g) = %s" % (money(X), _ps(i), n, money(x))))
                for k in ns:
                    if k != n:
                        add("$", "P given A, %g payments after a delay of %g  [%s @%s]" % (n, k, xs, _ps(i)),
                            mk([(1, X, [("PA", i, n), ("PF", i, k)])]))
                for g in rs:
                    if g != i:
                        add("$", "P, geometric gradient  [A=%s, i=%s, g=%s, N=%g]" % (xs, _ps(i), _ps(g), n), _geo(X, i, g, n, False))
                        add("$", "F, geometric gradient  [A=%s, i=%s, g=%s, N=%g]" % (xs, _ps(i), _ps(g), n), _geo(X, i, g, n, True))
            for k in ns:
                for N_ in ns:
                    if k < N_ and k == int(k) and N_ == int(N_) and int(N_) % int(k) == 0:
                        add("$", "F, payment every %g periods for %g  [%s @%s]" % (k, N_, xs, _ps(i)),
                            mk([(1, X, [("AF", i, k), ("FA", i, N_)])]))
                        add("$", "PW, payment every %g periods for %g  [%s @%s]" % (k, N_, xs, _ps(i)),
                            mk([(1, X, [("AF", i, k), ("PA", i, N_)])]))

    # ---- two amounts
    if pairs_ok:
        PAIRS = (
            ("PW: first cost %s, annual benefit %s %s", lambda X, Y, i, n: [(-1, X, []), (1, Y, [("PA", i, n)])]),
            ("AW: first cost %s, annual benefit %s %s", lambda X, Y, i, n: [(-1, X, [("AP", i, n)]), (1, Y, [])]),
            ("Capital recovery: price %s, salvage %s %s", lambda X, Y, i, n: [(1, X, [("AP", i, n)]), (-1, Y, [("AF", i, n)])]),
            ("Max price: savings %s/yr, salvage %s %s", lambda X, Y, i, n: [(1, X, [("PA", i, n)]), (1, Y, [("PF", i, n)])]),
        )
        for a in range(len(am)):
            for b in range(len(am)):
                if a == b:
                    continue
                X, Y = am[a], am[b]
                xs, ys = money(X), money(Y)
                for i in rs:
                    for n in ns:
                        for lab, bld in PAIRS:
                            add("$", lab % (xs, ys, ctx(i, n)), mk(bld(X, Y, i, n)))
                    add("$", "Perpetuity + first cost: %s + %s / %s" % (ys, xs, _ps(i)),
                        _cu(lambda X=X, Y=Y, i=i: Y + X / i,
                            lambda x, X=X, Y=Y, i=i: "PW = first cost + A/i = %s + %s/%s = %s" % (money(Y), money(X), _ps(i), money(x))))
                    add("n", "Periods N from P=%s, F=%s @%s" % (xs, ys, _ps(i)),
                        _cu(lambda X=X, Y=Y, i=i: math.log(Y / X) / math.log(1 + i),
                            lambda x, X=X, Y=Y, i=i: "N = ln(F/P)/ln(1+i) = %s" % num(x)))
                for n in ns:
                    add("%", "Rate i from P=%s, F=%s, N=%g" % (xs, ys, n),
                        _cu(lambda X=X, Y=Y, n=n: (Y / X) ** (1.0 / n) - 1,
                            lambda x, X=X, Y=Y, n=n: "i = (F/P)^(1/N) - 1 = (%s/%s)^(1/%g) - 1 = %s" % (money(Y), money(X), n, pc(x, 4))))
                    add("$", "Straight-line depreciation per year (P=%s, S=%s, N=%g)" % (xs, ys, n),
                        _cu(lambda X=X, Y=Y, n=n: (X - Y) / n,
                            lambda x, X=X, Y=Y, n=n: "D = (P - S)/N = (%s - %s)/%g = %s" % (money(X), money(Y), n, money(x))))
                    add("%", "Declining-balance rate d (P=%s, S=%s, N=%g)" % (xs, ys, n),
                        _cu(lambda X=X, Y=Y, n=n: 1 - (Y / X) ** (1.0 / n),
                            lambda x, X=X, Y=Y, n=n: "d = 1 - (S/P)^(1/N) = %s" % pc(x, 4)))

    # ---- three amounts
    if triples_ok:
        TRIPS = (
            ("PW: first cost %s, annual benefit %s, salvage %s %s",
             lambda X, Y, Z, i, n: [(-1, X, []), (1, Y, [("PA", i, n)]), (1, Z, [("PF", i, n)])]),
            ("AW: first cost %s, annual benefit %s, salvage %s %s",
             lambda X, Y, Z, i, n: [(-1, X, [("AP", i, n)]), (1, Y, []), (1, Z, [("AF", i, n)])]),
            ("PW: first cost %s, benefit %s/yr, cost %s/yr %s",
             lambda X, Y, Z, i, n: [(-1, X, []), (1, Y, [("PA", i, n)]), (-1, Z, [("PA", i, n)])]),
            ("AW: first cost %s, benefit %s/yr, cost %s/yr %s",
             lambda X, Y, Z, i, n: [(-1, X, [("AP", i, n)]), (1, Y, []), (-1, Z, [])]),
        )
        L = len(am)
        for a in range(L):
            for b in range(L):
                for d in range(L):
                    if a == b or a == d or b == d:
                        continue
                    X, Y, Z = am[a], am[b], am[d]
                    for i in rs:
                        for n in ns:
                            for lab, bld in TRIPS:
                                add("$", lab % (money(X), money(Y), money(Z), ctx(i, n)), mk(bld(X, Y, Z, i, n)))

    # ---- the amounts as a cash-flow stream
    if 2 <= len(am) <= 12:
        for i in rs:
            parts = [(1, c, [("PF", i, t)] if t > 0 else []) for t, c in enumerate(am)]
            add("$", "PW of your amounts as cash flows at t=0,1,2,... @%s" % _ps(i), mk(parts))
    return R

def c_finder(v):
    base = list(v["rates"])[:6]
    am = list(v["am"])[:8]
    ns = [n for n in v["ns"] if n > 0][:6]
    ans = [a for a in v["ans"] if a != 0][:12]
    tol = (abs(v["tol"]) or 2.0) / 100.0
    rs, notes = list(base), []
    if v["split"].startswith("Yes") and len(base) <= 3:
        rs += [r / m for r in base for m in MSET]
        notes.append("Also tried each rate split as r/2, r/4, r/12, r/52 and r/365 (nominal rate -> rate per period).")
    if v["contx"].startswith("Yes"):
        rs += [math.exp(r) - 1 for r in base]
        notes.append("Also tried continuous compounding: i = e^r - 1 for each rate.")
    seen, uniq = set(), []
    for r in rs:
        key = round(r, 12)
        if key not in seen:
            seen.add(key)
            uniq.append(r)
    rs = uniq[:24]
    est = max(1, len(rs) * len(ns))
    k2 = len(am) * (len(am) - 1)
    k3 = k2 * max(0, len(am) - 2)
    recs = finder_recipes(am, rs, ns, k2 * est * 5 <= 60000, k3 * est * 4 <= 40000)
    outs = [O("Calculations tried", "{:,}".format(len(recs))), O("A choice matches if within", "%g%%" % (tol * 100))]
    outs += [N(t) for t in notes]
    if not ans:
        outs.append(N("Type the answer choices from the question in 'Answer choices' and this lists which of them your numbers can produce."))
        return outs, None
    hits = [[] for _ in ans]
    try:
        for idx, (kind, title, fn) in enumerate(recs):
            vals = []
            for mode in (False, True):
                TBL[0], MISS[0] = mode, False
                try:
                    x = fn(False)[0]
                    good = math.isfinite(x) and not (mode and MISS[0])
                except Exception:
                    x, good = None, False
                vals.append(x if good else None)
            ve, vt = vals
            if ve is None and vt is None:
                continue
            for ai, a in enumerate(ans):
                modes, best, cv0 = [], None, 0.0
                for tag, x in (("eq", ve), ("tb", vt)):
                    if x is None or (tag == "tb" and ve is not None and x == ve):
                        continue
                    cv = _cv(kind, x)
                    d = abs(abs(cv) - abs(a)) / abs(a)
                    if d <= tol:
                        modes.append(tag)
                        if best is None or d < best:
                            best, cv0 = d, cv
                if modes:
                    hits[ai].append((best, idx, modes, (cv0 < 0) != (a < 0), ve, vt))
        for ai, a in enumerate(ans):
            hs = sorted(hits[ai])
            outs.append(H("Choice %d:  %s    (%d match%s)" % (ai + 1, _astr(a), len(hs), "" if len(hs) == 1 else "es")))
            if not hs:
                outs.append(N("Nothing from these numbers lands within the window. Check that every rate, N and dollar amount "
                              "from the question is entered (or try 'Also try nominal splits')."))
                continue
            for rank, (d, idx, modes, flip, ve, vt) in enumerate(hs[:10]):
                kind, title, fn = recs[idx]
                te = tt = None
                TBL[0], MISS[0] = False, False
                try:
                    ve, te = fn(True)
                except Exception:
                    ve = None
                TBL[0], MISS[0] = True, False
                try:
                    vt, tt = fn(True)
                except Exception:
                    vt = None
                miss = MISS[0]
                TBL[0] = False
                shown = ve if ve is not None else vt
                val = _valstr(kind, shown)
                same = vt is not None and ve is not None and abs(vt - ve) <= 1e-12 * max(1.0, abs(ve))
                if vt is not None and not miss and not same and ve is not None:
                    val += "  |  table " + _valstr(kind, vt)
                outs.append((K if rank == 0 else O)(title + ("  (sign differs)" if flip else ""), val))
                if te is not None:
                    outs.append(N("Equation:  %s     [%.2f%% off]" % (te, abs(abs(_cv(kind, ve)) - abs(a)) / abs(a) * 100)))
                if vt is None or miss:
                    outs.append(N("Table:  not applicable (formula only, or this rate / N is not in the printed tables)"))
                elif same:
                    outs.append(N("Table:  same value as the equation"))
                else:
                    outs.append(N("Table:  %s     [%.2f%% off]" % (tt, abs(abs(_cv(kind, vt)) - abs(a)) / abs(a) * 100)))
            if len(hs) > 10:
                outs.append(N("... and %d more within the window (closest 10 shown)." % (len(hs) - 10)))
    finally:
        TBL[0] = False
    return outs, None

reg("Answer Finder", "Answer Finder (multiple choice)", "Enter every number you were given + the answer choices; see which choices your numbers can make",
    [Field("rates", "Rates given (% list): interest, growth, nominal...", "15", "plist", wide=True,
           hint="Percent numbers, e.g. 8, 3, 6/12. Used as i, g or r."),
     Field("am", "Dollar amounts given (list): P, F, A, G, S, costs...", "28000, 5000, 3000", "list", wide=True,
           hint="No thousands commas: type 25094, not 25,094. Negative numbers are fine."),
     Field("ns", "Periods given (list): N, k, years, payments per year...", "10", "list", wide=True),
     Field("ans", "Answer choices (list)", "-2164, 25094, 5800, 12000", "list", wide=True,
           hint="Type every choice. Rates answers go in percent (27.11 for 27.11%)."),
     Field("tol", "Count a choice as matched if within (%)", "2", "pct",
           hint="Enter percentage points: 2 means a 2% relative tolerance."),
     Field("split", "Also try nominal splits (r/12, r/4...)", opts=["No", "Yes"], kind="choice"),
     Field("contx", "Also try continuous compounding (e^r - 1)", opts=["No", "Yes"], kind="choice")],
    c_finder,
    "Tries factors, P/F/A/G conversions, PW / AW with salvage, capital recovery, perpetuities, geometric gradients, "
    "non-standard annuities, effective / nominal / continuous rates and i from P and F.",
    "Each match shows the EQUATION value and the TABLE value (factors rounded like the printed Appendix A tables). "
    "Table values only appear when the rate is a table rate (multiples of 0.25%) and N is 1 to 100. "
    "Defaults = Margaret's project: -2,164 is the PW and 25,094 is 5,000(P/A,15%,10).",
    notable=True, kw="answer finder multiple choice check solver which options within 2 percent")
