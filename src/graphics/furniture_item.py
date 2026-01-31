"""Furniture/equipment graphics item."""
import math
from PyQt6.QtWidgets import QGraphicsPathItem, QGraphicsItem, QGraphicsEllipseItem, QGraphicsTextItem, QMenu
from PyQt6.QtCore import Qt, QRectF, QPointF
from PyQt6.QtGui import QPen, QBrush, QColor, QPainterPath, QFont, QTransform

from src.models.furniture import FurnitureType


class FurnitureItem(QGraphicsPathItem):
    """Visual representation of furniture/equipment."""

    # Architectural style: white fill with black stroke
    FILL_COLOR = QColor(255, 255, 255)  # White
    STROKE_COLOR = QColor(0, 0, 0)  # Black
    HOVER_COLOR = QColor(240, 240, 255)  # Light blue tint
    SELECTED_COLOR = QColor(220, 240, 255)  # Stronger blue tint

    def __init__(self, furniture_id: str, furniture_type: FurnitureType,
                 x: float, y: float, width: float, height: float,
                 rotation: float, shape: str, label: str = "",
                 color: str = "#FFFFFF",
                 width_text: str = "", height_text: str = ""):
        super().__init__()
        self.furniture_id = furniture_id
        self.furniture_type = furniture_type
        self._width = width
        self._height = height
        self._shape = shape
        self._label = label
        self._base_color = QColor(color) if color != "#FFFFFF" else self.FILL_COLOR
        self._width_text = width_text
        self._height_text = height_text

        # Center the shape at origin
        self._build_path()

        self.setPos(x, y)
        self.setRotation(rotation)

        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsMovable, True)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsSelectable, True)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemSendsGeometryChanges, True)
        self.setAcceptHoverEvents(True)
        self.setZValue(6)

        self.setPen(QPen(self.STROKE_COLOR, 2))
        self.setBrush(QBrush(self._base_color))

        # Rotation handle (created on selection)
        self._rotation_handle: RotationHandle | None = None

    def _build_path(self):
        """Build the shape path (centered at origin)."""
        # Use type-specific detailed drawings for fixtures
        type_methods = {
            FurnitureType.TOILET: self._draw_toilet,
            FurnitureType.BATH: self._draw_bathtub,
            FurnitureType.SINK: self._draw_sink,
            FurnitureType.SHOWER: self._draw_shower,
            FurnitureType.VANITY: self._draw_vanity,
        }

        if self.furniture_type in type_methods:
            path = type_methods[self.furniture_type]()
        else:
            # Fallback to basic shapes for custom items
            path = self._draw_basic_shape()

        # Use winding fill to ensure overlapping shapes don't cancel out
        # This fixes click detection for complex paths
        path.setFillRule(Qt.FillRule.WindingFill)
        self.setPath(path)

    def _draw_basic_shape(self) -> QPainterPath:
        """Draw basic rect or oval shape."""
        path = QPainterPath()
        half_w = self._width / 2
        half_h = self._height / 2

        if self._shape == "oval":
            path.addEllipse(QRectF(-half_w, -half_h, self._width, self._height))
        else:
            path.addRect(QRectF(-half_w, -half_h, self._width, self._height))

        return path

    def _draw_toilet(self) -> QPainterPath:
        """Draw toilet top view: tank rectangle + oval bowl."""
        path = QPainterPath()
        half_w = self._width / 2
        half_h = self._height / 2

        # Tank at back (top portion) - rectangular
        tank_height = self._height * 0.25
        tank_width = self._width * 0.85
        path.addRect(QRectF(-tank_width/2, -half_h, tank_width, tank_height))

        # Bowl (lower portion) - rounded/oval shape
        bowl_top = -half_h + tank_height
        bowl_height = self._height - tank_height
        bowl_width = self._width

        # Draw bowl as rounded rectangle with more rounding at front
        bowl_rect = QRectF(-bowl_width/2, bowl_top, bowl_width, bowl_height)
        path.addRoundedRect(bowl_rect, bowl_width * 0.4, bowl_height * 0.5)

        # Inner bowl opening (smaller oval inside)
        inner_margin = self._width * 0.15
        inner_top = bowl_top + bowl_height * 0.15
        inner_height = bowl_height * 0.7
        inner_width = bowl_width - inner_margin * 2
        path.addEllipse(QRectF(-inner_width/2, inner_top, inner_width, inner_height))

        return path

    def _draw_bathtub(self) -> QPainterPath:
        """Draw bathtub top view: outer rect + inner oval basin + drain."""
        path = QPainterPath()
        half_w = self._width / 2
        half_h = self._height / 2

        # Outer rounded rectangle
        corner_radius = min(self._width, self._height) * 0.1
        path.addRoundedRect(QRectF(-half_w, -half_h, self._width, self._height),
                           corner_radius, corner_radius)

        # Inner basin (oval, with margin)
        margin = self._width * 0.08
        inner_rect = QRectF(-half_w + margin, -half_h + margin,
                           self._width - margin * 2, self._height - margin * 2)
        path.addRoundedRect(inner_rect, corner_radius * 0.8, corner_radius * 0.8)

        # Drain circle at one end
        drain_radius = self._width * 0.06
        drain_y = half_h - margin - drain_radius * 2
        path.addEllipse(QRectF(-drain_radius, drain_y - drain_radius,
                              drain_radius * 2, drain_radius * 2))

        # Faucet indicators at other end
        faucet_y = -half_h + margin + drain_radius
        faucet_spacing = self._width * 0.15
        faucet_radius = drain_radius * 0.7
        # Left faucet
        path.addEllipse(QRectF(-faucet_spacing - faucet_radius, faucet_y - faucet_radius,
                              faucet_radius * 2, faucet_radius * 2))
        # Right faucet
        path.addEllipse(QRectF(faucet_spacing - faucet_radius, faucet_y - faucet_radius,
                              faucet_radius * 2, faucet_radius * 2))

        return path

    def _draw_sink(self) -> QPainterPath:
        """Draw sink top view: counter rect + basin oval + drain + faucet."""
        path = QPainterPath()
        half_w = self._width / 2
        half_h = self._height / 2

        # Outer counter rectangle
        path.addRect(QRectF(-half_w, -half_h, self._width, self._height))

        # Basin oval (centered, with margin)
        margin_x = self._width * 0.12
        margin_y = self._height * 0.15
        basin_rect = QRectF(-half_w + margin_x, -half_h + margin_y,
                           self._width - margin_x * 2, self._height - margin_y * 2)
        path.addEllipse(basin_rect)

        # Drain circle in center
        drain_radius = min(self._width, self._height) * 0.06
        path.addEllipse(QRectF(-drain_radius, -drain_radius,
                              drain_radius * 2, drain_radius * 2))

        # Faucet line at back
        faucet_y = -half_h + margin_y * 0.5
        faucet_width = self._width * 0.15
        path.moveTo(-faucet_width/2, faucet_y)
        path.lineTo(faucet_width/2, faucet_y)
        path.moveTo(0, faucet_y)
        path.lineTo(0, faucet_y + margin_y * 0.8)

        return path

    def _draw_shower(self) -> QPainterPath:
        """Draw shower top view: square enclosure + drain + sliding door."""
        path = QPainterPath()
        half_w = self._width / 2
        half_h = self._height / 2

        # Outer enclosure rectangle
        path.addRect(QRectF(-half_w, -half_h, self._width, self._height))

        # Drain circle in center
        drain_radius = min(self._width, self._height) * 0.05
        path.addEllipse(QRectF(-drain_radius, -drain_radius,
                              drain_radius * 2, drain_radius * 2))

        # Sliding door (rectangle at bottom edge)
        door_width = self._width * 0.6
        door_thickness = self._height * 0.04
        path.addRect(QRectF(-door_width/2, half_h - door_thickness,
                           door_width, door_thickness))

        # Shower head indicator at top
        head_radius = drain_radius * 1.5
        head_y = -half_h + self._height * 0.15
        path.addEllipse(QRectF(-head_radius, head_y - head_radius,
                              head_radius * 2, head_radius * 2))

        return path

    def _draw_vanity(self) -> QPainterPath:
        """Draw vanity top view: counter rect + sink basin cutout."""
        path = QPainterPath()
        half_w = self._width / 2
        half_h = self._height / 2

        # Outer counter rectangle
        path.addRect(QRectF(-half_w, -half_h, self._width, self._height))

        # Sink basin (oval, offset toward back)
        basin_width = self._width * 0.5
        basin_height = self._height * 0.6
        basin_x = -basin_width / 2
        basin_y = -half_h + self._height * 0.15
        path.addEllipse(QRectF(basin_x, basin_y, basin_width, basin_height))

        # Drain circle
        drain_radius = min(basin_width, basin_height) * 0.08
        drain_y = basin_y + basin_height / 2
        path.addEllipse(QRectF(-drain_radius, drain_y - drain_radius,
                              drain_radius * 2, drain_radius * 2))

        # Faucet indicator
        faucet_y = basin_y + basin_height * 0.1
        faucet_width = basin_width * 0.3
        path.moveTo(-faucet_width/2, faucet_y)
        path.lineTo(faucet_width/2, faucet_y)
        path.moveTo(0, faucet_y)
        path.lineTo(0, faucet_y + basin_height * 0.15)

        # Cabinet handles (two small rects at bottom)
        handle_width = self._width * 0.15
        handle_height = self._height * 0.04
        handle_y = half_h - handle_height - self._height * 0.08
        handle_spacing = self._width * 0.2
        # Left handle
        path.addRect(QRectF(-handle_spacing - handle_width/2, handle_y,
                           handle_width, handle_height))
        # Right handle
        path.addRect(QRectF(handle_spacing - handle_width/2, handle_y,
                           handle_width, handle_height))

        return path

    def paint(self, painter, option, widget=None):
        """Paint the furniture with optional label."""
        super().paint(painter, option, widget)

        half_w = self._width / 2
        half_h = self._height / 2

        # Draw label if set (only for custom furniture without detailed shapes)
        if self._label:
            font = QFont("Arial")
            font.setPixelSize(80)
            painter.setFont(font)
            painter.setPen(QPen(QColor(50, 50, 50)))
            rect = self.boundingRect()
            painter.drawText(rect, Qt.AlignmentFlag.AlignCenter, self._label)

        # Draw dimension labels inside the furniture
        dim_font = QFont("Arial")
        dim_font.setPixelSize(45)
        painter.setFont(dim_font)
        painter.setPen(QPen(QColor(50, 50, 50)))

        fm = painter.fontMetrics()
        text_height = fm.height()

        # Width dimension (along bottom edge, inside)
        if self._width_text:
            text_width = fm.horizontalAdvance(self._width_text)
            painter.drawText(
                int(-text_width / 2),
                int(half_h - 10),
                self._width_text
            )

        # Height dimension (along left edge, inside, rotated)
        if self._height_text:
            painter.save()
            painter.translate(-half_w + text_height + 5, 0)
            painter.rotate(-90)
            text_width = fm.horizontalAdvance(self._height_text)
            painter.drawText(int(-text_width / 2), 0, self._height_text)
            painter.restore()

    def hoverEnterEvent(self, event):
        if not self.isSelected():
            self.setBrush(QBrush(self.HOVER_COLOR))
        super().hoverEnterEvent(event)

    def hoverLeaveEvent(self, event):
        if not self.isSelected():
            self.setBrush(QBrush(self._base_color))
        super().hoverLeaveEvent(event)

    def itemChange(self, change, value):
        if change == QGraphicsItem.GraphicsItemChange.ItemSelectedChange:
            if value:
                self.setBrush(QBrush(self.SELECTED_COLOR))
                self._show_rotation_handle()
            else:
                self.setBrush(QBrush(self._base_color))
                self._hide_rotation_handle()
        elif change == QGraphicsItem.GraphicsItemChange.ItemPositionChange:
            # Notify scene of position change
            scene = self.scene()
            if scene and hasattr(scene, 'on_furniture_moved'):
                scene.on_furniture_moved(self.furniture_id, value.x(), value.y())
        return super().itemChange(change, value)

    def _show_rotation_handle(self):
        """Show rotation handle when selected."""
        if not self._rotation_handle and self.scene():
            self._rotation_handle = RotationHandle(self)
            self.scene().addItem(self._rotation_handle)
            self._update_rotation_handle_pos()

    def _hide_rotation_handle(self):
        """Hide rotation handle when deselected."""
        if self._rotation_handle:
            if self.scene():
                self.scene().removeItem(self._rotation_handle)
            self._rotation_handle = None

    def _update_rotation_handle_pos(self):
        """Update rotation handle position."""
        if self._rotation_handle:
            # Position handle above the furniture
            offset = self._height / 2 + 30
            # Transform offset by rotation
            angle_rad = math.radians(self.rotation())
            hx = self.x() - offset * math.sin(angle_rad)
            hy = self.y() - offset * math.cos(angle_rad)
            self._rotation_handle.setPos(hx, hy)

    def set_rotation_from_handle(self, handle_pos: QPointF):
        """Calculate and set rotation from handle drag position."""
        dx = handle_pos.x() - self.x()
        dy = handle_pos.y() - self.y()
        angle = math.degrees(math.atan2(dx, -dy))  # -90 offset for top handle
        self.setRotation(angle)
        self._update_rotation_handle_pos()
        # Notify scene
        scene = self.scene()
        if scene and hasattr(scene, 'on_furniture_rotated'):
            scene.on_furniture_rotated(self.furniture_id, angle)

    def update_geometry(self, width: float, height: float):
        """Update furniture dimensions."""
        self._width = width
        self._height = height
        self._build_path()
        self._update_rotation_handle_pos()

    def get_width(self) -> float:
        return self._width

    def get_height(self) -> float:
        return self._height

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

    def update_properties(self, width: float, height: float, color: str, label: str,
                          width_text: str = "", height_text: str = ""):
        """Update furniture visual properties."""
        self._width = width
        self._height = height
        self._label = label
        self._base_color = QColor(color)
        self._width_text = width_text
        self._height_text = height_text
        self._build_path()
        self.setBrush(QBrush(self._base_color))
        self._update_rotation_handle_pos()
        self.update()

    def set_dimension_text(self, width_text: str, height_text: str):
        """Update dimension text (when unit changes)."""
        self._width_text = width_text
        self._height_text = height_text
        self.update()


