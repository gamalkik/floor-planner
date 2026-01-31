#!/usr/bin/env python3
"""Floor Plan Drawing Application - Entry Point."""
import sys
from PyQt6.QtWidgets import QApplication
from src.app import MainWindow


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("Floor Plan")
    app.setOrganizationName("FloorPlan")

    window = MainWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
