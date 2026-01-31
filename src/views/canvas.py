"""Main drawing canvas using QGraphicsView."""
import math
from enum import Enum
from PyQt6.QtWidgets import (QGraphicsView, QGraphicsScene, QGraphicsItem, QGraphicsSimpleTextItem)
from PyQt6.QtCore import Qt, QPointF, pyqtSignal
from PyQt6.QtGui import QPainter, QWheelEvent, QMouseEvent, QKeyEvent, QColor, QPen, QFont

from src.models import Building, Floor, Point, Wall, Opening, OpeningType, Room, Furniture, FurnitureType, FURNITURE_PRESETS, MeasurementLine, TextBox
from src.models.units import Units, LengthUnit
from src.graphics.point_item import PointItem
from src.graphics.wall_item import WallItem
from src.graphics.opening_item import OpeningItem
from src.graphics.room_label_item import RoomLabelItem
from src.graphics.scale_bar_item import ScaleBarItem
from src.graphics.furniture_item import FurnitureItem
from src.graphics.measurement_item import MeasurementLineItem, MeasurementEndpointItem
from src.graphics.textbox_item import TextBoxItem
from src.views.dialogs.length_dialog import LengthDialog
from src.views.dialogs.furniture_dialog import FurnitureDialog


class DrawMode(Enum):
    SELECT = "select"
    DRAW_WALL = "draw"
    DRAW_MEASUREMENT = "measurement"
    PLACE_DOOR = "door"
    PLACE_WINDOW = "window"
    PLACE_LABEL = "label"
    PLACE_FURNITURE = "furniture"
    PLACE_TEXTBOX = "textbox"


class FloorPlanScene(QGraphicsScene):
    """Custom scene with point movement handling."""

    point_moved = pyqtSignal(str, float, float)
    furniture_moved = pyqtSignal(str, float, float)
    furniture_rotated = pyqtSignal(str, float)
    furniture_edit_requested = pyqtSignal(str)
    furniture_delete_requested = pyqtSignal(str)
    textbox_moved = pyqtSignal(str, float, float)
    wall_edit_requested = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self.point_items: dict[str, PointItem] = {}
        self.wall_items: dict[str, WallItem] = {}
        self.opening_items: dict[str, OpeningItem] = {}
        self.room_items: dict[str, RoomLabelItem] = {}
        self.furniture_items: dict[str, FurnitureItem] = {}
        self.measurement_items: dict[str, MeasurementLineItem] = {}
        self.textbox_items: dict[str, TextBoxItem] = {}

    def on_point_moved(self, point_id: str, x: float, y: float):
        """Called when a point is dragged."""
        self.point_moved.emit(point_id, x, y)

    def on_furniture_moved(self, furniture_id: str, x: float, y: float):
        """Called when furniture is dragged."""
        self.furniture_moved.emit(furniture_id, x, y)

    def on_furniture_rotated(self, furniture_id: str, rotation: float):
        """Called when furniture is rotated."""
        self.furniture_rotated.emit(furniture_id, rotation)

    def on_furniture_edit_requested(self, furniture_id: str):
        """Called when furniture edit is requested via context menu."""
        self.furniture_edit_requested.emit(furniture_id)

    def on_furniture_delete_requested(self, furniture_id: str):
        """Called when furniture delete is requested via context menu."""
        self.furniture_delete_requested.emit(furniture_id)

    def on_wall_edit_requested(self, wall_id: str):
        """Called when wall edit is requested via context menu."""
        self.wall_edit_requested.emit(wall_id)


