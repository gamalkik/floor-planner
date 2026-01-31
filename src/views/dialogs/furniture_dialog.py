"""Dialog for selecting furniture type and size."""
from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel,
                             QLineEdit, QPushButton, QComboBox, QGroupBox,
                             QFormLayout, QColorDialog)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush

from src.models.units import Units, LengthUnit
from src.models.furniture import Furniture, FurnitureType, FURNITURE_PRESETS


class FurnitureDialog(QDialog):
    """Dialog to select furniture type and dimensions."""

    def __init__(self, unit: LengthUnit, parent=None, furniture: Furniture = None):
        super().__init__(parent)
        self.edit_mode = furniture is not None
        self.setWindowTitle("Edit Furniture" if self.edit_mode else "Add Furniture")
        self.setModal(True)
        self.setMinimumWidth(300)
        self.unit = unit

        self.result_type: FurnitureType | None = furniture.furniture_type if furniture else None
        self.result_width: float = furniture.width if furniture else 500
        self.result_height: float = furniture.height if furniture else 500
        self.result_color: str = furniture.color if furniture else "#B48C64"
        self.result_label: str = furniture.label if furniture else ""

        layout = QVBoxLayout(self)

        # Type selector
        type_group = QGroupBox("Type")
        type_layout = QFormLayout(type_group)

        self.type_combo = QComboBox()
        type_items = [
            ("Toilet", FurnitureType.TOILET),
            ("Bathtub", FurnitureType.BATH),
            ("Shower", FurnitureType.SHOWER),
            ("Vanity", FurnitureType.VANITY),
            ("Sink", FurnitureType.SINK),
            ("Rectangle", FurnitureType.RECT),
            ("Oval", FurnitureType.OVAL),
        ]
        for name, ftype in type_items:
            self.type_combo.addItem(name, ftype)

        if not self.edit_mode:
            self.type_combo.currentIndexChanged.connect(self._on_type_changed)
        type_layout.addRow("Equipment:", self.type_combo)
        layout.addWidget(type_group)

        # Dimensions
        dim_group = QGroupBox("Dimensions")
        dim_layout = QFormLayout(dim_group)

        self.width_input = QLineEdit()
        self.height_input = QLineEdit()

        unit_suffix = self._get_unit_suffix()
        dim_layout.addRow(f"Width ({unit_suffix}):", self.width_input)
        dim_layout.addRow(f"Height ({unit_suffix}):", self.height_input)
        layout.addWidget(dim_group)

        # Appearance (color + label)
        color_group = QGroupBox("Appearance")
        color_layout = QFormLayout(color_group)

        self.label_input = QLineEdit()
        self.label_input.setPlaceholderText("Optional custom label")
        color_layout.addRow("Label:", self.label_input)

        self.color_btn = QPushButton()
        self.color_btn.setFixedSize(60, 30)
        self._update_color_button()
        self.color_btn.clicked.connect(self._pick_color)
        color_layout.addRow("Color:", self.color_btn)
        layout.addWidget(color_group)

        # Buttons
        btn_layout = QHBoxLayout()
        ok_btn = QPushButton("Save" if self.edit_mode else "Place")
        ok_btn.clicked.connect(self.accept)
        ok_btn.setDefault(True)
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)

        btn_layout.addWidget(ok_btn)
        btn_layout.addWidget(cancel_btn)
        layout.addLayout(btn_layout)

        # Initialize values
        if self.edit_mode:
            self._load_furniture(furniture)
        else:
            self._on_type_changed(0)

    def _load_furniture(self, furniture: Furniture):
        """Load existing furniture values for editing."""
        # Set type combo
        for i in range(self.type_combo.count()):
            if self.type_combo.itemData(i) == furniture.furniture_type:
                self.type_combo.setCurrentIndex(i)
                break
        # Set dimensions
        self.width_input.setText(self._format_for_input(furniture.width))
        self.height_input.setText(self._format_for_input(furniture.height))
        # Set label
        self.label_input.setText(furniture.label)

    def _get_unit_suffix(self) -> str:
        if self.unit == LengthUnit.METERS:
            return "m"
        elif self.unit == LengthUnit.INCHES:
            return "in"
        elif self.unit == LengthUnit.FEET_INCHES:
            return "ft-in"
        return "mm"

    def _format_for_input(self, mm: float) -> str:
        if self.unit == LengthUnit.METERS:
            return f"{Units.mm_to_m(mm):.2f}"
        elif self.unit == LengthUnit.INCHES:
            return f"{Units.mm_to_inches(mm):.1f}"
        elif self.unit == LengthUnit.FEET_INCHES:
            feet, inches = Units.mm_to_feet_inches(mm)
            if feet > 0:
                return f"{feet}' {inches:.1f}\""
            return f"{inches:.1f}\""
        return f"{mm:.0f}"

    def _on_type_changed(self, index: int):
        """Update dimensions when type changes."""
        ftype = self.type_combo.itemData(index)
        preset = FURNITURE_PRESETS.get(ftype, (500, 500, "rect"))
        self.width_input.setText(self._format_for_input(preset[0]))
        self.height_input.setText(self._format_for_input(preset[1]))

    def accept(self):
        try:
            self.result_type = self.type_combo.currentData()
            self.result_width = Units.parse_length(self.width_input.text(), self.unit)
            self.result_height = Units.parse_length(self.height_input.text(), self.unit)
            self.result_label = self.label_input.text().strip()
            super().accept()
        except ValueError:
            self.width_input.selectAll()
            self.width_input.setFocus()

    def get_furniture_type(self) -> FurnitureType:
        return self.result_type

    def get_width_mm(self) -> float:
        return self.result_width

    def get_height_mm(self) -> float:
        return self.result_height

    def get_color(self) -> str:
        return self.result_color

    def get_label(self) -> str:
        return self.result_label

    def _update_color_button(self):
        """Update color button background."""
        self.color_btn.setStyleSheet(
            f"background-color: {self.result_color}; border: 1px solid #666;"
        )

    def _pick_color(self):
        """Open color picker dialog."""
        color = QColorDialog.getColor(QColor(self.result_color), self, "Select Color")
        if color.isValid():
            self.result_color = color.name()
            self._update_color_button()
