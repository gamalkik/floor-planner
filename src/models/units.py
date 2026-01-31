"""Unit conversion utilities. All internal measurements stored in mm."""
from enum import Enum
from dataclasses import dataclass


class LengthUnit(Enum):
    MILLIMETERS = "mm"
    METERS = "m"
    FEET_INCHES = "ft"
    INCHES = "in"


@dataclass
class Units:
    """Handles unit conversion. Base unit is millimeters."""

    MM_PER_METER = 1000.0
    MM_PER_FOOT = 304.8
    MM_PER_INCH = 25.4

    @staticmethod
    def mm_to_m(mm: float) -> float:
        return mm / Units.MM_PER_METER

    @staticmethod
    def m_to_mm(m: float) -> float:
        return m * Units.MM_PER_METER

    @staticmethod
    def mm_to_feet_inches(mm: float) -> tuple[int, float]:
        """Returns (feet, inches)."""
        total_inches = mm / Units.MM_PER_INCH
        feet = int(total_inches // 12)
        inches = total_inches % 12
        return feet, inches

    @staticmethod
    def feet_inches_to_mm(feet: int, inches: float) -> float:
        total_inches = feet * 12 + inches
        return total_inches * Units.MM_PER_INCH

    @staticmethod
    def mm_to_inches(mm: float) -> float:
        return mm / Units.MM_PER_INCH

    @staticmethod
    def inches_to_mm(inches: float) -> float:
        return inches * Units.MM_PER_INCH

    @staticmethod
    def format_length(mm: float, unit: LengthUnit) -> str:
        """Format length for display."""
        if unit == LengthUnit.MILLIMETERS:
            return f"{mm:.0f} mm"
        elif unit == LengthUnit.METERS:
            return f"{Units.mm_to_m(mm):.2f} m"
        elif unit == LengthUnit.FEET_INCHES:
            feet, inches = Units.mm_to_feet_inches(mm)
            return f"{feet}' {inches:.1f}\""
        elif unit == LengthUnit.INCHES:
            return f"{Units.mm_to_inches(mm):.2f} in"
        return str(mm)

    @staticmethod
    def parse_length(text: str, unit: LengthUnit) -> float:
        """Parse user input to mm."""
        text = text.strip()
        if unit == LengthUnit.MILLIMETERS:
            return float(text.replace("mm", "").strip())
        elif unit == LengthUnit.METERS:
            return Units.m_to_mm(float(text.replace("m", "").strip()))
        elif unit == LengthUnit.INCHES:
            return Units.inches_to_mm(float(text.replace("in", "").replace('"', "").strip()))
        elif unit == LengthUnit.FEET_INCHES:
            # Parse formats like "5' 6\"" or "5 6" or just "5"
            text = text.replace("'", " ").replace('"', " ").replace("ft", " ").replace("in", " ")
            parts = text.split()
            if len(parts) >= 2:
                return Units.feet_inches_to_mm(int(parts[0]), float(parts[1]))
            else:
                return Units.feet_inches_to_mm(int(parts[0]), 0)
        return float(text)
