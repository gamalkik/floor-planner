"""Room label graphics item."""
from PyQt6.QtWidgets import QGraphicsSimpleTextItem, QGraphicsItem
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont, QColor, QBrush


class RoomLabelItem(QGraphicsSimpleTextItem):
    """Text label for a room."""

    def __init__(self, room_id: str, name: str, x: float, y: float):
        super().__init__(name)
        self.room_id = room_id

        self.setFont(QFont("Arial", 12, QFont.Weight.Bold))
        self.setBrush(QBrush(QColor(80, 80, 80)))
        self.setPos(x, y)

        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsMovable, True)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsSelectable, True)
        self.setAcceptHoverEvents(True)
        self.setZValue(8)

    def update_text(self, name: str):
        """Update the room name."""
        self.setText(name)
