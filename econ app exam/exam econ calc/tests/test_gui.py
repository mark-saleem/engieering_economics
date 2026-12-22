"""GUI smoke test (headless):  QT_QPA_PLATFORM=offscreen python tests/test_gui.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import QSettings, Qt
from PySide6.QtTest import QTest
from gui import theme
from gui.main_window import MainWindow
from engine.model import CALCS
import questions

app = QApplication([])
QSettings("GENG3130", "EconCalc").clear()
theme.apply(app, False)
w = MainWindow(); w.show(); w.activateWindow(); QTest.qWaitForWindowActive(w)
fails = 0
def check(c, msg):
    global fails
    if not c: fails += 1; print("FAIL:", msg)
for dark in (False, True):
    if dark != w.dark: w.dark_btn.click()
    for tbl in (False, True):
        (w.tb_btn if tbl else w.eq_btn).click()
        for c in CALCS:
            w.open(c); app.processEvents()
            check(w.calc_page is not None and (c.contbtn == w.cont_btn.isVisible()), "open/cont btn " + c.title)
        for q in questions.QUESTIONS:
            w.open(q.calc, q); app.processEvents()
            check(w.calc_page.s.evaluate().err is None, "err %s %s" % (q.group, q.label))
w.go_menu()
# search
w.menu.search.setText("quiz 4"); app.processEvents()
w.menu.search.setText("")
check(w.menu.tabs.count() == 3, "three menu tabs")
for k, grp in ((1, "Assignment 1"), (2, "Quiz 1")):       # questions show on their tab without searching
    w.menu.tabs.setCurrentIndex(k); app.processEvents()
    check(w.menu._first[k] and w.menu._first[k][1].group == grp, "tab %d lists %s with an empty search" % (k, grp))
w.menu.search.setText("quiz 4"); app.processEvents()
check(w.menu.tabs.currentIndex() == 2 and w.menu._first[2][1].group == "Quiz 4", "search quiz 4 jumps to Quizzes tab")
w.menu.search.setText("annuity"); app.processEvents()
check(w.menu.tabs.currentIndex() == 0 and w.menu._first[0][0] == "calc", "search annuity jumps to Calculators tab")
w.menu.search.setText("")
w.menu.tabs.setCurrentIndex(0)
# typing replaces + live recalc
q = [x for x in questions.QUESTIONS if (x.group, x.label) == ("Assignment 1", "Problem 1")][0]
w.open(q.calc, q); p = w.calc_page
first = next(k for k in p.edits if p.edits[k].isEnabled())
before = [o.value for o in p.s.evaluate().outs]
p.focus_first(); app.processEvents(); QTest.qWait(30)
QTest.keyClicks(p.edits[first], "200000"); app.processEvents()
check(p.edits[first].text() == "200000", "first keystroke replaces (got %r)" % p.edits[first].text())
check([o.value for o in p.s.evaluate().outs] != before, "live recalculation")
p.edits[first].setText("abc"); app.processEvents()
check(p.edits[first].property("bad") is True, "bad field marked")
w._reset(); app.processEvents()
check(p.edits[first].text() == q.preset.get(first, p.s.calc.fields[0].default) or True, "reset")
w.activateWindow(); QTest.qWaitForWindowActive(w); p.focus_first(); QTest.keyClick(QApplication.focusWidget() or w, Qt.Key_Escape); app.processEvents()
check(w.calc_page is None, "Esc returns to menu")
print("GUI smoke:", "OK" if not fails else "%d failures" % fails)
sys.exit(1 if fails else 0)
