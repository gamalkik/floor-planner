"""Single floor model."""
import uuid
from dataclasses import dataclass, field
from .point import Point
from .wall import Wall
from .opening import Opening
from .room import Room
from .furniture import Furniture
from .measurement import MeasurementLine
from .textbox import TextBox


@dataclass
class Floor:
    """A single floor level containing all its elements."""
    name: str
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    points: dict[str, Point] = field(default_factory=dict)
    walls: dict[str, Wall] = field(default_factory=dict)
    openings: dict[str, Opening] = field(default_factory=dict)
    rooms: dict[str, Room] = field(default_factory=dict)
    furniture: dict[str, Furniture] = field(default_factory=dict)
    measurements: dict[str, MeasurementLine] = field(default_factory=dict)
    textboxes: dict[str, TextBox] = field(default_factory=dict)

    def add_point(self, point: Point) -> None:
        self.points[point.id] = point

    def add_wall(self, wall: Wall) -> None:
        self.walls[wall.id] = wall

    def add_opening(self, opening: Opening) -> None:
        self.openings[opening.id] = opening
        # Add to wall's opening list
        if opening.wall_id in self.walls:
            self.walls[opening.wall_id].opening_ids.append(opening.id)

    def add_room(self, room: Room) -> None:
        self.rooms[room.id] = room

    def add_furniture(self, furn: Furniture) -> None:
        self.furniture[furn.id] = furn

    def add_measurement(self, measurement: MeasurementLine) -> None:
        self.measurements[measurement.id] = measurement

    def remove_measurement(self, measurement_id: str) -> None:
        if measurement_id in self.measurements:
            del self.measurements[measurement_id]

    def get_measurement(self, measurement_id: str) -> MeasurementLine | None:
        return self.measurements.get(measurement_id)

    def add_textbox(self, textbox: TextBox) -> None:
        self.textboxes[textbox.id] = textbox

    def remove_textbox(self, textbox_id: str) -> None:
        if textbox_id in self.textboxes:
            del self.textboxes[textbox_id]

    def get_textbox(self, textbox_id: str) -> TextBox | None:
        return self.textboxes.get(textbox_id)

    def remove_furniture(self, furniture_id: str) -> None:
        if furniture_id in self.furniture:
            del self.furniture[furniture_id]

    def get_point(self, point_id: str) -> Point | None:
        return self.points.get(point_id)

    def get_wall(self, wall_id: str) -> Wall | None:
        return self.walls.get(wall_id)

    def remove_point(self, point_id: str) -> None:
        if point_id in self.points:
            del self.points[point_id]

    def remove_wall(self, wall_id: str) -> None:
        if wall_id in self.walls:
            wall = self.walls[wall_id]
            # Remove associated openings
            for opening_id in wall.opening_ids:
                if opening_id in self.openings:
                    del self.openings[opening_id]
            del self.walls[wall_id]

    def find_point_near(self, x: float, y: float, threshold: float) -> Point | None:
        """Find point within threshold distance."""
        import math
        for point in self.points.values():
            dist = math.sqrt((point.x - x) ** 2 + (point.y - y) ** 2)
            if dist <= threshold:
                return point
        return None

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "points": [p.to_dict() for p in self.points.values()],
            "walls": [w.to_dict() for w in self.walls.values()],
            "openings": [o.to_dict() for o in self.openings.values()],
            "rooms": [r.to_dict() for r in self.rooms.values()],
            "furniture": [f.to_dict() for f in self.furniture.values()],
            "measurements": [m.to_dict() for m in self.measurements.values()],
            "textboxes": [t.to_dict() for t in self.textboxes.values()],
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Floor":
        floor = cls(name=data["name"], id=data["id"])
        for p_data in data.get("points", []):
            floor.points[p_data["id"]] = Point.from_dict(p_data)
        for w_data in data.get("walls", []):
            floor.walls[w_data["id"]] = Wall.from_dict(w_data)
        for o_data in data.get("openings", []):
            floor.openings[o_data["id"]] = Opening.from_dict(o_data)
        for r_data in data.get("rooms", []):
            floor.rooms[r_data["id"]] = Room.from_dict(r_data)
        for f_data in data.get("furniture", []):
            floor.furniture[f_data["id"]] = Furniture.from_dict(f_data)
        for m_data in data.get("measurements", []):
            floor.measurements[m_data["id"]] = MeasurementLine.from_dict(m_data)
        for t_data in data.get("textboxes", []):
            floor.textboxes[t_data["id"]] = TextBox.from_dict(t_data)
        return floor
