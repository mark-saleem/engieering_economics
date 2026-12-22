"""Main window: header bar (back, title, equations/tables, continuous, dark mode) over a stack of pages."""
from PySide6.QtCore import QSettings, Qt
from PySide6.QtGui import QKeySequence, QShortcut
from PySide6.QtWidgets import (QApplication, QButtonGroup, QFrame, QHBoxLayout, QLabel, QMainWindow, QPushButton,
                               QStackedWidget, QVBoxLayout, QWidget)

from engine.session import set_table_mode, table_mode
from gui import theme
from gui.calc_page import CalcPage
from gui.menu_page import MenuPage

APP_TITLE = "Engineering Economics Calculator"


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("GENG-3130  " + APP_TITLE)
        self.resize(1320, 840)
        self.settings = QSettings("GENG3130", "EconCalc")
        self.dark = self.settings.value("dark", False, type=bool)
        set_table_mode(self.settings.value("tables", False, type=bool))
        self.calc_page = None

        root = QWidget()
        root.setObjectName("page")
        v = QVBoxLayout(root)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(0)
        v.addWidget(self._header())
        self.stack = QStackedWidget()
        v.addWidget(self.stack, 1)
        self.setCentralWidget(root)

        self.menu = MenuPage()
        self.menu.open_calc.connect(lambda c: self.open(c))
        self.menu.open_question.connect(lambda q: self.open(q.calc, q))
        self.stack.addWidget(self.menu)
        self.statusBar().showMessage(
            "Rates are typed in percent (8 = 8%, 6/12 = 0.5%).   Esc = menu   Ctrl+R = reset   "
            "Ctrl+D = dark mode   Ctrl+T = equations / tables")

        for key, fn in (("Esc", self.go_menu), ("Ctrl+R", self._reset), ("Ctrl+D", lambda: self.dark_btn.click()),
                        ("Ctrl+T", self._flip_tables), ("Ctrl+K", self._flip_cont)):
            QShortcut(QKeySequence(key), self, activated=fn)
        self._sync_header()
        self.menu.focus_search()

    # ------------------------------------------------------------ header
    def _header(self):
        bar = QFrame()
        bar.setObjectName("header")
        h = QHBoxLayout(bar)
        h.setContentsMargins(20, 12, 20, 12)
        h.setSpacing(10)
        self.back = QPushButton("<  Menu")
        self.back.setObjectName("backbtn")
        self.back.setCursor(Qt.PointingHandCursor)
        self.back.clicked.connect(self.go_menu)
        h.addWidget(self.back)
        col = QVBoxLayout()
        col.setSpacing(0)
        self.title = QLabel(APP_TITLE)
        self.title.setObjectName("title")
        self.subtitle = QLabel("")
        self.subtitle.setObjectName("subtitle")
        col.addWidget(self.title)
        col.addWidget(self.subtitle)
        h.addLayout(col, 1)

        self.cont_btn = QPushButton("Continuous compounding")
        self.cont_btn.setCheckable(True)
        self.cont_btn.toggled.connect(self._cont_toggled)
        h.addWidget(self.cont_btn)

        seg = QHBoxLayout()
        seg.setSpacing(0)
        self.eq_btn, self.tb_btn = QPushButton("Equations"), QPushButton("Tables")
        self.eq_btn.setObjectName("segL")
        self.tb_btn.setObjectName("segR")
        grp = QButtonGroup(self)
        grp.setExclusive(True)
        for b in (self.eq_btn, self.tb_btn):
            b.setCheckable(True)
            grp.addButton(b)
            seg.addWidget(b)
        self.tb_btn.setChecked(table_mode())
        self.eq_btn.setChecked(not table_mode())
        self.tb_btn.toggled.connect(self._tables_toggled)
        lab = QLabel("Solve with:")
        h.addWidget(lab)
        h.addLayout(seg)

        self.dark_btn = QPushButton("Dark mode")
        self.dark_btn.setCheckable(True)
        self.dark_btn.setChecked(self.dark)
        self.dark_btn.toggled.connect(self._dark_toggled)
        h.addWidget(self.dark_btn)
        return bar

    def _sync_header(self):
        on_calc = self.calc_page is not None
        self.back.setVisible(on_calc)
        self.cont_btn.setVisible(on_calc and bool(self.calc_page.s.calc.contbtn))
        self.tb_btn.blockSignals(True)
        self.eq_btn.blockSignals(True)
        self.tb_btn.setChecked(table_mode())
        self.eq_btn.setChecked(not table_mode())
        self.tb_btn.blockSignals(False)
        self.eq_btn.blockSignals(False)
        if on_calc:
            s = self.calc_page.s
            self.title.setText(s.calc.title)
            self.subtitle.setText("%s - %s" % (s.question.group, s.question.label) if s.question else s.calc.desc)
            self.cont_btn.blockSignals(True)
            self.cont_btn.setChecked(s.cont)
            self.cont_btn.blockSignals(False)
        else:
            self.title.setText(APP_TITLE)
            self.subtitle.setText("GENG-3130  -  final exam tools and tutorials are grouped separately from midterm material")

    # ------------------------------------------------------------ navigation
    def open(self, calc, question=None):
        self.go_menu()
        self.calc_page = CalcPage(calc, question)
        self.stack.addWidget(self.calc_page)
        self.stack.setCurrentWidget(self.calc_page)
        self._sync_header()
        self.calc_page.focus_first()

    def go_menu(self):
        if self.calc_page is not None:
            self.stack.removeWidget(self.calc_page)
            self.calc_page.deleteLater()
            self.calc_page = None
        self.stack.setCurrentWidget(self.menu)
        self._sync_header()
        self.menu.focus_search()

    # ------------------------------------------------------------ toggles
    def _dark_toggled(self, on):
        self.dark = on
        self.settings.setValue("dark", on)
        theme.apply(QApplication.instance(), on)
        if self.calc_page:
            self.calc_page.refresh()   # redraw the diagram in the new colours

    def _tables_toggled(self, on):
        set_table_mode(on)
        self.settings.setValue("tables", on)
        if self.calc_page:
            self.calc_page.refresh()

    def _cont_toggled(self, on):
        if self.calc_page:
            self.calc_page.set_cont(on)

    def _flip_tables(self):
        (self.eq_btn if table_mode() else self.tb_btn).click()

    def _flip_cont(self):
        if self.cont_btn.isVisible():
            self.cont_btn.click()

    def _reset(self):
        if self.calc_page:
            self.calc_page.reset()
            self._sync_header()
