"""Door/Window opening graphics item."""
import math
from PyQt6.QtWidgets import QGraphicsItem, QGraphicsRectItem, QGraphicsPathItem
from PyQt6.QtCore import Qt, QRectF, QPointF
from PyQt6.QtGui import QPen, QBrush, QColor, QPainterPath
from src.models.opening import OpeningType


class OpeningItem(QGraphicsPathItem):
    """Visual representation of a door or window."""

    DOOR_COLOR = QColor(139, 69, 19)  # Brown
    WINDOW_COLOR = QColor(135, 206, 235)  # Light blue

    def __init__(self, opening_id: str, opening_type: OpeningType,
                 x: float, y: float, width: float, angle: float):
        super().__init__()
        self.opening_id = opening_id
        self.opening_type = opening_type
        self._width = width
        self._angle = angle

        self.setPos(x, y)
        self.setRotation(math.degrees(angle))
        self._build_path()

        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsSelectable, True)
        self.setAcceptHoverEvents(True)
        self.setZValue(7)

    def _build_path(self):
        """Build the path for door or window symbol."""
        path = QPainterPath()
        half_w = self._width / 2

        if self.opening_type == OpeningType.DOOR:
            # Door symbol: gap in wall with swing arc
            path.moveTo(-half_w, -5)
            path.lineTo(-half_w, 5)
            path.moveTo(half_w, -5)
            path.lineTo(half_w, 5)
            # Door swing arc
            path.moveTo(-half_w, 0)
            path.arcTo(QRectF(-half_w, 0, self._width, self._width),
                      90, -90)
            self.setPen(QPen(self.DOOR_COLOR, 2))
            self.setBrush(QBrush(Qt.BrushStyle.NoBrush))
        else:
            # Window symbol: double line
            path.addRect(QRectF(-half_w, -4, self._width, 8))
            path.moveTo(0, -4)
            path.lineTo(0, 4)
            self.setPen(QPen(self.WINDOW_COLOR, 2))
            self.setBrush(QBrush(self.WINDOW_COLOR.lighter(150)))

        self.setPath(path)

    def update_position(self, x: float, y: float, angle: float):
        """Update opening position and angle."""
        self.setPos(x, y)
        self.setRotation(math.degrees(angle))
