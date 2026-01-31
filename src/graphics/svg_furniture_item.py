"""SVG-based furniture graphics item for custom symbols."""
import math
from PyQt6.QtWidgets import QGraphicsItem, QGraphicsRectItem, QMenu
from PyQt6.QtCore import Qt, QRectF, QPointF
from PyQt6.QtGui import QPen, QBrush, QColor, QPainter
from PyQt6.QtSvg import QSvgRenderer


class SvgFurnitureItem(QGraphicsRectItem):
    """Furniture item rendered from an SVG file."""

    STROKE_COLOR = QColor(0, 0, 0)
    HOVER_COLOR = QColor(240, 240, 255)
    SELECTED_COLOR = QColor(220, 240, 255)

    def __init__(self, furniture_id: str, svg_path: str,
                 x: float, y: float, width: float, height: float,
                 rotation: float, label: str = ""):
        super().__init__(-width/2, -height/2, width, height)
        self.furniture_id = furniture_id
        self._svg_path = svg_path
        self._width = width
        self._height = height
        self._label = label
        self._renderer: QSvgRenderer | None = None

        # Load SVG
        self._load_svg()

        self.setPos(x, y)
        self.setRotation(rotation)

        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsMovable, True)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsSelectable, True)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemSendsGeometryChanges, True)
        self.setAcceptHoverEvents(True)
        self.setZValue(6)

        # Invisible rect (SVG rendered in paint)
        self.setPen(QPen(Qt.PenStyle.NoPen))
        self.setBrush(QBrush(Qt.BrushStyle.NoBrush))

    def _load_svg(self):
        """Load SVG from file path."""
        if self._svg_path:
            self._renderer = QSvgRenderer(self._svg_path)
            if not self._renderer.isValid():
                self._renderer = None

    def paint(self, painter: QPainter, option, widget=None):
        """Paint the SVG scaled to item bounds."""
        if self._renderer and self._renderer.isValid():
            # Render SVG centered in bounding rect
            self._renderer.render(painter, self.rect())
        else:
            # Fallback: draw a placeholder rect with X
            painter.setPen(QPen(self.STROKE_COLOR, 2))
            painter.setBrush(QBrush(QColor(255, 255, 255)))
            painter.drawRect(self.rect())
            # Draw X to indicate missing SVG
            rect = self.rect()
            painter.drawLine(rect.topLeft(), rect.bottomRight())
            painter.drawLine(rect.topRight(), rect.bottomLeft())

        # Draw selection highlight
        if self.isSelected():
            painter.setPen(QPen(QColor(100, 150, 255), 2, Qt.PenStyle.DashLine))
            painter.setBrush(QBrush(Qt.BrushStyle.NoBrush))
            painter.drawRect(self.rect())

    def hoverEnterEvent(self, event):
        self.update()
        super().hoverEnterEvent(event)

    def hoverLeaveEvent(self, event):
        self.update()
        super().hoverLeaveEvent(event)

    def itemChange(self, change, value):
        if change == QGraphicsItem.GraphicsItemChange.ItemSelectedChange:
            self.update()
        elif change == QGraphicsItem.GraphicsItemChange.ItemPositionChange:
            scene = self.scene()
            if scene and hasattr(scene, 'on_furniture_moved'):
                scene.on_furniture_moved(self.furniture_id, value.x(), value.y())
        return super().itemChange(change, value)

    def update_geometry(self, width: float, height: float):
        """Update furniture dimensions."""
        self._width = width
        self._height = height
        self.setRect(-width/2, -height/2, width, height)

    def get_width(self) -> float:
        return self._width

    def get_height(self) -> float:
        return self._height

    def get_svg_path(self) -> str:
        return self._svg_path

    def set_svg_path(self, path: str):
        """Update SVG file path and reload."""
        self._svg_path = path
        self._load_svg()
        self.update()

    def contextMenuEvent(self, event):
        """Show context menu on right-click."""
        menu = QMenu()
        edit_action = menu.addAction("Edit Properties...")
        delete_action = menu.addAction("Delete")

        action = menu.exec(event.screenPos())
        if action == edit_action:
            scene = self.scene()
            if scene and hasattr(scene, 'on_furniture_edit_requested'):
                scene.on_furniture_edit_requested(self.furniture_id)
        elif action == delete_action:
            scene = self.scene()
            if scene and hasattr(scene, 'on_furniture_delete_requested'):
                scene.on_furniture_delete_requested(self.furniture_id)
