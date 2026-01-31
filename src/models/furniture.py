"""Furniture/equipment model."""
import uuid
from dataclasses import dataclass, field
from enum import Enum


class FurnitureType(Enum):
    """Predefined furniture types with default sizes."""
    RECT = "rect"
    OVAL = "oval"
    TOILET = "toilet"
    BATH = "bath"
    SHOWER = "shower"
    VANITY = "vanity"
    SINK = "sink"


# Default sizes in mm: (width, height, shape)
FURNITURE_PRESETS = {
    FurnitureType.TOILET: (400, 700, "rect"),
    FurnitureType.BATH: (700, 1700, "rect"),
    FurnitureType.SHOWER: (900, 900, "rect"),
    FurnitureType.VANITY: (600, 500, "rect"),
    FurnitureType.SINK: (450, 350, "oval"),
    FurnitureType.RECT: (500, 500, "rect"),
    FurnitureType.OVAL: (500, 500, "oval"),
}


@dataclass
class Furniture:
    """A furniture or equipment item."""
    furniture_type: FurnitureType
    x: float  # Position in mm
    y: float
    width: float  # mm
    height: float  # mm
    rotation: float = 0.0  # degrees
    label: str = ""
    color: str = "#FFFFFF"  # Default white (architectural style)
    svg_path: str = ""  # Optional SVG file path for custom symbols
    id: str = field(default_factory=lambda: str(uuid.uuid4()))

    @property
    def shape(self) -> str:
        """Get shape type (rect or oval)."""
        preset = FURNITURE_PRESETS.get(self.furniture_type)
        if preset:
            return preset[2]
        return "rect"

    def to_dict(self) -> dict:
        data = {
            "id": self.id,
            "type": self.furniture_type.value,
            "x": self.x,
            "y": self.y,
            "width": self.width,
            "height": self.height,
            "rotation": self.rotation,
            "label": self.label,
            "color": self.color,
        }
        if self.svg_path:
            data["svg_path"] = self.svg_path
        return data

    @classmethod
    def from_dict(cls, data: dict) -> "Furniture":
        return cls(
            id=data["id"],
            furniture_type=FurnitureType(data["type"]),
            x=data["x"],
            y=data["y"],
            width=data["width"],
            height=data["height"],
            rotation=data.get("rotation", 0.0),
            label=data.get("label", ""),
            color=data.get("color", "#FFFFFF"),
            svg_path=data.get("svg_path", ""),
        )

    @classmethod
    def create_preset(cls, furniture_type: FurnitureType, x: float, y: float) -> "Furniture":
        """Create furniture with preset default size."""
        preset = FURNITURE_PRESETS.get(furniture_type, (500, 500, "rect"))
        return cls(
            furniture_type=furniture_type,
            x=x,
            y=y,
            width=preset[0],
            height=preset[1],
        )
