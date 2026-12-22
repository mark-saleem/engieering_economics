"""Reusable widgets: responsive grid, menu card, info box, cash-flow diagram."""
import math

from PySide6.QtCore import Qt, Signal, QPointF, QRectF, QSize
from PySide6.QtGui import QPainter, QPen, QColor, QPolygonF, QFont, QFontMetricsF, QFontDatabase
from PySide6.QtWidgets import QFrame, QGridLayout, QLabel, QVBoxLayout, QWidget, QSizePolicy

from gui import theme


def mono_font(size=10.5, bold=False):
    f = QFontDatabase.systemFont(QFontDatabase.FixedFont)
    f.setPointSizeF(size)
    f.setBold(bold)
    return f


class ResponsiveGrid(QWidget):
    """Lays its children out in as many columns as fit (each at least `min_w` wide)."""

    def __init__(self, min_w=280, max_cols=4, spacing=12, parent=None):
        super().__init__(parent)
        self.min_w, self.max_cols = min_w, max_cols
        self._items, self._cols = [], 0
        self._grid = QGridLayout(self)
        self._grid.setContentsMargins(0, 0, 0, 0)
        self._grid.setSpacing(spacing)

    def add(self, w):
        self._items.append(w)
        self._cols = 0
        self._relayout()

    def _relayout(self):
        cols = max(1, min(self.max_cols, (self.width() + self._grid.spacing()) // (self.min_w + self._grid.spacing())))
        if cols == self._cols:
            return
        self._cols = cols
        for w in self._items:
            self._grid.removeWidget(w)
        for k, w in enumerate(self._items):
            self._grid.addWidget(w, k // cols, k % cols)
        for c in range(self.max_cols):
            self._grid.setColumnStretch(c, 1 if c < cols else 0)

    def resizeEvent(self, e):
        super().resizeEvent(e)
        self._relayout()


class Card(QFrame):
    clicked = Signal()

    def __init__(self, title, desc, tag="", parent=None):
        super().__init__(parent)
        self.setObjectName("card")
        self.setFocusPolicy(Qt.StrongFocus)
        self.setCursor(Qt.PointingHandCursor)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(14, 10, 14, 12)
        lay.setSpacing(2)
        if tag:
            t = QLabel(tag.upper())
            t.setObjectName("cardCat")
            lay.addWidget(t)
        a = QLabel(title)
        a.setObjectName("cardTitle")
        a.setWordWrap(True)
        b = QLabel(desc)
        b.setObjectName("cardDesc")
        b.setWordWrap(True)
        lay.addWidget(a)
        lay.addWidget(b)
        lay.addStretch(1)
        for w in self.findChildren(QLabel):
            w.setAttribute(Qt.WA_TransparentForMouseEvents)
        self.setMinimumHeight(92)

    def mouseReleaseEvent(self, e):
        if e.button() == Qt.LeftButton and self.rect().contains(e.position().toPoint()):
            self.clicked.emit()

    def keyPressEvent(self, e):
        if e.key() in (Qt.Key_Return, Qt.Key_Enter, Qt.Key_Space):
            self.clicked.emit()
        else:
            super().keyPressEvent(e)


class InfoBox(QFrame):
    def __init__(self, title, body, mono=False, kind="", parent=None):
        super().__init__(parent)
        self.setObjectName("box")
        self.setProperty("kind", kind)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(12, 8, 12, 10)
        lay.setSpacing(4)
        t = QLabel(title)
        t.setObjectName("boxTitle")
        t.setWordWrap(True)
        b = QLabel(body)
        b.setWordWrap(True)
        b.setTextInteractionFlags(Qt.TextSelectableByMouse)
        if mono:
            b.setFont(mono_font(9.5))
        lay.addWidget(t)
        lay.addWidget(b)


class CFDiagramWidget(QWidget):
    """Cash-flow diagram: up arrow = receive, down arrow = pay; optional per-period rates and a marked time T."""
    HEIGHT = 270

    def __init__(self, diag, parent=None):
        super().__init__(parent)
        self.d = diag
        self.setFixedHeight(self.HEIGHT)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)

    def sizeHint(self):
        return QSize(400, self.HEIGHT)

    def paintEvent(self, _):
        c = theme.colors()
        d = self.d
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        w, h = self.width(), self.height()
        p.setPen(QPen(QColor(c["line"]), 1))
        p.setBrush(QColor(c["panel2"]))
        p.drawRoundedRect(QRectF(0.5, 0.5, w - 1, h - 1), 8, 8)
        small = QFont(self.font())
        small.setPointSizeF(9)
        p.setFont(small)
        fm = QFontMetricsF(small)
        legend = "Up arrow = receive, down arrow = pay"
        if d.rates:
            legend += "      bottom row = rate of each period"
        p.setPen(QColor(c["grey"]))
        p.drawText(QPointF(12, 18), fm.elidedText(legend, Qt.ElideRight, w - 24))

        n = d.n
        x0, x1 = 40.0, w - 30.0
        step = (x1 - x0) / n
        top, bot = 46.0, h - 84.0
        pos = max([v for v in d.cf if v > 0] + [0.0])
        neg = -min([v for v in d.cf if v < 0] + [0.0])
        scale = (bot - top) / (pos + neg) if pos + neg > 0 else 1.0
        axis = top + pos * scale
        ink, green, red, acc = QColor(c["ink"]), QColor(c["pos"]), QColor(c["neg"]), QColor(c["accent"])
        p.setPen(QPen(ink, 2))
        p.drawLine(QPointF(x0 - 12, axis), QPointF(x1 + 14, axis))
        p.setBrush(ink)
        p.drawPolygon(QPolygonF([QPointF(x1 + 20, axis), QPointF(x1 + 9, axis - 4.5), QPointF(x1 + 9, axis + 4.5)]))
        skip = max(1, int(math.ceil(26.0 / step)))
        for t in range(n + 1):
            x = x0 + t * step
            p.setPen(QPen(ink, 1))
            p.drawLine(QPointF(x, axis - 4), QPointF(x, axis + 4))
            if t % skip == 0:
                s = str(t)
                p.drawText(QPointF(x - fm.horizontalAdvance(s) / 2, h - 44), s)
        if d.mark is not None:
            x = x0 + d.mark * step
            pen = QPen(green, 2, Qt.DashLine)
            p.setPen(pen)
            p.drawLine(QPointF(x, 26), QPointF(x, h - 54))
            p.setPen(green)
            s = "T = %d" % d.mark
            p.drawText(QPointF(min(x + 5, w - fm.horizontalAdvance(s) - 6), 40), s)
        widest = max([fm.horizontalAdvance(format(abs(v), ",.0f") + ("-" if v < 0 else "")) for v in d.cf] + [10]) + 6
        for t, v in enumerate(d.cf):
            if v == 0:
                continue
            x = x0 + t * step
            ln = max(18.0, abs(v) * scale)
            col = green if v > 0 else red
            tip = axis - ln if v > 0 else axis + ln
            p.setPen(QPen(col, 3))
            p.drawLine(QPointF(x, axis), QPointF(x, tip))
            p.setPen(Qt.NoPen)
            p.setBrush(col)
            k = 11 if v > 0 else -11
            p.drawPolygon(QPolygonF([QPointF(x, tip), QPointF(x - 6.5, tip + k), QPointF(x + 6.5, tip + k)]))
            if step >= widest:
                s = ("-" if v < 0 else "") + format(abs(v), ",.0f")
                p.setPen(col)
                p.drawText(QPointF(x - fm.horizontalAdvance(s) / 2, tip - 6 if v > 0 else tip + 15), s)
        if d.rates and step >= 30:
            p.setPen(acc)
            for k, r in enumerate(d.rates[:n], 1):
                s = ("%g" % round(r * 100, 4)) + "%"
                p.drawText(QPointF(x0 + (k - 0.5) * step - fm.horizontalAdvance(s) / 2, h - 18), s)
        p.end()
