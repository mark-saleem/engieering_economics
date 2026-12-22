"""Headless screenshots:  QT_QPA_PLATFORM=offscreen python tests/shots.py OUTDIR"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import QSettings
from gui import theme
from gui.main_window import MainWindow
import questions
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
app = QApplication([])
QSettings("GENG3130", "EconCalc").clear()
theme.apply(app, False)
w = MainWindow(); w.resize(1320, 860); w.show(); app.processEvents()
def snap(name): app.processEvents(); w.grab().save(os.path.join(out, name + ".png"))
snap("menu_light")
Q = {(q.group, q.label): q for q in questions.QUESTIONS}
for key, name in ((("Assignment 5", "Problem 5"), "a5p5"), (("Assignment 2", "Problem 5"), "a2p5"), (("Quiz 5", "Question 2"), "q5q2")):
    w.open(Q[key].calc, Q[key]); snap(name + "_light")
w.dark_btn.click(); snap("q5q2_dark")
w.tb_btn.click(); snap("q5q2_dark_tables")
w.go_menu(); snap("menu_dark")
c = [c for c in __import__("engine.model", fromlist=["CALCS"]).CALCS if c.contbtn][0]
w.open(c); w.cont_btn.click(); snap("cont_dark")
print("ok")
