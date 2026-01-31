"""Wall graphics item with length label and hatch pattern."""
import math
from PyQt6.QtWidgets import QGraphicsPolygonItem, QGraphicsSimpleTextItem, QGraphicsItem
from PyQt6.QtCore import Qt, QPointF, QRectF
from PyQt6.QtGui import QPen, QColor, QFont, QPainterPath, QPolygonF, QBrush, QPainter


class WallItem(QGraphicsPolygonItem):
    """Visual representation of a Wall segment with hatch pattern."""

    NORMAL_COLOR = QColor(50, 50, 50)
    HOVER_COLOR = QColor(100, 100, 100)
    SELECTED_COLOR = QColor(255, 100, 0)
    WALL_THICKNESS = 40  # Scene units (thicker wall)
    HATCH_SPACING = 12   # Space between hatch lines
    EXTENSION_LENGTH = 350  # How far extension lines extend
    TICK_SIZE = 20  # Size of tick marks
    DIM_LINE_OFFSET = 300  # Distance from wall edge to dimension line (doubled)

    def __init__(self, wall_id: str, x1: float, y1: float, x2: float, y2: float,
                 length_text: str = "", centroid: tuple[float, float] = None):
        super().__init__()
        self.wall_id = wall_id
        self._centroid = centroid
        self._x1, self._y1, self._x2, self._y2 = x1, y1, x2, y2

        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsSelectable, True)
        self.setAcceptHoverEvents(True)

        # Pens for outline
        self.normal_pen = QPen(self.NORMAL_COLOR, 2)
        self.hover_pen = QPen(self.HOVER_COLOR, 2)
        self.selected_pen = QPen(self.SELECTED_COLOR, 2)
        self.setPen(self.normal_pen)
        self.setBrush(QBrush(Qt.BrushStyle.NoBrush))  # No fill, we draw hatch manually
        self.setZValue(5)

        # Build wall polygon
        self._update_polygon()

        # Length label
        self.label = QGraphicsSimpleTextItem(length_text)
        font = QFont("Arial")
        font.setPixelSize(60)
        font.setBold(True)
        self.label.setFont(font)
        self.label.setBrush(QColor(0, 0, 0))
        self.label.setZValue(10)

        # Dimension line (extension lines + ticks)
        from PyQt6.QtWidgets import QGraphicsPathItem
        self.dim_line = QGraphicsPathItem()
        self.dim_line.setPen(QPen(self.NORMAL_COLOR, 1.5))
        self.dim_line.setZValue(4)
        self._build_dimension_path()
        self._update_label_position()

    def _update_polygon(self):
        """Build rectangle polygon for wall thickness, extended for corner joins."""
        dx = self._x2 - self._x1
        dy = self._y2 - self._y1
        length = math.sqrt(dx * dx + dy * dy)
        if length < 0.001:
            return

        # Direction unit vector
        dir_x = dx / length
        dir_y = dy / length

        # Perpendicular unit vector
        perp_x = -dir_y * (self.WALL_THICKNESS / 2)
        perp_y = dir_x * (self.WALL_THICKNESS / 2)

        # Extend wall beyond endpoints by half thickness for corner overlap
        extend = self.WALL_THICKNESS / 2
        x1_ext = self._x1 - dir_x * extend
        y1_ext = self._y1 - dir_y * extend
        x2_ext = self._x2 + dir_x * extend
        y2_ext = self._y2 + dir_y * extend

        # Four corners of extended wall rectangle
        polygon = QPolygonF([
            QPointF(x1_ext + perp_x, y1_ext + perp_y),
            QPointF(x2_ext + perp_x, y2_ext + perp_y),
            QPointF(x2_ext - perp_x, y2_ext - perp_y),
            QPointF(x1_ext - perp_x, y1_ext - perp_y),
        ])
        self.setPolygon(polygon)

    def _build_dimension_path(self):
        """Build the dimension line path with extension lines and ticks."""
        path = QPainterPath()

        x1, y1, x2, y2 = self._x1, self._y1, self._x2, self._y2

        dx = x2 - x1
        dy = y2 - y1
        length = math.sqrt(dx * dx + dy * dy)
        if length < 0.001:
            self.dim_line.setPath(path)
            return

        # Unit vectors
        dir_x = dx / length
        dir_y = dy / length
        perp_x = -dir_y
        perp_y = dir_x

        # Determine which side to draw (away from centroid)
        if self._centroid:
            cx, cy = self._centroid
            mid_x = (x1 + x2) / 2
            mid_y = (y1 + y2) / 2
            to_center_x = cx - mid_x
            to_center_y = cy - mid_y
            dot = perp_x * to_center_x + perp_y * to_center_y
            if dot > 0:
                perp_x = -perp_x
                perp_y = -perp_y

        # Offset from wall edge
        wall_edge = self.WALL_THICKNESS / 2
        ext_start = wall_edge + 15
        ext_end = wall_edge + self.EXTENSION_LENGTH
        dim_offset = wall_edge + self.DIM_LINE_OFFSET

        # Adjust endpoints inward to interior wall faces
        # (wall endpoints are at centerlines, move inward by half wall thickness)
        interior_offset = self.WALL_THICKNESS / 2
        x1_int = x1 + dir_x * interior_offset
        y1_int = y1 + dir_y * interior_offset
        x2_int = x2 - dir_x * interior_offset
        y2_int = y2 - dir_y * interior_offset

        # Extension line at start (interior face)
        path.moveTo(x1_int + perp_x * ext_start, y1_int + perp_y * ext_start)
        path.lineTo(x1_int + perp_x * ext_end, y1_int + perp_y * ext_end)

        # Extension line at end (interior face)
        path.moveTo(x2_int + perp_x * ext_start, y2_int + perp_y * ext_start)
        path.lineTo(x2_int + perp_x * ext_end, y2_int + perp_y * ext_end)

        # Dimension line (at interior faces)
        dim_x1 = x1_int + perp_x * dim_offset
        dim_y1 = y1_int + perp_y * dim_offset
        dim_x2 = x2_int + perp_x * dim_offset
        dim_y2 = y2_int + perp_y * dim_offset

        path.moveTo(dim_x1, dim_y1)
        path.lineTo(dim_x2, dim_y2)

        # Tick marks (diagonal)
        tick = self.TICK_SIZE
        # Start tick
        path.moveTo(dim_x1 - dir_x * tick/2 + perp_x * tick/2,
                    dim_y1 - dir_y * tick/2 + perp_y * tick/2)
        path.lineTo(dim_x1 + dir_x * tick/2 - perp_x * tick/2,
                    dim_y1 + dir_y * tick/2 - perp_y * tick/2)

        # End tick
        path.moveTo(dim_x2 - dir_x * tick/2 + perp_x * tick/2,
                    dim_y2 - dir_y * tick/2 + perp_y * tick/2)
        path.lineTo(dim_x2 + dir_x * tick/2 - perp_x * tick/2,
                    dim_y2 + dir_y * tick/2 - perp_y * tick/2)

        self.dim_line.setPath(path)

    def paint(self, painter: QPainter, option, widget=None):
        """Custom paint with diagonal hatch pattern."""
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        polygon = self.polygon()
        if polygon.isEmpty():
            return

        # Fill with white background
        painter.setBrush(QBrush(QColor(255, 255, 255)))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawPolygon(polygon)

        # Draw diagonal hatch lines
        hatch_pen = QPen(self.NORMAL_COLOR, 1)
        painter.setPen(hatch_pen)
        painter.setBrush(QBrush(Qt.BrushStyle.NoBrush))

        # Get bounding rect
        bounds = polygon.boundingRect()

        # Clip to polygon
        path = QPainterPath()
        path.addPolygon(polygon)
        painter.setClipPath(path)

        # Draw diagonal lines (45 degrees)
        spacing = self.HATCH_SPACING
        start = bounds.left() + bounds.top()
        end = bounds.right() + bounds.bottom()

        x = start
        while x < end:
            # Line from top-left to bottom-right direction
            x1 = x - bounds.height()
            y1 = bounds.top()
            x2 = x
            y2 = bounds.bottom()
            painter.drawLine(QPointF(x1, y1), QPointF(x2, y2))
            x += spacing

        painter.setClipping(False)

        # Draw outline
        painter.setPen(self.pen())
        painter.setBrush(QBrush(Qt.BrushStyle.NoBrush))
        painter.drawPolygon(polygon)

    def set_length_text(self, text: str):
        """Update the length label text."""
        self.label.setText(text)
        self._update_label_position()

    def update_endpoints(self, x1: float, y1: float, x2: float, y2: float):
        """Update wall endpoints."""
        self._x1, self._y1, self._x2, self._y2 = x1, y1, x2, y2
        self._update_polygon()
        self._build_dimension_path()
        self._update_label_position()

    def line(self):
        """Return line for compatibility."""
        from PyQt6.QtCore import QLineF
        return QLineF(self._x1, self._y1, self._x2, self._y2)

    def set_centroid(self, centroid: tuple[float, float]):
        """Update centroid and reposition label/dimension lines."""
        self._centroid = centroid
        self._build_dimension_path()
        self._update_label_position()

    def _update_label_position(self):
        """Position label centered on dimension line."""
        mid_x = (self._x1 + self._x2) / 2
        mid_y = (self._y1 + self._y2) / 2

        dx = self._x2 - self._x1
        dy = self._y2 - self._y1
        length = math.sqrt(dx * dx + dy * dy)
        if length < 0.001:
            return

        # Perpendicular unit vector
        perp_x = -dy / length
        perp_y = dx / length

        # Determine which side (away from centroid)
        if self._centroid:
            cx, cy = self._centroid
            to_center_x = cx - mid_x
            to_center_y = cy - mid_y
            dot = perp_x * to_center_x + perp_y * to_center_y
            if dot > 0:
                perp_x = -perp_x
                perp_y = -perp_y

        # Position on dimension line, slightly above it
        dim_offset = self.WALL_THICKNESS / 2 + self.DIM_LINE_OFFSET
        bounds = self.label.boundingRect()

        label_x = mid_x + dim_offset * perp_x - bounds.width() / 2
        label_y = mid_y + dim_offset * perp_y - bounds.height() - 10
        self.label.setPos(label_x, label_y)

    def shape(self) -> QPainterPath:
        """Return path for selection."""
        path = QPainterPath()
        path.addPolygon(self.polygon())
        return path

    def hoverEnterEvent(self, event):
        if not self.isSelected():
            self.setPen(self.hover_pen)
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
        """Add wall, dimension line, and label to scene."""
        scene.addItem(self)
        scene.addItem(self.dim_line)
        scene.addItem(self.label)

    def remove_from_scene(self, scene):
        """Remove wall, dimension line, and label from scene."""
        scene.removeItem(self.label)
        scene.removeItem(self.dim_line)
        scene.removeItem(self)

    def contextMenuEvent(self, event):
        """Show context menu for wall editing."""
        from PyQt6.QtWidgets import QMenu
        menu = QMenu()
        edit_action = menu.addAction("Edit Length...")

        action = menu.exec(event.screenPos())
        if action == edit_action:
            scene = self.scene()
            if scene and hasattr(scene, 'on_wall_edit_requested'):
                scene.on_wall_edit_requested(self.wall_id)
