"""Light and dark colour sets and the Qt style sheet built from them."""
from PySide6.QtGui import QColor, QPalette

LIGHT = dict(
    bg="#f3f5f9", panel="#ffffff", panel2="#eef1f7", ink="#1b2230", grey="#6b7686", line="#d5dae4",
    accent="#1f4e9c", header="#1b2f55", header_ink="#ffffff", header_sub="#b9c8e6",
    input="#ffffff", input_off="#eceff5", off_ink="#a0a8b6", key_bg="#e3f2e1", err="#c0392b", note="#4a5d7a",
    hover="#e4ecfb", sel="#cfe0fb", pos="#12874f", neg="#c8372d", qbox="#fff8dc", btn="#e4ebf8", btn_ink="#1b2f55",
    btn_on="#1f8a55", head_row="#1f4e9c", tbl_head="#dfe6f4", tbl_alt="#f6f8fc", scroll="#c3cad8", scroll_hot="#9aa5bb",
)
DARK = dict(
    bg="#12151c", panel="#1b202b", panel2="#242b39", ink="#e4e8f0", grey="#95a0b3", line="#394255",
    accent="#7fa8ee", header="#0f1830", header_ink="#ffffff", header_sub="#9fb2d6",
    input="#12161f", input_off="#1a1f2a", off_ink="#5d6779", key_bg="#1d3a2a", err="#f27a7a", note="#8fb0dd",
    hover="#27324a", sel="#2d4f87", pos="#4cc98a", neg="#f07070", qbox="#2b2816", btn="#2a3550", btn_ink="#d2def5",
    btn_on="#1f8a55", head_row="#2a4a85", tbl_head="#27324a", tbl_alt="#1f2532", scroll="#3c475d", scroll_hot="#56637e",
)

_cur = [LIGHT]


def colors():
    return _cur[0]


def qcolor(name):
    return QColor(_cur[0][name])


