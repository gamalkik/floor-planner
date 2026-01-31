"""Dialog for entering wall length."""
from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel,
                             QLineEdit, QPushButton, QComboBox)
from PyQt6.QtCore import Qt
from src.models.units import Units, LengthUnit


class LengthDialog(QDialog):
    """Dialog to input wall length."""

    def __init__(self, current_length: float, unit: LengthUnit, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Wall Length")
        self.setModal(True)
        self.unit = unit
        self.result_mm = current_length

        layout = QVBoxLayout(self)

        # Length input
        input_layout = QHBoxLayout()
        input_layout.addWidget(QLabel("Length:"))

        self.length_input = QLineEdit()
        self.length_input.setText(self._format_for_input(current_length))
        self.length_input.selectAll()
        input_layout.addWidget(self.length_input)

        self.unit_label = QLabel(self._get_unit_suffix())
        input_layout.addWidget(self.unit_label)

        layout.addLayout(input_layout)

        # Buttons
        btn_layout = QHBoxLayout()
        ok_btn = QPushButton("OK")
        ok_btn.clicked.connect(self.accept)
        ok_btn.setDefault(True)
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)

        btn_layout.addWidget(ok_btn)
        btn_layout.addWidget(cancel_btn)
        layout.addLayout(btn_layout)

        self.length_input.returnPressed.connect(self.accept)

    def _format_for_input(self, mm: float) -> str:
        if self.unit == LengthUnit.METERS:
            return f"{Units.mm_to_m(mm):.2f}"
        elif self.unit == LengthUnit.INCHES:
            return f"{Units.mm_to_inches(mm):.2f}"
        elif self.unit == LengthUnit.FEET_INCHES:
            feet, inches = Units.mm_to_feet_inches(mm)
            return f"{feet}' {inches:.1f}\""
        return f"{mm:.0f}"

    def _get_unit_suffix(self) -> str:
        if self.unit == LengthUnit.METERS:
            return "m"
        elif self.unit == LengthUnit.INCHES:
            return "in"
        elif self.unit == LengthUnit.FEET_INCHES:
            return ""
        return "mm"

    def accept(self):
        try:
            self.result_mm = Units.parse_length(self.length_input.text(), self.unit)
            super().accept()
        except ValueError:
            self.length_input.selectAll()
            self.length_input.setFocus()

    def get_length_mm(self) -> float:
        return self.result_mm
