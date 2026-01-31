"""Wall segment model."""
import uuid
from dataclasses import dataclass, field


@dataclass
class Wall:
    """A wall segment between two points."""
    start_point_id: str
    end_point_id: str
    thickness: float = 150.0  # mm (default ~6 inches)
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    opening_ids: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "start_point_id": self.start_point_id,
            "end_point_id": self.end_point_id,
            "thickness": self.thickness,
            "opening_ids": self.opening_ids.copy()
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Wall":
        wall = cls(
            start_point_id=data["start_point_id"],
            end_point_id=data["end_point_id"],
            thickness=data.get("thickness", 150.0),
            id=data["id"]
        )
        wall.opening_ids = data.get("opening_ids", [])
        return wall
