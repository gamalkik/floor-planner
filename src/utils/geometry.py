"""Geometry utilities."""
import math
from src.models.point import Point


def distance(p1: Point, p2: Point) -> float:
    """Calculate distance between two points."""
    return math.sqrt((p1.x - p2.x) ** 2 + (p1.y - p2.y) ** 2)


def midpoint(p1: Point, p2: Point) -> tuple[float, float]:
    """Get midpoint between two points."""
    return ((p1.x + p2.x) / 2, (p1.y + p2.y) / 2)


def point_to_line_distance(px: float, py: float,
                           x1: float, y1: float,
                           x2: float, y2: float) -> float:
    """Calculate perpendicular distance from point to line segment."""
    line_len_sq = (x2 - x1) ** 2 + (y2 - y1) ** 2
    if line_len_sq == 0:
        return math.sqrt((px - x1) ** 2 + (py - y1) ** 2)

    t = max(0, min(1, ((px - x1) * (x2 - x1) + (py - y1) * (y2 - y1)) / line_len_sq))
    proj_x = x1 + t * (x2 - x1)
    proj_y = y1 + t * (y2 - y1)
    return math.sqrt((px - proj_x) ** 2 + (py - proj_y) ** 2)


def angle_between_points(p1: Point, p2: Point) -> float:
    """Get angle in radians from p1 to p2."""
    return math.atan2(p2.y - p1.y, p2.x - p1.x)


def snap_to_angle(x: float, y: float, origin_x: float, origin_y: float,
                  snap_angle: float = math.pi / 4) -> tuple[float, float]:
    """Snap point to nearest angle increment from origin."""
    angle = math.atan2(y - origin_y, x - origin_x)
    dist = math.sqrt((x - origin_x) ** 2 + (y - origin_y) ** 2)

    # Snap to nearest angle increment
    snapped_angle = round(angle / snap_angle) * snap_angle

    new_x = origin_x + dist * math.cos(snapped_angle)
    new_y = origin_y + dist * math.sin(snapped_angle)
    return new_x, new_y
