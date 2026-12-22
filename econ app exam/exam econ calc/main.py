#!/usr/bin/env python3
"""GENG-3130 Engineering Economics Calculator.     pip install -r requirements.txt   then   python main.py"""
import sys

from PySide6.QtCore import QSettings
from PySide6.QtWidgets import QApplication

from gui import theme
from gui.main_window import MainWindow


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("EconCalc")
    dark = QSettings("GENG3130", "EconCalc").value("dark", False, type=bool)
    theme.apply(app, dark)
    win = MainWindow()
    win.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
