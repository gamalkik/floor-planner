"""Measurement line model."""
import math
import uuid
from dataclasses import dataclass, field


@dataclass
class MeasurementLine:
    """A measurement line between two points."""
    start_x: float  # mm
    start_y: float  # mm
    end_x: float    # mm
    end_y: float    # mm
    id: str = field(default_factory=lambda: str(uuid.uuid4()))

    def length(self) -> float:
        """Calculate length in mm."""
        return math.sqrt((self.end_x - self.start_x)**2 + (self.end_y - self.start_y)**2)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "start_x": self.start_x,
            "start_y": self.start_y,
            "end_x": self.end_x,
            "end_y": self.end_y,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "MeasurementLine":
        return cls(
            start_x=data["start_x"],
            start_y=data["start_y"],
            end_x=data["end_x"],
            end_y=data["end_y"],
            id=data["id"],
        )
