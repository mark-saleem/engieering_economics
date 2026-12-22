"""Menu search: which calculators and which questions match what was typed."""
import re

from engine.model import CALCS
from questions.registry import QUESTIONS


def search(query):
    q = query.lower().strip()
    if not q:
        return list(CALCS), list(QUESTIONS)
    words = q.split()
    cs = [c for c in CALCS if all(w in (c.title + " " + c.desc + " " + c.kw + " " + c.cat).lower() for w in words)]
    grp = re.match(r"^(assignment|quiz)\s*(\d)\b\s*(.*)$", q)   # "quiz 4", "assignment 2 problem 3"
    if grp:
        name = "%s %s" % (grp.group(1), grp.group(2))
        rest = grp.group(3).split()
        qs = [x for x in QUESTIONS if x.group.lower() == name
              and all(w in (x.label + " " + x.calc.title + " " + x.text).lower() for w in rest)]
        return [], qs
    qs = [x for x in QUESTIONS
          if all(w in (x.group + " " + x.label + " " + x.calc.title + " " + x.text).lower() for w in words)]
    return cs, qs
