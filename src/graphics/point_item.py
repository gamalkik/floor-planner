"""Draggable point/vertex graphics item."""
from PyQt6.QtWidgets import QGraphicsEllipseItem, QGraphicsItem
from PyQt6.QtCore import Qt, QRectF
from PyQt6.QtGui import QPen, QBrush, QColor


class PointItem(QGraphicsEllipseItem):
    """Visual representation of a Point vertex."""

    RADIUS = 5
    NORMAL_COLOR = QColor(0, 100, 200)
    HOVER_COLOR = QColor(0, 150, 255)
    SELECTED_COLOR = QColor(255, 100, 0)

    def __init__(self, point_id: str, x: float, y: float):
        super().__init__(-self.RADIUS, -self.RADIUS,
                         self.RADIUS * 2, self.RADIUS * 2)
        self.point_id = point_id
        self.setPos(x, y)

        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsMovable, True)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsSelectable, True)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemSendsGeometryChanges, True)
        self.setAcceptHoverEvents(True)

        self.setPen(QPen(Qt.GlobalColor.black, 1))
        self.setBrush(QBrush(self.NORMAL_COLOR))
        self.setZValue(10)  # Points on top of walls

    def hoverEnterEvent(self, event):
        if not self.isSelected():
            self.setBrush(QBrush(self.HOVER_COLOR))
        super().hoverEnterEvent(event)

    def hoverLeaveEvent(self, event):
        if not self.isSelected():
            self.setBrush(QBrush(self.NORMAL_COLOR))
        super().hoverLeaveEvent(event)

    def itemChange(self, change, value):
        if change == QGraphicsItem.GraphicsItemChange.ItemSelectedChange:
            if value:
                self.setBrush(QBrush(self.SELECTED_COLOR))
            else:
                self.setBrush(QBrush(self.NORMAL_COLOR))
        elif change == QGraphicsItem.GraphicsItemChange.ItemPositionChange:
            # Notify scene of position change for updating connected walls
            scene = self.scene()
            if scene and hasattr(scene, 'on_point_moved'):
                scene.on_point_moved(self.point_id, value.x(), value.y())
        return super().itemChange(change, value)
