"""Main toolbar with drawing tools."""
from PyQt6.QtWidgets import QToolBar, QButtonGroup, QToolButton, QComboBox, QLabel
from PyQt6.QtCore import pyqtSignal, Qt
from PyQt6.QtGui import QAction, QIcon

from src.views.canvas import DrawMode
from src.models.units import LengthUnit


class Toolbar(QToolBar):
    """Drawing tools toolbar."""

    mode_changed = pyqtSignal(DrawMode)
    unit_changed = pyqtSignal(LengthUnit)

    def __init__(self, parent=None):
        super().__init__("Tools", parent)
        self.setMovable(False)

        self._buttons = QButtonGroup(self)
        self._buttons.setExclusive(True)

        # Tool buttons
        self._add_tool_button("Select", DrawMode.SELECT, "V")
        self._add_tool_button("Draw Wall", DrawMode.DRAW_WALL, "W")
        self._add_tool_button("Measure", DrawMode.DRAW_MEASUREMENT, "M")
        self._add_tool_button("Door", DrawMode.PLACE_DOOR, "D")
        self._add_tool_button("Window", DrawMode.PLACE_WINDOW, "N")
        self._add_tool_button("Label", DrawMode.PLACE_LABEL, "L")
        self._add_tool_button("Furniture", DrawMode.PLACE_FURNITURE, "F")
        self._add_tool_button("Textbox", DrawMode.PLACE_TEXTBOX, "T")

        self.addSeparator()

        # Unit selector
        self.addWidget(QLabel(" Unit: "))
        self.unit_combo = QComboBox()
        self.unit_combo.addItem("Meters", LengthUnit.METERS)
        self.unit_combo.addItem("Inches", LengthUnit.INCHES)
        self.unit_combo.addItem("Feet/In", LengthUnit.FEET_INCHES)
        self.unit_combo.addItem("mm", LengthUnit.MILLIMETERS)
        self.unit_combo.currentIndexChanged.connect(self._on_unit_changed)
        self.addWidget(self.unit_combo)

    def _add_tool_button(self, text: str, mode: DrawMode, shortcut: str):
        btn = QToolButton()
        btn.setText(text)
        btn.setCheckable(True)
        btn.setShortcut(shortcut)
        btn.setToolTip(f"{text} ({shortcut})")
        btn.clicked.connect(lambda checked, m=mode: self.mode_changed.emit(m))
        self._buttons.addButton(btn)
        self.addWidget(btn)

        if mode == DrawMode.SELECT:
            btn.setChecked(True)

    def _on_unit_changed(self, index: int):
        unit = self.unit_combo.itemData(index)
        self.unit_changed.emit(unit)

    def set_unit(self, unit: LengthUnit):
        """Set unit selector to match building unit."""
        for i in range(self.unit_combo.count()):
            if self.unit_combo.itemData(i) == unit:
                self.unit_combo.setCurrentIndex(i)
                break
