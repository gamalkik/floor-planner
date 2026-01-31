"""Scale bar reference graphic."""
from PyQt6.QtWidgets import QGraphicsItem, QGraphicsRectItem
from PyQt6.QtCore import Qt, QRectF
from PyQt6.QtGui import QPen, QBrush, QColor, QFont, QPainter
from src.models.units import Units, LengthUnit


class ScaleBarItem(QGraphicsItem):
    """Visual scale bar for reference."""

    def __init__(self, unit: LengthUnit = LengthUnit.METERS):
        super().__init__()
        self.unit = unit
        self._update_scale()
        self.setZValue(100)  # Always on top

    def _update_scale(self):
        """Calculate scale bar dimensions based on unit."""
        # Reference lengths in mm
        if self.unit == LengthUnit.METERS:
            self.ref_length_mm = 1000  # 1 meter
            self.label_text = "1 m"
        elif self.unit == LengthUnit.INCHES:
            self.ref_length_mm = 12 * 25.4  # 12 inches = 1 foot
            self.label_text = "12 in"
        elif self.unit == LengthUnit.FEET_INCHES:
            self.ref_length_mm = 304.8  # 1 foot
            self.label_text = "1 ft"
        else:  # mm
            self.ref_length_mm = 1000  # 1000 mm
            self.label_text = "1000 mm"

        self.bar_height = 30
        self.tick_height = 15

    def set_unit(self, unit: LengthUnit):
        """Update unit and refresh."""
        self.unit = unit
        self._update_scale()
        self.update()

    def boundingRect(self) -> QRectF:
        return QRectF(0, 0, self.ref_length_mm + 20, self.bar_height + 100)

    def paint(self, painter: QPainter, option, widget):
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        pen = QPen(QColor(0, 0, 0), 4)
        painter.setPen(pen)

        # Main horizontal line
        y = self.bar_height
        painter.drawLine(0, y, int(self.ref_length_mm), y)

        # End ticks
        painter.drawLine(0, y - self.tick_height, 0, y + self.tick_height)
        painter.drawLine(int(self.ref_length_mm), y - self.tick_height,
                        int(self.ref_length_mm), y + self.tick_height)

        # Middle tick
        mid = int(self.ref_length_mm / 2)
        painter.drawLine(mid, y - self.tick_height // 2,
                        mid, y + self.tick_height // 2)

        # Alternating fill pattern
        painter.setBrush(QBrush(QColor(0, 0, 0)))
        painter.drawRect(0, y - 8, mid, 16)
        painter.setBrush(QBrush(QColor(255, 255, 255)))
        painter.setPen(QPen(QColor(0, 0, 0), 2))
        painter.drawRect(mid, y - 8, mid, 16)

        # Label
        font = QFont("Arial")
        font.setPixelSize(60)
        font.setBold(True)
        painter.setFont(font)
        painter.setPen(QPen(QColor(0, 0, 0)))

        text_rect = QRectF(0, y + 25, self.ref_length_mm, 80)
        painter.drawText(text_rect, Qt.AlignmentFlag.AlignHCenter, self.label_text)
