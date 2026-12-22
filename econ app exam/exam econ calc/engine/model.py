class InputError(Exception):
    """Raised by a calculator to show a plain-English message instead of a generic one."""


class Out:
    def __init__(self, style, label="", value=""):
        self.style, self.label, self.value = style, label, value
        self.tv = None      # the same answer computed the OTHER way (filled in automatically)
        self.tlabel = ""    # "with table factors" or "with equations"


def K(label, value): return Out("key", label, value)
def O(label, value): return Out("norm", label, value)
def N(text): return Out("note", text)
def H(text): return Out("head", text)


class Field:
    """kind: num | pct | list | plist | choice"""

    def __init__(self, key, label, default="", kind="num", opts=None, hint="", wide=False, cont=False):
        self.key, self.label, self.default = key, label, default
        self.kind, self.opts, self.hint = kind, opts or [], hint
        self.wide, self.cont = wide, cont   # wide = full-width box; cont = convert with e^r-1 in continuous mode


class Calc:
    def __init__(self, cat, title, desc, fields, fn, formula="", note="", active=None, kw="", notable=False,
                 contbtn=False):
        self.cat, self.title, self.desc = cat, title, desc
        self.fields, self.fn = fields, fn
        self.formula, self.note, self.active, self.kw = formula, note, active, kw
        self.notable = notable   # True = skip the automatic equation-vs-table second pass
        self.contbtn = contbtn   # True = show the "Continuous compounding" button on this screen only


CALCS = []


def reg(*a, **k):
    CALCS.append(Calc(*a, **k))
