"""A calculator screen: inputs and notes on the left, live answers on the right."""
from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import (QComboBox, QFrame, QHBoxLayout, QHeaderView, QLabel, QLineEdit, QScrollArea, QSplitter,
                               QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget, QAbstractItemView)

from engine.session import Session, table_mode
from gui.widgets import CFDiagramWidget, InfoBox, mono_font


class FieldEdit(QLineEdit):
    """Selects everything when it gets focus, so the first keystroke replaces the old value."""

    def focusInEvent(self, e):
        super().focusInEvent(e)
        QTimer.singleShot(0, self.selectAll)

    def mousePressEvent(self, e):
        had = self.hasFocus()
        super().mousePressEvent(e)
        if not had:
            QTimer.singleShot(0, self.selectAll)


def _clear(layout):
    while layout.count():
        it = layout.takeAt(0)
        w = it.widget()
        if w:
            w.setParent(None)
            w.deleteLater()


class CalcPage(QWidget):
    def __init__(self, calc, question=None, parent=None):
        super().__init__(parent)
        self.setObjectName("page")
        self.s = Session(calc, question)
        self.edits, self.combos, self.labels = {}, {}, {}
        self._build()
        self.refresh()
        self.focus_first()

    # ------------------------------------------------------------ layout
    def _scroll(self, inner):
        sc = QScrollArea()
        sc.setWidgetResizable(True)
        sc.setFrameShape(QFrame.NoFrame)
        sc.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        sc.setWidget(inner)
        return sc

    def _build(self):
        c, q = self.s.calc, self.s.question
        split = QSplitter(Qt.Horizontal, self)
        split.setChildrenCollapsible(False)
        root = QHBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.addWidget(split)

        left = QWidget()
        left.setObjectName("page")
        lv = QVBoxLayout(left)
        lv.setContentsMargins(18, 14, 14, 18)
        lv.setSpacing(8)
        for fl in c.fields:
            lab = QLabel(fl.label)
            self.labels[fl.key] = lab
            lab.setWordWrap(True)
            if fl.kind == "choice":
                w = QComboBox()
                w.addItems(fl.opts)
                w.setCurrentIndex(self.s.choice[fl.key])
                w.currentIndexChanged.connect(lambda i, k=fl.key: self._choice(k, i))
                self.combos[fl.key] = w
            else:
                w = FieldEdit(self.s.text[fl.key])
                w.textChanged.connect(lambda t, k=fl.key: self._edited(k, t))
                w.returnPressed.connect(lambda k=fl.key: self._next(k))
                w.installEventFilter(self)
                if fl.hint:
                    w.setToolTip(fl.hint)
                self.edits[fl.key] = w
            if fl.wide:
                lv.addWidget(lab)
                lv.addWidget(w)
            else:
                row = QHBoxLayout()
                lab.setMinimumWidth(150)
                row.addWidget(lab, 5)
                row.addWidget(w, 4)
                lv.addLayout(row)
        self.hint = QLabel("")
        self.hint.setObjectName("hint")
        self.hint.setWordWrap(True)
        lv.addWidget(self.hint)
        lv.addSpacing(6)
        if q:
            if q.group.startswith("Tutorial"):
                qtitle = "%s - %s   (tutorial; numbers are prefilled and editable)" % (q.group, q.label)
            else:
                qtitle = "%s - %s   (question; every number is a blank)" % (q.group, q.label)
            lv.addWidget(InfoBox(qtitle, q.text, kind="question"))
            if q.tip:
                lv.addWidget(InfoBox("How to use this screen", q.tip))
            if q.check:
                lv.addWidget(InfoBox("Check with the original numbers (they are pre-filled above)", q.check))
        if c.formula:
            lv.addWidget(InfoBox("Formulas", c.formula, mono=True))
        if c.note:
            lv.addWidget(InfoBox("Notes / slide checks", c.note))
        lv.addStretch(1)
        split.addWidget(self._scroll(left))

        right = QWidget()
        right.setObjectName("page")
        rv = QVBoxLayout(right)
        rv.setContentsMargins(6, 14, 18, 18)
        self.panel = QFrame()
        self.panel.setObjectName("results")
        self.pv = QVBoxLayout(self.panel)
        self.pv.setContentsMargins(14, 12, 14, 14)
        self.pv.setSpacing(4)
        rv.addWidget(self.panel)
        rv.addStretch(1)
        split.addWidget(self._scroll(right))
        split.setStretchFactor(0, 5)
        split.setStretchFactor(1, 6)
        split.setSizes([560, 700])

    # ------------------------------------------------------------ events
    def eventFilter(self, obj, ev):
        if ev.type() == ev.Type.FocusIn:
            for k, w in self.edits.items():
                if w is obj:
                    fl = next(f for f in self.s.calc.fields if f.key == k)
                    self.hint.setText(fl.hint)
        return super().eventFilter(obj, ev)

    def _edited(self, key, text):
        self.s.text[key] = text
        self.refresh()

    def _choice(self, key, idx):
        self.s.choice[key] = idx
        self.refresh()

    def _next(self, key):
        keys = [f.key for f in self.s.calc.fields]
        res_active = self.s.active_keys()
        i = keys.index(key)
        for j in list(range(i + 1, len(keys))) + list(range(0, i)):
            k = keys[j]
            w = self.edits.get(k) or self.combos.get(k)
            if w and w.isEnabled():
                w.setFocus()
                return

    def focus_first(self):
        for f in self.s.calc.fields:
            w = self.edits.get(f.key)
            if w and w.isEnabled():
                w.setFocus()
                w.selectAll()
                QTimer.singleShot(0, w.selectAll)
                return

    def reset(self):
        self.s.reset()
        for k, w in self.edits.items():
            w.blockSignals(True)
            w.setText(self.s.text[k])
            w.blockSignals(False)
        for k, w in self.combos.items():
            w.blockSignals(True)
            w.setCurrentIndex(self.s.choice[k])
            w.blockSignals(False)
        self.refresh()
        self.focus_first()

    def set_cont(self, on):
        self.s.cont = bool(on)
        self.refresh()

    # ------------------------------------------------------------ results
    def refresh(self):
        res = self.s.evaluate()
        act = res.active
        for fl in self.s.calc.fields:
            on = act is None or fl.key in act or fl.kind == "choice"
            w = self.edits.get(fl.key) or self.combos.get(fl.key)
            w.setEnabled(on)
            self.labels[fl.key].setEnabled(on)
            if fl.key in self.edits:
                bad = fl.key in getattr(res, "bad_fields", [])
                if bool(w.property("bad")) != bad:
                    w.setProperty("bad", bad)
                    w.style().unpolish(w)
                    w.style().polish(w)
        self.panel.setUpdatesEnabled(False)
        _clear(self.pv)
        mode = QLabel("Solving with: PRINTED TABLE FACTORS (rounded like the Appendix A tables)" if table_mode()
                      else "Solving with: EQUATIONS (exact formulas)")
        mode.setObjectName("mode")
        self.pv.addWidget(mode)
        if res.err:
            e = QLabel(res.err)
            e.setObjectName("err")
            e.setWordWrap(True)
            self.pv.addWidget(e)
        if res.banner:
            b = QLabel(res.banner)
            b.setObjectName("banner")
            b.setWordWrap(True)
            self.pv.addWidget(b)
        for o in res.outs:
            self.pv.addWidget(self._row(o))
        if res.diag is not None:
            self.pv.addSpacing(6)
            self.pv.addWidget(CFDiagramWidget(res.diag))
        if res.table:
            self.pv.addSpacing(8)
            self.pv.addWidget(self._table(*res.table))
        self.panel.setUpdatesEnabled(True)

    def _row(self, o):
        if o.style == "head":
            f = QFrame()
            f.setObjectName("headrow")
            h = QHBoxLayout(f)
            h.setContentsMargins(10, 4, 10, 4)
            h.addWidget(QLabel(o.label))
            return f
        if o.style == "note":
            n = QLabel(o.label)
            n.setObjectName("note")
            n.setWordWrap(True)
            n.setContentsMargins(2, 4, 2, 4)
            return n
        f = QFrame()
        if o.style == "key":
            f.setObjectName("keyrow")
        v = QVBoxLayout(f)
        v.setContentsMargins(10, 5, 10, 5)
        v.setSpacing(0)
        top = QHBoxLayout()
        lab = QLabel(o.label)
        lab.setWordWrap(True)
        val = QLabel(o.value)
        val.setFont(mono_font(11, o.style == "key"))
        val.setTextInteractionFlags(Qt.TextSelectableByMouse)
        val.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        if o.style == "key":
            lf = lab.font()
            lf.setBold(True)
            lab.setFont(lf)
        top.addWidget(lab, 1)
        top.addWidget(val, 0)
        v.addLayout(top)
        if o.tv is not None:
            a = QLabel("%s:  %s" % (o.tlabel, o.tv))
            a.setObjectName("alt")
            a.setAlignment(Qt.AlignRight)
            v.addWidget(a)
        return f

    def _table(self, headers, rows):
        t = QTableWidget(len(rows), len(headers))
        t.setHorizontalHeaderLabels(headers)
        t.verticalHeader().setVisible(False)
        t.setAlternatingRowColors(True)
        t.setEditTriggers(QAbstractItemView.NoEditTriggers)
        t.setSelectionBehavior(QAbstractItemView.SelectRows)
        t.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        t.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        t.setFont(mono_font(10))
        t.setWordWrap(False)
        for r, row in enumerate(rows):
            for c, cell in enumerate(row):
                it = QTableWidgetItem(str(cell))
                it.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
                t.setItem(r, c, it)
        t.resizeColumnsToContents()
        t.horizontalHeader().setStretchLastSection(False)
        t.verticalHeader().setDefaultSectionSize(26)
        t.setFixedHeight(t.horizontalHeader().height() + 26 * len(rows) + 6 + 16)
        return t
