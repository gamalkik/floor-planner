"""Measurement line graphics item with draggable endpoints - architectural style."""
import math
from PyQt6.QtWidgets import (
    QGraphicsLineItem, QGraphicsSimpleTextItem, QGraphicsEllipseItem,
    QGraphicsItem, QGraphicsPathItem
)
from PyQt6.QtCore import Qt, QPointF, QRectF
from PyQt6.QtGui import QPen, QColor, QFont, QPainterPath, QPainterPathStroker, QBrush


class MeasurementEndpointItem(QGraphicsEllipseItem):
    """Draggable endpoint for measurement line."""

    RADIUS = 8

    def __init__(self, parent_measurement: "MeasurementLineItem", is_start: bool):
        super().__init__(-self.RADIUS, -self.RADIUS, self.RADIUS * 2, self.RADIUS * 2)
        self.parent_measurement = parent_measurement
        self.is_start = is_start

        self.setBrush(QColor(50, 50, 50))
        self.setPen(QPen(QColor(30, 30, 30), 1))
        self.setZValue(11)

        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsMovable, True)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsSelectable, True)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemSendsGeometryChanges, True)
        self.setAcceptHoverEvents(True)

    def itemChange(self, change, value):
        if change == QGraphicsItem.GraphicsItemChange.ItemPositionChange and self.scene():
            new_pos = value
            self.parent_measurement.on_endpoint_moved(self.is_start, new_pos)
        return super().itemChange(change, value)

    def hoverEnterEvent(self, event):
        self.setBrush(QColor(100, 100, 100))
        self.setCursor(Qt.CursorShape.SizeAllCursor)
        super().hoverEnterEvent(event)

    def hoverLeaveEvent(self, event):
        self.setBrush(QColor(50, 50, 50))
        self.setCursor(Qt.CursorShape.ArrowCursor)
        super().hoverLeaveEvent(event)