class Canvas(QGraphicsView):
    """Main drawing canvas."""

    SNAP_DISTANCE = 15  # pixels
    GRID_SIZE = 50  # pixels

    wall_created = pyqtSignal(str)  # wall_id
    selection_changed = pyqtSignal(object)  # selected item or None

    def __init__(self, parent=None):
        super().__init__(parent)
        self._scene = FloorPlanScene()
        self._scene.setSceneRect(-5000, -5000, 10000, 10000)
        self.setScene(self._scene)

        # View settings
        self.setRenderHint(QPainter.RenderHint.Antialiasing)
        self.setViewportUpdateMode(QGraphicsView.ViewportUpdateMode.FullViewportUpdate)
        self.setDragMode(QGraphicsView.DragMode.NoDrag)
        self.setTransformationAnchor(QGraphicsView.ViewportAnchor.AnchorUnderMouse)
        self.setBackgroundBrush(QColor(250, 250, 250))

        # State
        self.building: Building = Building()
        self.current_floor_index: int = 0
        self.mode: DrawMode = DrawMode.SELECT
        self.unit: LengthUnit = LengthUnit.METERS

        # Drawing state
        self._drawing_start_point_id: str | None = None
        self._preview_line: QGraphicsItem | None = None
        self._preview_label: QGraphicsItem | None = None
        self._last_mouse_pos: QPointF | None = None
        self._measurement_start_pos: QPointF | None = None

        # Panning
        self._panning = False
        self._pan_start = QPointF()

        # Connect signals
        self._scene.selectionChanged.connect(self._on_selection_changed)
        self._scene.point_moved.connect(self._on_point_moved)
        self._scene.furniture_moved.connect(self._on_furniture_moved)
        self._scene.furniture_rotated.connect(self._on_furniture_rotated)
        self._scene.furniture_edit_requested.connect(self._on_furniture_edit_requested)
        self._scene.furniture_delete_requested.connect(self._on_furniture_delete_requested)
        self._scene.textbox_moved.connect(self._on_textbox_moved)
        self._scene.wall_edit_requested.connect(self._on_wall_edit_requested)

        # Pending furniture placement (from dialog)
        self._pending_furniture: tuple | None = None  # (type, width, height)

        # Zoom level
        self._zoom = 1.0

        # Draw grid
        self._draw_grid()

        # Scale bar
        self._scale_bar = ScaleBarItem(self.unit)
        self._scene.addItem(self._scale_bar)
        self._update_scale_bar_position()

    @property
    def current_floor(self) -> Floor:
        return self.building.floors[self.current_floor_index]

    def set_mode(self, mode: DrawMode):
        self.mode = mode
        # Use NoDrag for all modes - panning is handled manually via left-click on empty space
        self.setDragMode(QGraphicsView.DragMode.NoDrag)
        self._cancel_drawing()

    def set_floor(self, index: int):
        if 0 <= index < len(self.building.floors):
            self.current_floor_index = index
            self._refresh_scene()

    def _draw_grid(self):
        """Draw background grid."""
        grid_pen = QPen(QColor(220, 220, 220), 0.5)
        for x in range(-5000, 5001, self.GRID_SIZE):
            self._scene.addLine(x, -5000, x, 5000, grid_pen)
        for y in range(-5000, 5001, self.GRID_SIZE):
            self._scene.addLine(-5000, y, 5000, y, grid_pen)

    def _update_scale_bar_position(self):
        """Position scale bar below content."""
        # Find bounds of floor plan content
        min_x, max_x = 0, 1000
        min_y, max_y = 0, 1000

        floor = self.current_floor
        if floor.points:
            xs = [p.x for p in floor.points.values()]
            ys = [p.y for p in floor.points.values()]
            min_x, max_x = min(xs), max(xs)
            min_y, max_y = min(ys), max(ys)

        # Position below and left of content
        self._scale_bar.setPos(min_x, max_y + 200)

    def _refresh_scene(self):
        """Rebuild scene from current floor data."""
        # Clear existing items (except grid)
        for item in list(self._scene.point_items.values()):
            self._scene.removeItem(item)
        for item in list(self._scene.wall_items.values()):
            item.remove_from_scene(self._scene)
        for item in list(self._scene.opening_items.values()):
            self._scene.removeItem(item)
        for item in list(self._scene.room_items.values()):
            self._scene.removeItem(item)
        for item in list(self._scene.furniture_items.values()):
            self._scene.removeItem(item)
        for item in list(self._scene.measurement_items.values()):
            item.remove_from_scene(self._scene)
        for item in list(self._scene.textbox_items.values()):
            self._scene.removeItem(item)

        self._scene.point_items.clear()
        self._scene.wall_items.clear()
        self._scene.opening_items.clear()
        self._scene.room_items.clear()
        self._scene.furniture_items.clear()
        self._scene.measurement_items.clear()
        self._scene.textbox_items.clear()

        floor = self.current_floor

        # Add measurements (below walls)
        for measurement in floor.measurements.values():
            self._add_measurement_item(measurement)

        # Add walls
        for wall in floor.walls.values():
            self._add_wall_item(wall)

        # Add points
        for point in floor.points.values():
            self._add_point_item(point)

        # Add openings
        for opening in floor.openings.values():
            self._add_opening_item(opening)

        # Add room labels
        for room in floor.rooms.values():
            self._add_room_item(room)

        # Add furniture
        for furn in floor.furniture.values():
            self._add_furniture_item(furn)

        # Add textboxes
        for textbox in floor.textboxes.values():
            self._add_textbox_item(textbox)

        # Update wall label positions (now that all points are loaded)
        self._update_all_wall_centroids()

        # Update scale bar position
        self._update_scale_bar_position()

    def _add_point_item(self, point: Point) -> PointItem:
        item = PointItem(point.id, point.x, point.y)
        self._scene.addItem(item)
        self._scene.point_items[point.id] = item
        return item

    def _get_floor_centroid(self) -> tuple[float, float] | None:
        """Calculate centroid of all floor points."""
        floor = self.current_floor
        if not floor.points:
            return None
        xs = [p.x for p in floor.points.values()]
        ys = [p.y for p in floor.points.values()]
        # Use center of bounding box instead of centroid for more predictable results
        return ((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2)

    def _update_all_wall_centroids(self):
        """Update centroid for all wall items (call after points change)."""
        centroid = self._get_floor_centroid()
        for wall_item in self._scene.wall_items.values():
            wall_item.set_centroid(centroid)

    def _add_wall_item(self, wall: Wall) -> WallItem | None:
        floor = self.current_floor
        p1 = floor.get_point(wall.start_point_id)
        p2 = floor.get_point(wall.end_point_id)
        if not p1 or not p2:
            return None

        length = p1.distance_to(p2)
        interior_length = max(0, length - wall.thickness)  # Interior dimension
        length_text = Units.format_length(interior_length, self.unit)
        centroid = self._get_floor_centroid()

        item = WallItem(wall.id, p1.x, p1.y, p2.x, p2.y, length_text, centroid)
        item.add_to_scene(self._scene)
        self._scene.wall_items[wall.id] = item
        return item

    def _add_opening_item(self, opening: Opening) -> OpeningItem | None:
        floor = self.current_floor
        wall = floor.get_wall(opening.wall_id)
        if not wall:
            return None

        p1 = floor.get_point(wall.start_point_id)
        p2 = floor.get_point(wall.end_point_id)
        if not p1 or not p2:
            return None

        # Calculate position along wall
        x = p1.x + (p2.x - p1.x) * opening.position
        y = p1.y + (p2.y - p1.y) * opening.position
        angle = math.atan2(p2.y - p1.y, p2.x - p1.x)

        item = OpeningItem(opening.id, opening.type, x, y, opening.width, angle)
        self._scene.addItem(item)
        self._scene.opening_items[opening.id] = item
        return item

    def _add_room_item(self, room: Room) -> RoomLabelItem:
        item = RoomLabelItem(room.id, room.name, room.label_x, room.label_y)
        self._scene.addItem(item)
        self._scene.room_items[room.id] = item
        return item

    def _add_furniture_item(self, furn: Furniture) -> FurnitureItem:
        width_text = Units.format_length(furn.width, self.unit)
        height_text = Units.format_length(furn.height, self.unit)
        item = FurnitureItem(
            furn.id, furn.furniture_type,
            furn.x, furn.y, furn.width, furn.height,
            furn.rotation, furn.shape, furn.label, furn.color,
            width_text, height_text
        )
        self._scene.addItem(item)
        self._scene.furniture_items[furn.id] = item
        return item

    def _find_snap_point(self, scene_pos: QPointF) -> Point | None:
        """Find existing point near position for snapping."""
        return self.current_floor.find_point_near(
            scene_pos.x(), scene_pos.y(), self.SNAP_DISTANCE / self._zoom
        )

    def mousePressEvent(self, event: QMouseEvent):
        if event.button() == Qt.MouseButton.MiddleButton:
            self._panning = True
            self._pan_start = event.position()
            self.setCursor(Qt.CursorShape.ClosedHandCursor)
            return

        if event.button() == Qt.MouseButton.RightButton:
            self._cancel_drawing()
            return

        scene_pos = self.mapToScene(event.pos())

        # In SELECT mode, left-click on empty space starts panning
        if self.mode == DrawMode.SELECT and event.button() == Qt.MouseButton.LeftButton:
            item = self.itemAt(event.pos())
            if item is None:
                self._panning = True
                self._pan_start = event.position()
                self.setCursor(Qt.CursorShape.ClosedHandCursor)
                return

        if self.mode == DrawMode.DRAW_WALL:
            self._handle_wall_click(scene_pos)
        elif self.mode == DrawMode.DRAW_MEASUREMENT:
            self._handle_measurement_click(scene_pos)
        elif self.mode == DrawMode.PLACE_DOOR:
            self._handle_opening_click(scene_pos, OpeningType.DOOR)
        elif self.mode == DrawMode.PLACE_WINDOW:
            self._handle_opening_click(scene_pos, OpeningType.WINDOW)
        elif self.mode == DrawMode.PLACE_LABEL:
            self._handle_label_click(scene_pos)
        elif self.mode == DrawMode.PLACE_FURNITURE:
            self._handle_furniture_click(scene_pos)
        elif self.mode == DrawMode.PLACE_TEXTBOX:
            self._handle_textbox_click(scene_pos)
        else:
            super().mousePressEvent(event)

    def mouseMoveEvent(self, event: QMouseEvent):
        if self._panning:
            delta = event.position() - self._pan_start
            self._pan_start = event.position()
            self.horizontalScrollBar().setValue(
                int(self.horizontalScrollBar().value() - delta.x()))
            self.verticalScrollBar().setValue(
                int(self.verticalScrollBar().value() - delta.y()))
            return

        scene_pos = self.mapToScene(event.pos())
        self._last_mouse_pos = scene_pos

        if self._preview_line and self._drawing_start_point_id:
            p = self.current_floor.get_point(self._drawing_start_point_id)
            if p:
                # Check for snap
                snap = self._find_snap_point(scene_pos)
                end_x = snap.x if snap else scene_pos.x()
                end_y = snap.y if snap else scene_pos.y()
                self._preview_line.setLine(p.x, p.y, end_x, end_y)

        # Handle measurement preview line and label
        if self._preview_line and self._measurement_start_pos:
            self._preview_line.setLine(
                self._measurement_start_pos.x(), self._measurement_start_pos.y(),
                scene_pos.x(), scene_pos.y()
            )
            # Update preview label with real-time distance
            if self._preview_label:
                dx = scene_pos.x() - self._measurement_start_pos.x()
                dy = scene_pos.y() - self._measurement_start_pos.y()
                length = math.sqrt(dx * dx + dy * dy)
                self._preview_label.setText(Units.format_length(length, self.unit))
                # Position label at midpoint
                mid_x = (self._measurement_start_pos.x() + scene_pos.x()) / 2
                mid_y = (self._measurement_start_pos.y() + scene_pos.y()) / 2
                bounds = self._preview_label.boundingRect()
                self._preview_label.setPos(mid_x - bounds.width() / 2, mid_y - bounds.height() - 20)

        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event: QMouseEvent):
        if event.button() == Qt.MouseButton.MiddleButton and self._panning:
            self._panning = False
            self.setCursor(Qt.CursorShape.ArrowCursor)
            return
        if event.button() == Qt.MouseButton.LeftButton and self._panning:
            self._panning = False
            self.setCursor(Qt.CursorShape.ArrowCursor)
            return
        super().mouseReleaseEvent(event)

    def wheelEvent(self, event: QWheelEvent):
        factor = 1.15 if event.angleDelta().y() > 0 else 1 / 1.15
        self._zoom *= factor
        self._zoom = max(0.1, min(10, self._zoom))
        self.setTransform(self.transform().scale(factor, factor))

    def keyPressEvent(self, event: QKeyEvent):
        if event.key() == Qt.Key.Key_Escape:
            self._cancel_drawing()
        elif event.key() == Qt.Key.Key_Delete:
            self._delete_selected()
        super().keyPressEvent(event)

    def _handle_wall_click(self, scene_pos: QPointF):
        """Handle click in wall drawing mode."""
        floor = self.current_floor

        # Check for snap to existing point
        snap_point = self._find_snap_point(scene_pos)

        if snap_point:
            new_point = snap_point
        else:
            new_point = Point(scene_pos.x(), scene_pos.y())
            floor.add_point(new_point)
            self._add_point_item(new_point)

        # If we have a start point, create wall
        if self._drawing_start_point_id:
            start_point = floor.get_point(self._drawing_start_point_id)
            if start_point and start_point.id != new_point.id:
                # Calculate drawn length (point-to-point)
                drawn_length = start_point.distance_to(new_point)
                wall_thickness = 150.0  # Default wall thickness in mm
                drawn_interior = max(0, drawn_length - wall_thickness)

                # Show length dialog with interior length
                dialog = LengthDialog(drawn_interior, self.unit, self)
                if dialog.exec():
                    desired_interior = dialog.get_length_mm()
                    # Convert interior length to point-to-point
                    desired_length = desired_interior + wall_thickness

                    # Adjust end point position if length changed
                    if abs(desired_length - drawn_length) > 0.1:
                        ratio = desired_length / drawn_length if drawn_length > 0 else 1
                        new_x = start_point.x + (new_point.x - start_point.x) * ratio
                        new_y = start_point.y + (new_point.y - start_point.y) * ratio

                        if new_point == snap_point:
                            # Can't modify snapped point, create new one
                            new_point = Point(new_x, new_y)
                            floor.add_point(new_point)
                            self._add_point_item(new_point)
                        else:
                            new_point.x = new_x
                            new_point.y = new_y
                            self._scene.point_items[new_point.id].setPos(new_x, new_y)

                    # Create wall
                    wall = Wall(start_point.id, new_point.id)
                    floor.add_wall(wall)
                    self._add_wall_item(wall)
                    self._update_all_wall_centroids()  # Update label positions
                    self._update_scale_bar_position()
                    self.wall_created.emit(wall.id)

        # Update drawing state
        self._drawing_start_point_id = new_point.id

        # Update preview line
        if self._preview_line:
            self._scene.removeItem(self._preview_line)
        self._preview_line = self._scene.addLine(
            new_point.x, new_point.y, new_point.x, new_point.y,
            QPen(QColor(100, 100, 100, 150), 2, Qt.PenStyle.DashLine)
        )

    def _handle_opening_click(self, scene_pos: QPointF, opening_type: OpeningType):
        """Handle click to place door/window."""
        # Find nearest wall
        floor = self.current_floor
        nearest_wall = None
        min_dist = float('inf')
        nearest_pos = 0.0

        for wall in floor.walls.values():
            p1 = floor.get_point(wall.start_point_id)
            p2 = floor.get_point(wall.end_point_id)
            if not p1 or not p2:
                continue

            # Calculate distance to wall segment
            from src.utils.geometry import point_to_line_distance
            dist = point_to_line_distance(scene_pos.x(), scene_pos.y(),
                                         p1.x, p1.y, p2.x, p2.y)

            if dist < min_dist and dist < self.SNAP_DISTANCE * 2:
                min_dist = dist
                nearest_wall = wall

                # Calculate position along wall (0-1)
                wall_len = p1.distance_to(p2)
                if wall_len > 0:
                    proj_t = ((scene_pos.x() - p1.x) * (p2.x - p1.x) +
                             (scene_pos.y() - p1.y) * (p2.y - p1.y)) / (wall_len ** 2)
                    nearest_pos = max(0.1, min(0.9, proj_t))

        if nearest_wall:
            width = 900 if opening_type == OpeningType.DOOR else 600  # mm
            opening = Opening(nearest_wall.id, opening_type, nearest_pos, width)
            floor.add_opening(opening)
            self._add_opening_item(opening)

    def _handle_label_click(self, scene_pos: QPointF):
        """Handle click to place room label."""
        from PyQt6.QtWidgets import QInputDialog
        name, ok = QInputDialog.getText(self, "Room Name", "Enter room name:")
        if ok and name:
            room = Room(name, [], label_x=scene_pos.x(), label_y=scene_pos.y())
            self.current_floor.add_room(room)
            self._add_room_item(room)

    def _handle_furniture_click(self, scene_pos: QPointF):
        """Handle click to place furniture."""
        # If no pending furniture, show dialog
        if not self._pending_furniture:
            dialog = FurnitureDialog(self.unit, self)
            if dialog.exec():
                self._pending_furniture = (
                    dialog.get_furniture_type(),
                    dialog.get_width_mm(),
                    dialog.get_height_mm(),
                    dialog.get_color(),
                    dialog.get_label()
                )
            else:
                return

        # Place furniture at click position
        ftype, width, height, color, label = self._pending_furniture
        preset = FURNITURE_PRESETS.get(ftype, (500, 500, "rect"))
        shape = preset[2]

        furn = Furniture(
            furniture_type=ftype,
            x=scene_pos.x(),
            y=scene_pos.y(),
            width=width,
            height=height,
            color=color,
            label=label,
        )
        self.current_floor.add_furniture(furn)
        self._add_furniture_item(furn)

        # Clear pending to allow placing another or selecting new type
        self._pending_furniture = None

    def _handle_measurement_click(self, scene_pos: QPointF):
        """Handle click in measurement drawing mode - two clicks create measurement."""
        if self._measurement_start_pos is None:
            # First click - set start position
            self._measurement_start_pos = scene_pos

            # Create preview line
            if self._preview_line:
                self._scene.removeItem(self._preview_line)
            self._preview_line = self._scene.addLine(
                scene_pos.x(), scene_pos.y(), scene_pos.x(), scene_pos.y(),
                QPen(QColor(70, 130, 180, 150), 2, Qt.PenStyle.DashLine)
            )

            # Create preview label
            if self._preview_label:
                self._scene.removeItem(self._preview_label)
            self._preview_label = QGraphicsSimpleTextItem("0.00 m")
            font = QFont("Arial")
            font.setPixelSize(48)
            font.setBold(True)
            self._preview_label.setFont(font)
            self._preview_label.setBrush(QColor(70, 130, 180))
            self._preview_label.setZValue(100)
            self._scene.addItem(self._preview_label)
            self._preview_label.setPos(scene_pos.x(), scene_pos.y() - 60)
        else:
            # Second click - create measurement
            measurement = MeasurementLine(
                start_x=self._measurement_start_pos.x(),
                start_y=self._measurement_start_pos.y(),
                end_x=scene_pos.x(),
                end_y=scene_pos.y()
            )
            self.current_floor.add_measurement(measurement)
            self._add_measurement_item(measurement)

            # Clear drawing state
            self._measurement_start_pos = None
            if self._preview_line:
                self._scene.removeItem(self._preview_line)
                self._preview_line = None
            if self._preview_label:
                self._scene.removeItem(self._preview_label)
                self._preview_label = None

    def _add_measurement_item(self, measurement: MeasurementLine) -> MeasurementLineItem:
        """Create graphics item for measurement."""
        length_text = Units.format_length(measurement.length(), self.unit)
        item = MeasurementLineItem(
            measurement.id,
            measurement.start_x, measurement.start_y,
            measurement.end_x, measurement.end_y,
            length_text, self._scene
        )
        item.set_moved_callback(self._on_measurement_moved)
        item.add_to_scene(self._scene)
        self._scene.measurement_items[measurement.id] = item
        return item

    def _on_measurement_moved(self, measurement_id: str, start_x: float, start_y: float,
                               end_x: float, end_y: float):
        """Update model when measurement endpoint is dragged."""
        measurement = self.current_floor.get_measurement(measurement_id)
        if measurement:
            measurement.start_x = start_x
            measurement.start_y = start_y
            measurement.end_x = end_x
            measurement.end_y = end_y
            # Update label
            item = self._scene.measurement_items.get(measurement_id)
            if item:
                item.set_length_text(Units.format_length(measurement.length(), self.unit))

    def _handle_textbox_click(self, scene_pos: QPointF):
        """Handle click to place text box."""
        from PyQt6.QtWidgets import QInputDialog
        text, ok = QInputDialog.getMultiLineText(self, "Text Box", "Enter text:")
        if ok and text:
            textbox = TextBox(text=text, x=scene_pos.x(), y=scene_pos.y())
            self.current_floor.add_textbox(textbox)
            self._add_textbox_item(textbox)

    def _add_textbox_item(self, textbox: TextBox) -> TextBoxItem:
        """Create graphics item for textbox."""
        item = TextBoxItem(
            textbox.id, textbox.text,
            textbox.x, textbox.y,
            textbox.font_size, textbox.text_color, textbox.background_color,
            textbox.width, textbox.height
        )
        item.set_scene(self._scene)
        self._scene.addItem(item)
        self._scene.textbox_items[textbox.id] = item
        return item

    def _on_textbox_moved(self, textbox_id: str, x: float, y: float):
        """Handle textbox drag - update model."""
        textbox = self.current_floor.get_textbox(textbox_id)
        if textbox:
            textbox.x = x
            textbox.y = y

    def _cancel_drawing(self):
        """Cancel current drawing operation."""
        self._drawing_start_point_id = None
        self._measurement_start_pos = None
        if self._preview_line:
            self._scene.removeItem(self._preview_line)
            self._preview_line = None
        if self._preview_label:
            self._scene.removeItem(self._preview_label)
            self._preview_label = None

    def _delete_selected(self):
        """Delete selected items."""
        for item in self._scene.selectedItems():
            if isinstance(item, PointItem):
                # Find and remove connected walls first
                walls_to_remove = []
                for wall in self.current_floor.walls.values():
                    if wall.start_point_id == item.point_id or wall.end_point_id == item.point_id:
                        walls_to_remove.append(wall.id)

                for wall_id in walls_to_remove:
                    if wall_id in self._scene.wall_items:
                        self._scene.wall_items[wall_id].remove_from_scene(self._scene)
                        del self._scene.wall_items[wall_id]
                    self.current_floor.remove_wall(wall_id)

                self._scene.removeItem(item)
                del self._scene.point_items[item.point_id]
                self.current_floor.remove_point(item.point_id)

            elif isinstance(item, WallItem):
                item.remove_from_scene(self._scene)
                del self._scene.wall_items[item.wall_id]
                self.current_floor.remove_wall(item.wall_id)

            elif isinstance(item, FurnitureItem):
                # Remove rotation handle if present
                if item._rotation_handle:
                    self._scene.removeItem(item._rotation_handle)
                self._scene.removeItem(item)
                del self._scene.furniture_items[item.furniture_id]
                self.current_floor.remove_furniture(item.furniture_id)

            elif isinstance(item, MeasurementLineItem):
                item.remove_from_scene(self._scene)
                del self._scene.measurement_items[item.measurement_id]
                self.current_floor.remove_measurement(item.measurement_id)

            elif isinstance(item, MeasurementEndpointItem):
                # Delete the parent measurement
                parent = item.parent_measurement
                if parent.measurement_id in self._scene.measurement_items:
                    parent.remove_from_scene(self._scene)
                    del self._scene.measurement_items[parent.measurement_id]
                    self.current_floor.remove_measurement(parent.measurement_id)

            elif isinstance(item, TextBoxItem):
                self._scene.removeItem(item)
                del self._scene.textbox_items[item.textbox_id]
                self.current_floor.remove_textbox(item.textbox_id)

    def _on_selection_changed(self):
        """Handle selection change."""
        items = self._scene.selectedItems()
        self.selection_changed.emit(items[0] if items else None)

    def _on_point_moved(self, point_id: str, x: float, y: float):
        """Handle point drag - update model and connected walls."""
        point = self.current_floor.get_point(point_id)
        if point:
            point.x = x
            point.y = y

            # Update connected walls
            for wall in self.current_floor.walls.values():
                if wall.start_point_id == point_id or wall.end_point_id == point_id:
                    p1 = self.current_floor.get_point(wall.start_point_id)
                    p2 = self.current_floor.get_point(wall.end_point_id)
                    if p1 and p2:
                        wall_item = self._scene.wall_items.get(wall.id)
                        if wall_item:
                            wall_item.update_endpoints(p1.x, p1.y, p2.x, p2.y)
                            length = p1.distance_to(p2)
                            interior_length = max(0, length - wall.thickness)  # Interior dimension
                            wall_item.set_length_text(Units.format_length(interior_length, self.unit))

            # Update all wall label positions (centroid changed)
            self._update_all_wall_centroids()

    def _on_furniture_moved(self, furniture_id: str, x: float, y: float):
        """Handle furniture drag - update model."""
        furn = self.current_floor.furniture.get(furniture_id)
        if furn:
            furn.x = x
            furn.y = y

    def _on_furniture_rotated(self, furniture_id: str, rotation: float):
        """Handle furniture rotation - update model."""
        furn = self.current_floor.furniture.get(furniture_id)
        if furn:
            furn.rotation = rotation

    def _on_furniture_edit_requested(self, furniture_id: str):
        """Handle furniture edit request from context menu."""
        furn = self.current_floor.furniture.get(furniture_id)
        if not furn:
            return

        dialog = FurnitureDialog(self.unit, self, furniture=furn)
        if dialog.exec():
            # Update model
            furn.furniture_type = dialog.get_furniture_type()
            furn.width = dialog.get_width_mm()
            furn.height = dialog.get_height_mm()
            furn.color = dialog.get_color()
            furn.label = dialog.get_label()

            # Update visual item
            item = self._scene.furniture_items.get(furniture_id)
            if item:
                item.furniture_type = furn.furniture_type
                width_text = Units.format_length(furn.width, self.unit)
                height_text = Units.format_length(furn.height, self.unit)
                item.update_properties(
                    furn.width, furn.height, furn.color, furn.label,
                    width_text, height_text
                )

    def _on_furniture_delete_requested(self, furniture_id: str):
        """Handle furniture delete request from context menu."""
        item = self._scene.furniture_items.get(furniture_id)
        if item:
            if item._rotation_handle:
                self._scene.removeItem(item._rotation_handle)
            self._scene.removeItem(item)
            del self._scene.furniture_items[furniture_id]
            self.current_floor.remove_furniture(furniture_id)

    def _on_wall_edit_requested(self, wall_id: str):
        """Handle wall edit request from context menu."""
        wall = self.current_floor.get_wall(wall_id)
        if not wall:
            return

        p1 = self.current_floor.get_point(wall.start_point_id)
        p2 = self.current_floor.get_point(wall.end_point_id)
        if not p1 or not p2:
            return

        current_length = p1.distance_to(p2)
        current_interior = max(0, current_length - wall.thickness)

        # Show dialog with interior length (matches display)
        dialog = LengthDialog(current_interior, self.unit, self)
        if dialog.exec():
            new_interior = dialog.get_length_mm()
            if abs(new_interior - current_interior) < 0.1:
                return  # No change

            # Convert interior to point-to-point length
            new_length = new_interior + wall.thickness

            # Calculate new end point position (start point stays fixed)
            ratio = new_length / current_length if current_length > 0 else 1
            new_x = p1.x + (p2.x - p1.x) * ratio
            new_y = p1.y + (p2.y - p1.y) * ratio

            # Update model
            p2.x = new_x
            p2.y = new_y

            # Update point graphics item
            point_item = self._scene.point_items.get(p2.id)
            if point_item:
                point_item.setPos(new_x, new_y)

            # Update connected walls via existing handler
            self._on_point_moved(p2.id, new_x, new_y)

    def update_unit(self, unit: LengthUnit):
        """Update display unit and refresh labels."""
        self.unit = unit
        self.building.unit = unit
        # Refresh wall labels
        for wall_id, wall_item in self._scene.wall_items.items():
            wall = self.current_floor.get_wall(wall_id)
            if wall:
                p1 = self.current_floor.get_point(wall.start_point_id)
                p2 = self.current_floor.get_point(wall.end_point_id)
                if p1 and p2:
                    length = p1.distance_to(p2)
                    interior_length = max(0, length - wall.thickness)  # Interior dimension
                    wall_item.set_length_text(Units.format_length(interior_length, self.unit))
        # Refresh measurement labels
        for meas_id, meas_item in self._scene.measurement_items.items():
            measurement = self.current_floor.get_measurement(meas_id)
            if measurement:
                meas_item.set_length_text(Units.format_length(measurement.length(), self.unit))
        # Refresh furniture dimension labels
        for furn_id, furn_item in self._scene.furniture_items.items():
            furn = self.current_floor.furniture.get(furn_id)
            if furn:
                width_text = Units.format_length(furn.width, self.unit)
                height_text = Units.format_length(furn.height, self.unit)
                furn_item.set_dimension_text(width_text, height_text)
        # Update scale bar
        self._scale_bar.set_unit(unit)

    def new_building(self):
        """Create new empty building."""
        self.building = Building()
        self.current_floor_index = 0
        self._refresh_scene()

    def load_building(self, building: Building):
        """Load building data."""
        self.building = building
        self.unit = building.unit
        self.current_floor_index = 0
        self._refresh_scene()