def build_qss(c):
    return """
* { font-size: 10.5pt; }
QMainWindow, QWidget#page, QScrollArea, QScrollArea > QWidget > QWidget { background: %(bg)s; color: %(ink)s; }
QWidget { color: %(ink)s; }
QToolTip { background: %(panel)s; color: %(ink)s; border: 1px solid %(line)s; padding: 4px; }
QFrame#header { background: %(header)s; }
QFrame#header QLabel { color: %(header_ink)s; background: transparent; }
QLabel#title { font-size: 17pt; font-weight: 600; color: %(header_ink)s; }
QLabel#subtitle { color: %(header_sub)s; font-size: 10pt; }
QLabel#h2 { font-size: 13pt; font-weight: 600; color: %(accent)s; padding-top: 10px; }
QLabel#muted { color: %(grey)s; }
QLabel#err { color: %(err)s; font-size: 12pt; font-weight: 600; }
QLabel#banner { color: %(note)s; background: %(panel2)s; border-radius: 6px; padding: 8px 10px; }
QLabel#mode { color: %(accent)s; font-weight: 600; }
QLabel#note { color: %(note)s; font-style: italic; }
QLabel#hint { color: %(grey)s; font-style: italic; }

QFrame#header QPushButton { background: rgba(255,255,255,0.12); color: %(header_ink)s; border: 1px solid rgba(255,255,255,0.25);
  border-radius: 6px; padding: 6px 12px; }
QFrame#header QPushButton:hover { background: rgba(255,255,255,0.22); }
QFrame#header QPushButton:checked { background: %(btn_on)s; border-color: %(btn_on)s; }
QFrame#header QPushButton#segL { border-top-right-radius: 0; border-bottom-right-radius: 0; }
QFrame#header QPushButton#segR { border-top-left-radius: 0; border-bottom-left-radius: 0; border-left: 0; }

QPushButton#navtab { background: transparent; color: %(grey)s; border: 0; border-bottom: 3px solid transparent;
  border-radius: 0; padding: 9px 16px; font-size: 11.5pt; font-weight: 600; }
QPushButton#navtab:hover { color: %(ink)s; background: %(hover)s; }
QPushButton#navtab:checked { color: %(accent)s; border-bottom: 3px solid %(accent)s; }
QLabel#midtermLabel { color: %(accent)s; font-size: 9.5pt; font-weight: 700; padding: 0 8px; }
QFrame#navDivider { color: %(line)s; }

QLineEdit, QComboBox { background: %(input)s; color: %(ink)s; border: 1px solid %(line)s; border-radius: 6px; padding: 5px 8px;
  selection-background-color: %(sel)s; selection-color: %(ink)s; }
QLineEdit:focus, QComboBox:focus { border: 1.5px solid %(accent)s; }
QLineEdit:disabled, QComboBox:disabled { background: %(input_off)s; color: %(off_ink)s; }
QLineEdit[bad="true"] { border: 1.5px solid %(err)s; background: rgba(200,60,50,0.10); }
QLineEdit#search { font-size: 12pt; padding: 8px 12px; border-radius: 8px; }
QListWidget#questionResults { font-size: 10pt; padding: 3px; border-radius: 8px; }
QComboBox QAbstractItemView { background: %(panel)s; color: %(ink)s; border: 1px solid %(line)s; selection-background-color: %(sel)s;
  selection-color: %(ink)s; outline: 0; }
QComboBox::drop-down { border: 0; width: 22px; }

QFrame#card { background: %(panel)s; border: 1px solid %(line)s; border-radius: 10px; }
QFrame#card:hover, QFrame#card:focus { background: %(hover)s; border: 1px solid %(accent)s; }
QFrame#card QLabel { background: transparent; }
QLabel#cardTitle { font-weight: 600; font-size: 11pt; }
QLabel#cardDesc { color: %(grey)s; font-size: 9.5pt; }
QLabel#cardCat { color: %(accent)s; font-size: 8.5pt; font-weight: 600; }

QPushButton#qbtn { background: %(panel)s; border: 1px solid %(line)s; border-radius: 8px; padding: 8px 10px; text-align: left; }
QPushButton#qbtn:hover, QPushButton#qbtn:focus { background: %(hover)s; border-color: %(accent)s; }
QPushButton#backbtn { font-weight: 600; }

QFrame#box { background: %(panel)s; border: 1px solid %(line)s; border-radius: 8px; }
QFrame#box[kind="question"] { background: %(qbox)s; }
QLabel#boxTitle { color: %(accent)s; font-weight: 600; font-size: 10pt; background: transparent; }
QFrame#box QLabel { background: transparent; }
QFrame#results { background: %(panel)s; border: 1px solid %(line)s; border-radius: 10px; }
QFrame#results QLabel { background: transparent; }
QFrame#headrow { background: %(head_row)s; border-radius: 5px; }
QFrame#headrow QLabel { color: #ffffff; font-weight: 600; }
QFrame#keyrow { background: %(key_bg)s; border-radius: 6px; }
QLabel#alt { color: %(note)s; font-style: italic; font-size: 9.5pt; }

QTableWidget { background: %(panel)s; alternate-background-color: %(tbl_alt)s; gridline-color: %(line)s; border: 1px solid %(line)s;
  selection-background-color: %(sel)s; selection-color: %(ink)s; }
QHeaderView::section { background: %(tbl_head)s; color: %(accent)s; border: 0; border-right: 1px solid %(line)s; padding: 5px 8px; font-weight: 600; }
QTableCornerButton::section { background: %(tbl_head)s; border: 0; }

QTabWidget::pane { border: 0; border-top: 1px solid %(line)s; background: transparent; }
QTabBar { background: transparent; }
QTabBar::tab { background: transparent; color: %(grey)s; padding: 9px 22px; margin-right: 4px; font-size: 11.5pt; font-weight: 600;
  border-bottom: 3px solid transparent; }
QTabBar::tab:hover { color: %(ink)s; }
QTabBar::tab:selected { color: %(accent)s; border-bottom: 3px solid %(accent)s; }

QSplitter::handle { background: %(line)s; width: 2px; }
QScrollBar:vertical { background: transparent; width: 12px; margin: 2px; }
QScrollBar::handle:vertical { background: %(scroll)s; border-radius: 4px; min-height: 36px; }
QScrollBar::handle:vertical:hover { background: %(scroll_hot)s; }
QScrollBar:horizontal { background: transparent; height: 12px; margin: 2px; }
QScrollBar::handle:horizontal { background: %(scroll)s; border-radius: 4px; min-width: 36px; }
QScrollBar::handle:horizontal:hover { background: %(scroll_hot)s; }
QScrollBar::add-line, QScrollBar::sub-line { width: 0; height: 0; }
QScrollBar::add-page, QScrollBar::sub-page { background: transparent; }
QStatusBar { background: %(panel2)s; color: %(grey)s; }
QStatusBar::item { border: 0; }
""" % c


def apply(app, dark):
    c = DARK if dark else LIGHT
    _cur[0] = c
    app.setStyle("Fusion")
    p = QPalette()
    for role, key in ((QPalette.Window, "bg"), (QPalette.Base, "input"), (QPalette.AlternateBase, "tbl_alt"),
                      (QPalette.Text, "ink"), (QPalette.WindowText, "ink"), (QPalette.Button, "btn"),
                      (QPalette.ButtonText, "ink"), (QPalette.ToolTipBase, "panel"), (QPalette.ToolTipText, "ink"),
                      (QPalette.Highlight, "sel"), (QPalette.HighlightedText, "ink"),
                      (QPalette.PlaceholderText, "grey")):
        p.setColor(role, QColor(c[key]))
    app.setPalette(p)
    app.setStyleSheet(build_qss(c))