class MeasurementLineItem(QGraphicsPathItem):
    """Architectural dimension line with extension lines and tick marks."""

    LINE_COLOR = QColor(30, 30, 30)
    SELECTED_COLOR = QColor(255, 100, 0)
    LINE_WIDTH = 1.5
    EXTENSION_LENGTH = 80  # How far extension lines extend beyond the dimension line
    TICK_SIZE = 20  # Size of the tick marks

    def __init__(self, measurement_id: str, x1: float, y1: float, x2: float, y2: float,
                 length_text: str = "", scene=None):
        super().__init__()
        self.measurement_id = measurement_id
        self._scene = scene
        self._moved_callback = None
        self._x1, self._y1, self._x2, self._y2 = x1, y1, x2, y2

        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsSelectable, True)
        self.setAcceptHoverEvents(True)

        self.normal_pen = QPen(self.LINE_COLOR, self.LINE_WIDTH)
        self.selected_pen = QPen(self.SELECTED_COLOR, self.LINE_WIDTH)
        self.setPen(self.normal_pen)
        self.setBrush(QBrush(Qt.BrushStyle.NoBrush))
        self.setZValue(4)

        # Distance label
        self.label = QGraphicsSimpleTextItem(length_text)
        font = QFont("Arial")
        font.setPixelSize(60)
        font.setBold(True)
        self.label.setFont(font)
        self.label.setBrush(self.LINE_COLOR)
        self.label.setZValue(10)

        # Draggable endpoints
        self.start_endpoint = MeasurementEndpointItem(self, is_start=True)
        self.end_endpoint = MeasurementEndpointItem(self, is_start=False)
        self.start_endpoint.setPos(x1, y1)
        self.end_endpoint.setPos(x2, y2)

        self._build_path()
        self._update_label_position()

    def _build_path(self):
        """Build the dimension line path with extension lines and ticks."""
        path = QPainterPath()

        x1, y1, x2, y2 = self._x1, self._y1, self._x2, self._y2

        # Calculate direction and perpendicular
        dx = x2 - x1
        dy = y2 - y1
        length = math.sqrt(dx * dx + dy * dy)
        if length < 0.001:
            self.setPath(path)
            return

        # Unit vectors
        dir_x = dx / length
        dir_y = dy / length
        perp_x = -dir_y
        perp_y = dir_x

        # Extension lines (perpendicular lines at endpoints)
        ext_inner = 15  # Start a bit away from endpoint
        ext_outer = self.EXTENSION_LENGTH

        # Start extension line
        path.moveTo(x1 + perp_x * ext_inner, y1 + perp_y * ext_inner)
        path.lineTo(x1 + perp_x * ext_outer, y1 + perp_y * ext_outer)

        # End extension line
        path.moveTo(x2 + perp_x * ext_inner, y2 + perp_y * ext_inner)
        path.lineTo(x2 + perp_x * ext_outer, y2 + perp_y * ext_outer)

        # Main dimension line (offset from endpoints, between extension lines)
        dim_offset = ext_outer - 20  # Position of dimension line
        dim_x1 = x1 + perp_x * dim_offset
        dim_y1 = y1 + perp_y * dim_offset
        dim_x2 = x2 + perp_x * dim_offset
        dim_y2 = y2 + perp_y * dim_offset

        path.moveTo(dim_x1, dim_y1)
        path.lineTo(dim_x2, dim_y2)

        # Tick marks at ends (small diagonal lines)
        tick = self.TICK_SIZE
        # Start tick (angled line)
        path.moveTo(dim_x1 - dir_x * tick/2 + perp_x * tick/2,
                    dim_y1 - dir_y * tick/2 + perp_y * tick/2)
        path.lineTo(dim_x1 + dir_x * tick/2 - perp_x * tick/2,
                    dim_y1 + dir_y * tick/2 - perp_y * tick/2)

        # End tick (angled line)
        path.moveTo(dim_x2 - dir_x * tick/2 + perp_x * tick/2,
                    dim_y2 - dir_y * tick/2 + perp_y * tick/2)
        path.lineTo(dim_x2 + dir_x * tick/2 - perp_x * tick/2,
                    dim_y2 + dir_y * tick/2 - perp_y * tick/2)

        self.setPath(path)

    def line(self):
        """Return a line-like object for compatibility."""
        class FakeLine:
            def __init__(self, x1, y1, x2, y2):
                self._x1, self._y1, self._x2, self._y2 = x1, y1, x2, y2
            def x1(self): return self._x1
            def y1(self): return self._y1
            def x2(self): return self._x2
            def y2(self): return self._y2
            def p1(self): return QPointF(self._x1, self._y1)
            def p2(self): return QPointF(self._x2, self._y2)
        return FakeLine(self._x1, self._y1, self._x2, self._y2)

    def setLine(self, x1, y1, x2, y2):
        """Set line coordinates."""
        self._x1, self._y1, self._x2, self._y2 = x1, y1, x2, y2
        self._build_path()

    def set_moved_callback(self, callback):
        """Set callback for when endpoints are moved."""
        self._moved_callback = callback

    def set_length_text(self, text: str):
        """Update the length label text."""
        self.label.setText(text)
        self._update_label_position()

    def update_endpoints(self, x1: float, y1: float, x2: float, y2: float):
        """Update line endpoints."""
        self._x1, self._y1, self._x2, self._y2 = x1, y1, x2, y2
        self._build_path()
        self.start_endpoint.setPos(x1, y1)
        self.end_endpoint.setPos(x2, y2)
        self._update_label_position()

    def on_endpoint_moved(self, is_start: bool, new_pos: QPointF):
        """Called when an endpoint is dragged."""
        if is_start:
            self._x1, self._y1 = new_pos.x(), new_pos.y()
        else:
            self._x2, self._y2 = new_pos.x(), new_pos.y()
        self._build_path()
        self._update_label_position()

        if self._moved_callback:
            self._moved_callback(self.measurement_id, self._x1, self._y1, self._x2, self._y2)

    def _update_label_position(self):
        """Position label centered on the dimension line."""
        x1, y1, x2, y2 = self._x1, self._y1, self._x2, self._y2

        dx = x2 - x1
        dy = y2 - y1
        length = math.sqrt(dx * dx + dy * dy)
        if length < 0.001:
            return

        # Perpendicular offset to match dimension line position
        perp_x = -dy / length
        perp_y = dx / length
        dim_offset = self.EXTENSION_LENGTH - 20

        # Midpoint of dimension line
        mid_x = (x1 + x2) / 2 + perp_x * dim_offset
        mid_y = (y1 + y2) / 2 + perp_y * dim_offset

        bounds = self.label.boundingRect()

        # Position label centered, offset slightly above the line
        label_x = mid_x - bounds.width() / 2
        label_y = mid_y - bounds.height() - 10

        self.label.setPos(label_x, label_y)

    def shape(self) -> QPainterPath:
        """Return wider path for easier selection."""
        stroker = QPainterPathStroker()
        stroker.setWidth(30)
        return stroker.createStroke(self.path())

    def hoverEnterEvent(self, event):
        if not self.isSelected():
            pen = QPen(self.LINE_COLOR.lighter(150), self.LINE_WIDTH)
            self.setPen(pen)
        super().hoverEnterEvent(event)

    def hoverLeaveEvent(self, event):
        if not self.isSelected():
            self.setPen(self.normal_pen)
        super().hoverLeaveEvent(event)

    def itemChange(self, change, value):
        if change == QGraphicsItem.GraphicsItemChange.ItemSelectedChange:
            if value:
                self.setPen(self.selected_pen)
            else:
                self.setPen(self.normal_pen)
        return super().itemChange(change, value)

    def add_to_scene(self, scene):
        """Add measurement and all its parts to scene."""
        scene.addItem(self)
        scene.addItem(self.label)
        scene.addItem(self.start_endpoint)
        scene.addItem(self.end_endpoint)

    def remove_from_scene(self, scene):
        """Remove measurement and all its parts from scene."""
        scene.removeItem(self.start_endpoint)
        scene.removeItem(self.end_endpoint)
        scene.removeItem(self.label)
        scene.removeItem(self)
