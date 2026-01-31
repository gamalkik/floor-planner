"""TextBox model for multi-line text elements."""
import uuid
from dataclasses import dataclass, field


@dataclass
class TextBox:
    """A text box element with background."""
    text: str
    x: float  # mm
    y: float  # mm
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    font_size: int = 12
    text_color: str = "#000000"
    background_color: str = "#FFFFFF"
    width: float | None = None   # None = auto-size to text
    height: float | None = None  # None = auto-size to text

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "text": self.text,
            "x": self.x,
            "y": self.y,
            "font_size": self.font_size,
            "text_color": self.text_color,
            "background_color": self.background_color,
            "width": self.width,
            "height": self.height,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "TextBox":
        return cls(
            id=data["id"],
            text=data["text"],
            x=data["x"],
            y=data["y"],
            font_size=data.get("font_size", 12),
            text_color=data.get("text_color", "#000000"),
            background_color=data.get("background_color", "#FFFFFF"),
            width=data.get("width"),
            height=data.get("height"),
        )
