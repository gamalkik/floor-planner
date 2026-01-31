"""Properties panel for editing selected items."""
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QFormLayout, QLabel,
                             QLineEdit, QPushButton, QGroupBox, QColorDialog,
                             QTextEdit, QSpinBox)
from PyQt6.QtCore import pyqtSignal

from src.models.units import Units, LengthUnit
from src.graphics.point_item import PointItem
from src.graphics.wall_item import WallItem
from src.graphics.room_label_item import RoomLabelItem
from src.graphics.textbox_item import TextBoxItem


class PropertiesPanel(QWidget):
    """Panel showing properties of selected item."""

    property_changed = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumWidth(200)
        self.setMaximumWidth(250)

        self._layout = QVBoxLayout(self)
        self._layout.setContentsMargins(5, 5, 5, 5)

        self._title = QLabel("No Selection")
        self._title.setStyleSheet("font-weight: bold; font-size: 12px;")
        self._layout.addWidget(self._title)

        self._content = QWidget()
        self._content_layout = QFormLayout(self._content)
        self._layout.addWidget(self._content)

        self._layout.addStretch()

        self._current_item = None
        self._floor = None
        self._unit = LengthUnit.METERS

    def set_floor(self, floor):
        self._floor = floor

    def set_unit(self, unit: LengthUnit):
        self._unit = unit
        if self._current_item:
            self.update_selection(self._current_item)

    def update_selection(self, item):
        """Update panel to show selected item's properties."""
        self._current_item = item
        self._clear_content()

        if item is None:
            self._title.setText("No Selection")
            return

        if isinstance(item, PointItem):
            self._show_point_properties(item)
        elif isinstance(item, WallItem):
            self._show_wall_properties(item)
        elif isinstance(item, RoomLabelItem):
            self._show_room_properties(item)
        elif isinstance(item, TextBoxItem):
            self._show_textbox_properties(item)

    def _clear_content(self):
        while self._content_layout.count():
            child = self._content_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()

    def _show_point_properties(self, item: PointItem):
        self._title.setText("Point")
        if not self._floor:
            return

        point = self._floor.get_point(item.point_id)
        if not point:
            return

        x_edit = QLineEdit(f"{point.x:.1f}")
        y_edit = QLineEdit(f"{point.y:.1f}")

        self._content_layout.addRow("X:", x_edit)
        self._content_layout.addRow("Y:", y_edit)

    def _show_wall_properties(self, item: WallItem):
        self._title.setText("Wall")
        if not self._floor:
            return

        wall = self._floor.get_wall(item.wall_id)
        if not wall:
            return

        p1 = self._floor.get_point(wall.start_point_id)
        p2 = self._floor.get_point(wall.end_point_id)
        if not p1 or not p2:
            return

        length = p1.distance_to(p2)
        length_text = Units.format_length(length, self._unit)

        self._content_layout.addRow("Length:", QLabel(length_text))
        self._content_layout.addRow("Thickness:", QLabel(f"{wall.thickness:.0f} mm"))

    def _show_room_properties(self, item: RoomLabelItem):
        self._title.setText("Room")
        if not self._floor:
            return

        room = self._floor.rooms.get(item.room_id)
        if not room:
            return

        name_edit = QLineEdit(room.name)
        name_edit.textChanged.connect(lambda t: self._update_room_name(room, item, t))
        self._content_layout.addRow("Name:", name_edit)

        color_btn = QPushButton()
        color_btn.setStyleSheet(f"background-color: {room.fill_color};")
        color_btn.clicked.connect(lambda: self._pick_room_color(room, color_btn))
        self._content_layout.addRow("Color:", color_btn)

    def _update_room_name(self, room, item: RoomLabelItem, name: str):
        room.name = name
        item.update_text(name)

    def _pick_room_color(self, room, btn):
        color = QColorDialog.getColor()
        if color.isValid():
            room.fill_color = color.name()
            btn.setStyleSheet(f"background-color: {room.fill_color};")

    def _show_textbox_properties(self, item: TextBoxItem):
        self._title.setText("Text Box")
        if not self._floor:
            return

        textbox = self._floor.get_textbox(item.textbox_id)
        if not textbox:
            return

        # Multi-line text edit
        text_edit = QTextEdit()
        text_edit.setPlainText(textbox.text)
        text_edit.setMaximumHeight(100)
        text_edit.textChanged.connect(lambda: self._update_textbox_text(textbox, item, text_edit))
        self._content_layout.addRow("Text:", text_edit)

        # Font size
        size_spin = QSpinBox()
        size_spin.setRange(8, 72)
        size_spin.setValue(textbox.font_size)
        size_spin.valueChanged.connect(lambda v: self._update_textbox_font_size(textbox, item, v))
        self._content_layout.addRow("Font Size:", size_spin)

        # Text color
        text_color_btn = QPushButton()
        text_color_btn.setStyleSheet(f"background-color: {textbox.text_color};")
        text_color_btn.clicked.connect(lambda: self._pick_textbox_text_color(textbox, item, text_color_btn))
        self._content_layout.addRow("Text Color:", text_color_btn)

        # Background color
        bg_color_btn = QPushButton()
        bg_color_btn.setStyleSheet(f"background-color: {textbox.background_color};")
        bg_color_btn.clicked.connect(lambda: self._pick_textbox_bg_color(textbox, item, bg_color_btn))
        self._content_layout.addRow("Background:", bg_color_btn)

        # Width
        width_spin = QSpinBox()
        width_spin.setRange(20, 2000)
        width_spin.setValue(int(item.get_width()))
        width_spin.valueChanged.connect(lambda v: self._update_textbox_width(textbox, item, v))
        self._content_layout.addRow("Width:", width_spin)

        # Height
        height_spin = QSpinBox()
        height_spin.setRange(20, 2000)
        height_spin.setValue(int(item.get_height()))
        height_spin.valueChanged.connect(lambda v: self._update_textbox_height(textbox, item, v))
        self._content_layout.addRow("Height:", height_spin)

    def _update_textbox_text(self, textbox, item: TextBoxItem, text_edit: QTextEdit):
        textbox.text = text_edit.toPlainText()
        item.update_text(textbox.text)

    def _update_textbox_font_size(self, textbox, item: TextBoxItem, size: int):
        textbox.font_size = size
        item.update_font_size(size)

    def _pick_textbox_text_color(self, textbox, item: TextBoxItem, btn):
        color = QColorDialog.getColor()
        if color.isValid():
            textbox.text_color = color.name()
            item.update_text_color(textbox.text_color)
            btn.setStyleSheet(f"background-color: {textbox.text_color};")

    def _pick_textbox_bg_color(self, textbox, item: TextBoxItem, btn):
        color = QColorDialog.getColor()
        if color.isValid():
            textbox.background_color = color.name()
            item.update_background_color(textbox.background_color)
            btn.setStyleSheet(f"background-color: {textbox.background_color};")

    def _update_textbox_width(self, textbox, item: TextBoxItem, width: int):
        textbox.width = float(width)
        item.update_size(textbox.width, textbox.height)

    def _update_textbox_height(self, textbox, item: TextBoxItem, height: int):
        textbox.height = float(height)
        item.update_size(textbox.width, textbox.height)