class RotationHandle(QGraphicsEllipseItem):
    """Draggable handle for rotating furniture."""

    RADIUS = 8
    COLOR = QColor(100, 150, 255)
    HOVER_COLOR = QColor(150, 200, 255)

    def __init__(self, parent_furniture: FurnitureItem):
        super().__init__(-self.RADIUS, -self.RADIUS,
                         self.RADIUS * 2, self.RADIUS * 2)
        self._parent_furniture = parent_furniture
        self._angle_label: QGraphicsTextItem | None = None

        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsMovable, True)
        self.setAcceptHoverEvents(True)
        self.setZValue(15)

        self.setPen(QPen(Qt.GlobalColor.darkBlue, 2))
        self.setBrush(QBrush(self.COLOR))

    def hoverEnterEvent(self, event):
        self.setBrush(QBrush(self.HOVER_COLOR))
        self.setCursor(Qt.CursorShape.CrossCursor)
        super().hoverEnterEvent(event)

    def hoverLeaveEvent(self, event):
        self.setBrush(QBrush(self.COLOR))
        self.setCursor(Qt.CursorShape.ArrowCursor)
        super().hoverLeaveEvent(event)

    def mousePressEvent(self, event):
        # Create angle label when starting rotation
        if self.scene() and not self._angle_label:
            self._angle_label = QGraphicsTextItem()
            self._angle_label.setDefaultTextColor(QColor(50, 50, 50))
            font = QFont("Arial")
            font.setPixelSize(60)
            font.setBold(True)
            self._angle_label.setFont(font)
            self._angle_label.setZValue(20)
            self.scene().addItem(self._angle_label)
            self._update_angle_label()
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        # Update parent rotation based on handle position
        scene_pos = event.scenePos()
        self._parent_furniture.set_rotation_from_handle(scene_pos)
        self._update_angle_label()
        # Don't call super - we handle position manually

    def mouseReleaseEvent(self, event):
        # Snap handle back to correct position after drag
        self._parent_furniture._update_rotation_handle_pos()
        # Remove angle label
        if self._angle_label and self.scene():
            self.scene().removeItem(self._angle_label)
            self._angle_label = None
        super().mouseReleaseEvent(event)

    def _update_angle_label(self):
        """Update angle label text and position."""
        if self._angle_label:
            angle = self._parent_furniture.rotation()
            # Normalize to -180 to 180
            angle = angle % 360
            if angle > 180:
                angle -= 360
            elif angle < -180:
                angle += 360
            self._angle_label.setPlainText(f"{angle:.1f}")
            # Position label offset from handle
            self._angle_label.setPos(self.x() + 20, self.y() - 30)
