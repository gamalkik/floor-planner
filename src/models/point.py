"""Point/Vertex model."""
import uuid
from dataclasses import dataclass, field


@dataclass
class Point:
    """A vertex in the floor plan. Coordinates in mm."""
    x: float
    y: float
    id: str = field(default_factory=lambda: str(uuid.uuid4()))

    def to_dict(self) -> dict:
        return {"id": self.id, "x": self.x, "y": self.y}

    @classmethod
    def from_dict(cls, data: dict) -> "Point":
        return cls(x=data["x"], y=data["y"], id=data["id"])

    def distance_to(self, other: "Point") -> float:
        """Calculate distance to another point in mm."""
        import math
        return math.sqrt((self.x - other.x) ** 2 + (self.y - other.y) ** 2)

    def copy(self) -> "Point":
        """Create copy with new ID."""
        return Point(x=self.x, y=self.y)
