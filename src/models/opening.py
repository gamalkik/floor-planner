"""Door/Window opening model."""
import uuid
from enum import Enum
from dataclasses import dataclass, field


class OpeningType(Enum):
    DOOR = "door"
    WINDOW = "window"


@dataclass
class Opening:
    """A door or window on a wall."""
    wall_id: str
    type: OpeningType
    position: float  # 0-1 along wall length
    width: float  # mm
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    height: float = 2100.0  # mm (default door height)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "wall_id": self.wall_id,
            "type": self.type.value,
            "position": self.position,
            "width": self.width,
            "height": self.height
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Opening":
        return cls(
            wall_id=data["wall_id"],
            type=OpeningType(data["type"]),
            position=data["position"],
            width=data["width"],
            id=data["id"],
            height=data.get("height", 2100.0)
        )
