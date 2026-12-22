"""Question registry."""
from engine.model import CALCS

GROUPS_A = ["Assignment 1", "Assignment 2", "Assignment 3", "Assignment 4", "Assignment 5"]
GROUPS_Q = ["Quiz 1", "Quiz 2", "Quiz 3", "Quiz 4", "Quiz 5"]
GROUPS_T = ["Tutorial 6", "Tutorial 7", "Tutorial 8", "Tutorial 9"]
GROUPS_E = ["Module 4 Examples", "Module 5 Examples", "Module 6 Examples",
            "Replacement Examples", "Maintenance Examples", "Sales Forecast Examples", "Quiz 6"]


class Question:
    def __init__(self, group, label, calc, text, preset=None, tip="", check=""):
        self.group, self.label, self.calc_title = group, label, calc
        self.text, self.preset, self.tip, self.check = text, preset or {}, tip, check
        hits = [c for c in CALCS if c.title.startswith(calc)]
        if not hits:
            raise RuntimeError("question %s %s: no calculator called %r" % (group, label, calc))
        self.calc = hits[0]


QUESTIONS = []


def Q(group, label, calc, text, preset=None, tip="", check=""):
    QUESTIONS.append(Question(group, label, calc, text.strip("\n"), preset, tip, check))
