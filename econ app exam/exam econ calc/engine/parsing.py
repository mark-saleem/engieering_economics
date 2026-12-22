import ast
import operator
import re


_OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
        ast.Div: operator.truediv, ast.Pow: operator.pow,
        ast.USub: operator.neg, ast.UAdd: operator.pos}


def _ev(n):
    if isinstance(n, ast.Expression):
        return _ev(n.body)
    if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)):
        return float(n.value)
    if isinstance(n, ast.BinOp) and type(n.op) in _OPS:
        return _OPS[type(n.op)](_ev(n.left), _ev(n.right))
    if isinstance(n, ast.UnaryOp) and type(n.op) in _OPS:
        return _OPS[type(n.op)](_ev(n.operand))
    raise ValueError("bad expression")


def parse_num(s):
    s = s.strip().replace("$", "").replace("%", "").replace("^", "**").replace(",", "")
    if not s:
        raise ValueError("empty")
    return float(_ev(ast.parse(s, mode="eval")))


def parse_list(s):
    s = s.strip()
    sep = r"[,;]" if re.search(r"[,;]", s) else r"\s+"      # commas win, so "1.5 * 4, 2" is two numbers; no commas -> spaces
    parts = [p for p in re.split(sep, s) if p.strip()]
    return [parse_num(p) for p in parts]
