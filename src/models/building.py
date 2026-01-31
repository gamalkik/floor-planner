"""Building model - root container for multi-floor plans."""
import json
from dataclasses import dataclass, field
from .floor import Floor
from .units import LengthUnit


@dataclass
class Building:
    """Root container for a floor plan project."""
    name: str = "Untitled"
    unit: LengthUnit = LengthUnit.METERS
    scale: float = 100.0  # 1:100 default
    floors: list[Floor] = field(default_factory=list)

    def __post_init__(self):
        if not self.floors:
            self.floors.append(Floor(name="Floor 1"))

    def add_floor(self, name: str = None) -> Floor:
        if name is None:
            name = f"Floor {len(self.floors) + 1}"
        floor = Floor(name=name)
        self.floors.append(floor)
        return floor

    def remove_floor(self, index: int) -> None:
        if len(self.floors) > 1 and 0 <= index < len(self.floors):
            del self.floors[index]

    def get_floor(self, index: int) -> Floor | None:
        if 0 <= index < len(self.floors):
            return self.floors[index]
        return None

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "unit": self.unit.value,
            "scale": self.scale,
            "floors": [f.to_dict() for f in self.floors]
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Building":
        building = cls(
            name=data.get("name", "Untitled"),
            unit=LengthUnit(data.get("unit", "m")),
            scale=data.get("scale", 100.0)
        )
        building.floors = []
        for f_data in data.get("floors", []):
            building.floors.append(Floor.from_dict(f_data))
        if not building.floors:
            building.floors.append(Floor(name="Floor 1"))
        return building

    def save(self, filepath: str) -> None:
        """Save to JSON file."""
        with open(filepath, 'w') as f:
            json.dump(self.to_dict(), f, indent=2)

    @classmethod
    def load(cls, filepath: str) -> "Building":
        """Load from JSON file."""
        with open(filepath, 'r') as f:
            data = json.load(f)
        return cls.from_dict(data)
