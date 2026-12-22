"""One open calculator screen, with no GUI code: field text in, a Result out."""
from engine import finance as fin
from engine.finance import TBL, MISS, TABLE_MODE
from engine.model import InputError, N
from engine.parsing import parse_num, parse_list


class Result:
    def __init__(self):
        self.outs, self.table, self.diag = [], None, None
        self.err = None
        self.banner = None      # extra note shown above the answers (table mode, missing rates)
        self.active = None      # set of active field keys, or None = all


def set_table_mode(on):
    TABLE_MODE[0] = bool(on)


def table_mode():
    return TABLE_MODE[0]


class Session:
    def __init__(self, calc, question=None):
        self.calc, self.question = calc, question
        self.cont = False
        self.reset()

    def reset(self):
        pre = self.question.preset if self.question else {}
        self.text, self.choice = {}, {}
        for fl in self.calc.fields:
            if fl.kind == "choice":
                idx = 0
                if fl.key in pre:
                    for j, o in enumerate(fl.opts):
                        if o == pre[fl.key] or o.startswith(str(pre[fl.key])):
                            idx = j
                            break
                self.choice[fl.key] = idx
            else:
                self.text[fl.key] = str(pre.get(fl.key, fl.default))
        self.cont = False

    def choice_values(self):
        return {fl.key: fl.opts[self.choice[fl.key]] for fl in self.calc.fields if fl.kind == "choice"}

    def active_keys(self):
        v = dict(self.choice_values())
        v["_cont"] = self.cont
        try:
            return self.calc.active(v) if self.calc.active else None
        except Exception:
            return None

    def evaluate(self):
        c, res = self.calc, Result()
        v = dict(self.choice_values())
        v["_cont"] = self.cont
        res.active = self.active_keys()
        bad = []
        for fl in c.fields:
            if fl.kind == "choice":
                continue
            if res.active is not None and fl.key not in res.active:
                v[fl.key] = [] if fl.kind in ("list", "plist") else 0.0
                continue
            try:
                t = self.text[fl.key]
                if fl.kind == "list":
                    v[fl.key] = parse_list(t)
                elif fl.kind == "plist":
                    v[fl.key] = [x / 100.0 for x in parse_list(t)]
                elif fl.kind == "pct":
                    v[fl.key] = parse_num(t) / 100.0
                else:
                    v[fl.key] = parse_num(t)
            except Exception:
                bad.append(fl.key)
                if res.err is None:
                    res.err = "Can't read the value for:  " + fl.label
        res.bad_fields = bad
        if bad:
            return res
        try:
            TBL[0], MISS[0] = TABLE_MODE[0], False
            out = c.fn(v)
            missed = MISS[0]
            TBL[0] = False
            res.outs, res.table = out[0], out[1]
            res.diag = out[2] if len(out) > 2 else None
            if not c.notable:
                self._other_way(v, res)
                if TABLE_MODE[0] and missed:
                    res.banner = ("TABLE mode: this rate or N is not in the printed tables for some factors "
                                  "(tables use rates in steps of 0.25% and N = 1 to 100), "
                                  "so the exact formula was used for those.")
        except InputError as e:
            res.err, res.outs, res.table, res.diag = str(e), [], None, None
        except ZeroDivisionError:
            res.err, res.outs, res.table, res.diag = ("Division by zero - check the inputs (a rate or N of 0?)", [], None, None)
        except (ValueError, OverflowError):
            res.err, res.outs, res.table, res.diag = ("These inputs have no valid answer - check them.", [], None, None)
        except Exception as e:  # never crash the exam
            res.err, res.outs, res.table, res.diag = ("Error: %s" % e, [], None, None)
        finally:
            TBL[0] = False
        return res

    def _other_way(self, v, res):
        TBL[0], MISS[0] = not TABLE_MODE[0], False
        try:
            other = self.calc.fn(v)[0]
        except Exception:
            other = []
        finally:
            TBL[0] = False
        label = "with equations" if TABLE_MODE[0] else "with table factors"
        if len(other) == len(res.outs):
            for o, ot in zip(res.outs, other):
                if o.style in ("key", "norm") and ot.label == o.label and ot.value != o.value:
                    o.tv, o.tlabel = ot.value, label
