"""PDF export dialog."""
from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel,
                             QLineEdit, QPushButton, QComboBox, QCheckBox,
                             QFileDialog, QSpinBox)
from PyQt6.QtCore import Qt


class ExportDialog(QDialog):
    """Dialog for PDF export settings."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Export to PDF")
        self.setModal(True)
        self.filepath = None

        layout = QVBoxLayout(self)

        # Paper size
        size_layout = QHBoxLayout()
        size_layout.addWidget(QLabel("Paper Size:"))
        self.paper_combo = QComboBox()
        self.paper_combo.addItems(["A4", "A3", "Letter", "Legal"])
        size_layout.addWidget(self.paper_combo)
        layout.addLayout(size_layout)

        # Orientation
        orient_layout = QHBoxLayout()
        orient_layout.addWidget(QLabel("Orientation:"))
        self.orient_combo = QComboBox()
        self.orient_combo.addItems(["Landscape", "Portrait"])
        orient_layout.addWidget(self.orient_combo)
        layout.addLayout(orient_layout)

        # Scale
        scale_layout = QHBoxLayout()
        scale_layout.addWidget(QLabel("Scale: 1:"))
        self.scale_spin = QSpinBox()
        self.scale_spin.setRange(1, 500)
        self.scale_spin.setValue(100)
        scale_layout.addWidget(self.scale_spin)
        layout.addLayout(scale_layout)

        # Options
        self.include_dims = QCheckBox("Include dimensions")
        self.include_dims.setChecked(True)
        layout.addWidget(self.include_dims)

        # Buttons
        btn_layout = QHBoxLayout()
        export_btn = QPushButton("Export...")
        export_btn.clicked.connect(self._on_export)
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(export_btn)
        btn_layout.addWidget(cancel_btn)
        layout.addLayout(btn_layout)

    def _on_export(self):
        filepath, _ = QFileDialog.getSaveFileName(
            self, "Export PDF", "", "PDF Files (*.pdf)")
        if filepath:
            self.filepath = filepath
            self.accept()

    def get_settings(self) -> dict:
        return {
            "filepath": self.filepath,
            "paper_size": self.paper_combo.currentText(),
            "orientation": self.orient_combo.currentText(),
            "scale": self.scale_spin.value(),
            "include_dimensions": self.include_dims.isChecked()
        }
