"""Room model."""
import uuid
from dataclasses import dataclass, field


@dataclass
class Room:
    """A room defined by a closed loop of walls."""
    name: str
    wall_ids: list[str]
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    label_x: float = 0.0  # Label position in mm
    label_y: float = 0.0
    fill_color: str = "#f0f0f0"  # Light gray default

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "wall_ids": self.wall_ids.copy(),
            "label_x": self.label_x,
            "label_y": self.label_y,
            "fill_color": self.fill_color
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Room":
        return cls(
            name=data["name"],
            wall_ids=data["wall_ids"],
            id=data["id"],
            label_x=data.get("label_x", 0.0),
            label_y=data.get("label_y", 0.0),
            fill_color=data.get("fill_color", "#f0f0f0")
        )
