#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Калькулятор PL кондитерських акцій - точка входу.
"""

import sys
import os
from pathlib import Path

from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui import QFont

from pl_calculator.gui import MainWindow


def get_data_path() -> Path:
    """Визначення шляху до data.json (працює і з PyInstaller)."""
    if getattr(sys, 'frozen', False):
        # Запуск з PyInstaller бінарника
        base_path = Path(sys.executable).parent
    else:
        # Запуск з вихідного коду
        base_path = Path(__file__).parent
    
    return base_path / "data.json"


def main() -> int:
    """Запуск застосунку."""
    app = QApplication(sys.argv)
    
    # Налаштування шрифту
    app.setFont(QFont("Noto Sans", 11))
    
    # Визначення шляху до даних
    data_path = get_data_path()
    
    # Створення та показ вікна
    window = MainWindow(str(data_path))
    window.show()
    
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())

