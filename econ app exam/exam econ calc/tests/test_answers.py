"""Checks every question's answer against an independent brute-force calculation (explicit cash flows,
month-by-month simulation) or against the printed quiz answer key.   Run:  python tests/test_answers.py"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import questions                      # noqa: E402
from engine.session import Session, set_table_mode   # noqa: E402

Q = {(q.group, q.label): q for q in questions.QUESTIONS}


def numbers(res):
    vals = []
    for o in res.outs:
        for s in (o.value, o.tv):
            if s:
                vals += [float(x.replace(",", "")) for x in re.findall(r"-?\d[\d,]*\.?\d*", str(s)) if x.replace(",", "").replace(".", "").replace("-", "")]
    return vals


def has(res, want, tol):
    return any(abs(v - want) <= max(tol * abs(want), 0.006) for v in numbers(res))


def pw(cf, f):
    return sum(c * f(k) for k, c in enumerate(cf))


def brute():
    e = {}
    e[("Assignment 1", "Problem 1")] = [100000 * 1.015 ** 20]
    e[("Assignment 1", "Problem 3")] = [1e6 / (1 + .052 / 52) ** (52 * 30)]
    e[("Assignment 2", "Problem 4")] = [sum(c * 1.05 ** (4 - k) for k, c in enumerate([8000, 0, 20000, -20000, 0, -20000, 25000]))]
    cf = [-20000, 40000, 0, 40000, 0, 0, 0, -20000, 50000]
    rt = [.03, .03, .03, .05, .05, .07, .07, .07]
    v = 0
    for k, c in enumerate(cf):
        f = 1.0
        if k <= 5:
            for j in range(k, 5):
                f *= 1 + rt[j]
            v += c * f
        else:
            for j in range(5, k):
                f *= 1 + rt[j]
            v += c / f
    e[("Assignment 2", "Problem 5")] = [v]
    e[("Assignment 3", "Problem 1")] = [(25000 - 10000 * 1.03 ** 5) / sum(1.03 ** (5 - k) for k in range(1, 6))]
    e[("Assignment 3", "Problem 2")] = [sum(50000 / 1.05 ** k for k in range(1, 6)) + sum(70000 / 1.05 ** k for k in range(6, 11))]
    e[("Assignment 3", "Problem 3")] = [sum(60000 / 1.05 ** k for k in range(6, 21))]
    e[("Assignment 3", "Problem 4")] = [sum(50000 / 1.06 ** k for k in range(1, 11)) + 80000 / 1.06 ** 10]
    e[("Assignment 3", "Problem 5")] = [sum(30000 / 1.05 ** k for k in range(18, 22)) / sum(1 / 1.05 ** k for k in range(1, 11))]
    e[("Assignment 4", "Problem 2")] = [800000 * .05 / (1 - 1.05 ** -15), 47592.77]
    e[("Assignment 4", "Problem 3")] = [5000 * .015 * sum(1 / 1.02 ** k for k in range(26)) + 5000 / 1.02 ** 25]
    e[("Assignment 4", "Problem 4")] = [sum((12000 - 2000 * k) / 1.1 ** (k + 1) for k in range(5))]
    e[("Assignment 4", "Problem 5")] = [sum((5000 + 1000 * k) / 1.1 ** (k + 1) for k in range(25)) / 1e5]
    e[("Assignment 5", "Problem 1")] = [(500000 * .08 * 1.08 ** 5 - 100000 * .08) / (1.08 ** 5 - 1)]
    e[("Assignment 5", "Problem 2")] = [116e6, (116e6) * .05 / (1 - 1.05 ** -15)]
    e[("Assignment 5", "Problem 3")] = [sum(5000 * 1.03 ** (k - 1) / 1.01 ** k for k in range(1, 21))]
    e[("Assignment 5", "Problem 4")] = [sum(10000 * 1.1 ** (k - 1) * 1.15 ** (10 - k) for k in range(1, 11))]
    b = 3000.0
    for t in range(1, 61):
        b = b * 1.005 + 200 - (10 + t - 1)
        if t % 6 == 0:
            b += 3000
    e[("Assignment 5", "Problem 5")] = [b]
    return e


KEYS = {   # printed answer keys from the quizzes (TABLE mode where the key was made with tables)
    ("Quiz 1", "Question 1"): [23376.16], ("Quiz 1", "Question 2"): [33824.57],
    ("Quiz 2", "Question 2"): [4475.56], ("Quiz 3", "Question 1"): [142623.28],
    ("Quiz 3", "Question 2"): [81468.0], ("Quiz 4", "Question 2"): [5690.10],
    ("Quiz 5", "Question 1"): [130935.5], ("Quiz 5", "Question 2"): [2603173.8, 239739.2],
}

# Printed answer keys checked CLOSELY: (group, label, table mode?, label of the answer line, key value, allowed error).
# These are the keys that used to be off by a few dollars in TABLE mode.
STRICT = [
    ("Quiz 1", "Question 1", False, "Present amount", 23376.16, 0.005),
    ("Quiz 1", "Question 2", False, "Future amount", 33824.57, 0.005),
    ("Quiz 2", "Question 1", False, "d as a decimal", 0.109101, 5e-7),
    ("Quiz 2", "Question 2", False, "Net sum at time T", 4475.56, 0.005),
    ("Quiz 3", "Question 1", True, "Net sum at time T = 2", 142623.28, 0.005),
    ("Quiz 3", "Question 1", True, "Net sum at time T = 55", 1893298.30, 0.005),
    ("Quiz 3", "Question 2", True, "Capital recovery cost", 81468.0, 0.5),
    ("Quiz 4", "Question 1", True, "Planned payment", 86842.0, 0.5),
    ("Quiz 4", "Question 1", True, "Number of payments needed", 12, 0),
    ("Quiz 4", "Question 1", True, "Last payment", 54791.44, 0.05),
    ("Quiz 4", "Question 2", True, "Bond present worth", 5690.10, 0.005),
    ("Quiz 5", "Question 1", True, "Capital recovery cost", 130935.5, 0.06),
    ("Quiz 5", "Question 2", True, "Accumulated amount", 2603173.8, 0.06),
    ("Quiz 5", "Question 2", True, "First withdrawal", 239739.2, 0.06),
]


def strict():
    bad = 0
    for g, l, table, label, want, tol in STRICT:
        set_table_mode(table)
        res = Session(Q[(g, l)].calc, Q[(g, l)]).evaluate()
        got = None
        for o in res.outs:
            if o.label.startswith(label):
                got = float(o.value.replace("$", "").replace(",", "").replace("%", ""))
                break
        if got is None or abs(got - want) > tol:
            bad += 1
            print("STRICT FAIL %s %s (%s): got %s, key %s" % (g, l, "tables" if table else "equations", got, want))
    set_table_mode(False)
    print("%d strict answer-key checks, %d failed" % (len(STRICT), bad))
    return bad


def run():
    fails, n = 0, 0
    for label, table in (("equations", False), ("tables", True)):
        set_table_mode(table)
        for key, want in list(brute().items()) + list(KEYS.items()):
            res = Session(Q[key].calc, Q[key]).evaluate()
            for w in want:
                n += 1
                # either mode shows the other mode's value too, so one pass covers both
                if not has(res, w, 2e-4):
                    fails += 1
                    print("FAIL (%s) %s %s: expected %.2f" % (label, key[0], key[1], w))
        for q in questions.QUESTIONS:
            r = Session(q.calc, q).evaluate()
            n += 1
            if r.err:
                fails += 1
                print("ERROR (%s) %s %s: %s" % (label, q.group, q.label, r.err))
    set_table_mode(False)
    print("%d checks, %d failed" % (n, fails))
    return fails


# Table-mode values printed on the lecture slides: (calculator, field values, answer line, slide value, allowed error)
SLIDES = [
    ("Loan Payment + Schedule", {}, "Payment per period", 966.50, 0.005),
    ("Bond Price", {"face": 5000, "cr": 6, "m": 4, "yrs": 9, "mr": 8, "first": "Now"}, "Bond present worth", 4450.08, 0.02),
    ("Bond Price", {"face": 5000, "cr": 6, "m": 4, "yrs": 9, "mr": 8, "first": "End"}, "Bond present worth", 4362.76, 0.02),
    ("Annuity: A, F or P", {"solve": "A given P", "P": 250000, "i": 8, "N": 6}, "Payment each period", 54080, 1.0),
    ("Maximum Price to Pay", {}, "Maximum price", 583127, 1.0),
    ("Capital Recovery Cost", {"P": 71000, "S": 8000, "N": 5, "i": 15}, "Capital recovery cost", 19994, 1.0),
    ("Annuity Segments, Value at Time T", {"amts": "50000,70000", "ss": "1,6", "es": "5,10", "Ts": "0"}, "PW at t = 0", 453935.52, 0.02),
    ("Compare Two Alternatives (PW / AW)", {}, "PW of Alternative 1", -59042.84, 0.02),
    ("Compare Two Alternatives (PW / AW)", {}, "PW of Alternative 2", -56073.28, 0.02),
    ("PW of a Project (accept / reject)", {}, "Present worth  PW", 79187, 1.0),
    ("Weekday Deposits, Daily Interest", {}, "Total saved", 1592.56, 0.02),
]


def slides():
    from engine.model import CALCS
    by = {c.title: c for c in CALCS}
    bad = 0
    for title, vals, label, want, tol in SLIDES:
        set_table_mode(True)
        s = Session(by[title])
        for k, v in vals.items():
            fl = [f for f in by[title].fields if f.key == k][0]
            if fl.kind == "choice":
                s.choice[k] = [j for j, o in enumerate(fl.opts) if o.startswith(v)][0]
            else:
                s.text[k] = str(v)
        res = s.evaluate()
        got = next((float(o.value.replace("$", "").replace(",", "")) for o in res.outs if o.label.startswith(label)), None)
        if got is None or abs(got - want) > tol:
            bad += 1
            print("SLIDE FAIL %s / %s: got %s, slide %s" % (title, label, got, want))
    set_table_mode(False)
    print("%d slide table checks, %d failed" % (len(SLIDES), bad))
    return bad


if __name__ == "__main__":
    sys.exit(1 if (run() + strict() + slides()) else 0)
