"""Top-level navigation for final exam tools and the original midterm material."""
from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (QButtonGroup, QFrame, QHBoxLayout, QLabel, QLineEdit, QPushButton,
                               QListWidget, QListWidgetItem, QScrollArea, QStackedWidget, QVBoxLayout, QWidget)

from calculators import CATS
from gui.widgets import Card, ResponsiveGrid
from questions import GROUPS_A, GROUPS_E, GROUPS_Q, GROUPS_T
from questions.search import search

TABS = ("Exam", "Tutorials", "Calculators", "Assignments", "Quizzes")
class MenuPage(QWidget):
    open_calc = Signal(object)
    open_question = Signal(object)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("page")
        outer = QVBoxLayout(self)
        outer.setContentsMargins(24, 16, 24, 0)
        outer.setSpacing(8)

        self.search = QLineEdit()
        self.search.setObjectName("search")
        self.search.setPlaceholderText("Search exam tools, tutorials, calculators, or midterm material")
        self.search.setClearButtonEnabled(True)
        self.search.textChanged.connect(self.rebuild)
        self.search.returnPressed.connect(self._open_first)
        outer.addWidget(self.search)

        self.question_results = QListWidget()
        self.question_results.setObjectName("questionResults")
        self.question_results.setMaximumHeight(180)
        self.question_results.setToolTip("Select a matching question to open its prefilled solver.")
        self.question_results.itemClicked.connect(self._open_question_result)
        self.question_results.hide()
        outer.addWidget(self.question_results)

        nav = QHBoxLayout()
        nav.setSpacing(4)
        self.buttons = []
        self.group = QButtonGroup(self)
        self.group.setExclusive(True)
        for idx, name in enumerate(TABS):
            if idx == 3:
                nav.addStretch(1)
                divider = QFrame()
                divider.setObjectName("navDivider")
                divider.setFrameShape(QFrame.VLine)
                divider.setFrameShadow(QFrame.Plain)
                nav.addWidget(divider)
                label = QLabel("Midterm Stuff")
                label.setObjectName("midtermLabel")
                nav.addWidget(label)
            button = QPushButton(name)
            button.setObjectName("navtab")
            button.setCheckable(True)
            button.setCursor(Qt.PointingHandCursor)
            button.clicked.connect(lambda _=False, i=idx: self._set_page(i))
            self.group.addButton(button, idx)
            self.buttons.append(button)
            nav.addWidget(button)
        outer.addLayout(nav)

        self.pages = QStackedWidget()
        self.scrolls = []
        for _ in TABS:
            sc = QScrollArea()
            sc.setWidgetResizable(True)
            sc.setFrameShape(QFrame.NoFrame)
            sc.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
            self.scrolls.append(sc)
            self.pages.addWidget(sc)
        outer.addWidget(self.pages, 1)
        self._first = [None] * len(TABS)
        self.buttons[0].setChecked(True)
        self.rebuild()

    def focus_search(self):
        self.search.setFocus()

    def _set_page(self, idx):
        self.pages.setCurrentIndex(idx)

    def _open_first(self):
        if self.question_results.isVisible() and self.question_results.count():
            self._open_question_result(self.question_results.item(0))
            return
        hit = self._first[self.pages.currentIndex()]
        if hit is None:
            return
        kind, obj = hit
        if kind == "calc":
            self.open_calc.emit(obj)
        elif kind == "question":
            self.open_question.emit(obj)

    def _open_question_result(self, item):
        idx = item.data(Qt.UserRole)
        if idx is not None and 0 <= idx < len(self._question_hits):
            self.open_question.emit(self._question_hits[idx])

    # ------------------------------------------------------------ pages
    def _body(self):
        body = QWidget()
        body.setObjectName("page")
        v = QVBoxLayout(body)
        v.setContentsMargins(0, 0, 8, 24)
        v.setSpacing(6)
        return body, v

    def _empty(self, v, text="Nothing matches that search."):
        m = QLabel(text)
        m.setObjectName("muted")
        v.addWidget(m)

    def _calc_page(self, calcs, tab, questions=None, groups=()):
        body, v = self._body()
        if not calcs and not questions:
            self._empty(v)
        for cat in CATS:
            cs = [c for c in calcs if c.cat == cat]
            if not cs:
                continue
            h = QLabel(cat)
            h.setObjectName("h2")
            v.addWidget(h)
            g = ResponsiveGrid(290, 4)
            for c in cs:
                card = Card(c.title, c.desc)
                card.clicked.connect(lambda c=c: self.open_calc.emit(c))
                g.add(card)
                if self._first[tab] is None:
                    self._first[tab] = ("calc", c)
            v.addWidget(g)
        for gname in groups:
            lst = [x for x in (questions or []) if x.group == gname]
            if not lst:
                continue
            h = QLabel(gname)
            h.setObjectName("h2")
            v.addWidget(h)
            grid = ResponsiveGrid(210, 5, 8)
            for x in lst:
                b = QPushButton("%s\n%s" % (x.label, x.calc.title))
                b.setObjectName("qbtn")
                b.setCursor(Qt.PointingHandCursor)
                b.setToolTip(x.calc.title)
                b.clicked.connect(lambda _=False, x=x: self.open_question.emit(x))
                grid.add(b)
                if self._first[tab] is None:
                    self._first[tab] = ("question", x)
            v.addWidget(grid)
        v.addStretch(1)
        return body

    def _question_page(self, qs, groups, tab):
        body, v = self._body()
        shown = 0
        for gname in groups:
            lst = [x for x in qs if x.group == gname]
            if not lst:
                continue
            shown += 1
            h = QLabel(gname)
            h.setObjectName("h2")
            v.addWidget(h)
            grid = ResponsiveGrid(190, 5, 8)
            for x in lst:
                b = QPushButton("%s\n%s" % (x.label, x.calc.title))
                b.setObjectName("qbtn")
                b.setCursor(Qt.PointingHandCursor)
                b.setToolTip(x.calc.title)
                b.clicked.connect(lambda _=False, x=x: self.open_question.emit(x))
                grid.add(b)
                if self._first[tab] is None:
                    self._first[tab] = ("question", x)
            v.addWidget(grid)
        if not shown:
            self._empty(v)
        v.addStretch(1)
        return body

    def rebuild(self):
        query = self.search.text()
        calcs, qs = search(query)
        self._question_hits = [x for x in qs if x.group in GROUPS_E + GROUPS_T + GROUPS_A + GROUPS_Q]
        self.question_results.clear()
        for idx, question in enumerate(self._question_hits):
            item = QListWidgetItem("%s  |  %s\n%s" % (question.group, question.label, question.calc.title))
            item.setData(Qt.UserRole, idx)
            item.setToolTip(question.text)
            self.question_results.addItem(item)
        self.question_results.setVisible(bool(query.strip() and self._question_hits))
        self._first = [None] * len(TABS)
        final_calcs = [c for c in calcs if c.cat == "Final Exam"]
        other_calcs = [c for c in calcs if c.cat not in ("Final Exam", "Tutorials")]
        tutorials = [x for x in qs if x.group in GROUPS_T]
        examples = [x for x in qs if x.group in GROUPS_E]
        assignments = [x for x in qs if x.group in GROUPS_A]
        quizzes = [x for x in qs if x.group in GROUPS_Q]
        pages = (self._calc_page(final_calcs, 0, examples, GROUPS_E), self._question_page(tutorials, GROUPS_T, 1),
                 self._calc_page(other_calcs, 2), self._question_page(assignments, GROUPS_A, 3),
                 self._question_page(quizzes, GROUPS_Q, 4))
        counts = (len(final_calcs) + len(examples), len(tutorials), len(other_calcs), len(assignments), len(quizzes))
        for sc, page in zip(self.scrolls, pages):
            sc.setWidget(page)
        for idx, (button, count) in enumerate(zip(self.buttons, counts)):
            button.setText("%s (%d)" % (TABS[idx], count) if query.strip() else TABS[idx])
        if query.strip() and counts[self.pages.currentIndex()] == 0:
            for idx, count in enumerate(counts):
                if count:
                    self.pages.setCurrentIndex(idx)
                    self.buttons[idx].setChecked(True)
                    break
