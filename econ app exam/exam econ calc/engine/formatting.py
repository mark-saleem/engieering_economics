def money(x): return ("-$%s" % format(abs(x), ",.2f")) if x < 0 else "$" + format(x, ",.2f")
def fac(x): return "%.5f" % x
def pc(x, d=4): return "%.*f%%" % (d, x * 100)
def num(x, d=4): return format(x, ",.%df" % d)
