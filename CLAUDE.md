# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Commands

```bash
# Install dependencies
pip install -r requirements.txt

# Run application
python main.py
```

No test framework configured. No linting setup.

## Architecture

PyQt6 floor plan CAD application following MVC pattern.

### Core Components

- **main.py** - Entry point, creates QApplication and MainWindow
- **src/app.py** - MainWindow orchestrates all components, handles menus and file operations
- **src/views/canvas.py** - Main drawing area (QGraphicsView), manages DrawMode states and mouse interactions
- **src/views/toolbar.py** - Mode selector (SELECT, DRAW_WALL, PLACE_DOOR, PLACE_WINDOW, PLACE_LABEL, PLACE_FURNITURE)
- **src/views/properties_panel.py** - Right panel showing selected item properties

### Data Models (src/models/)

All use `@dataclass` with `to_dict()`/`from_dict()` for JSON serialization:
- **Building** → contains Floors, unit setting, scale
- **Floor** → contains Points, Walls, Openings, Rooms, Furniture
- **Point** → x, y coordinates (stored in millimeters)
- **Wall** → connects two Points, has thickness and opening_ids
- **Opening** → door/window on a wall (position 0-1 along wall)
- **Room** → name, wall_ids, label position, fill_color
- **Furniture** → type, position, dimensions, rotation

**All internal measurements in millimeters.**

### Graphics Items (src/graphics/)

QGraphicsItem subclasses that render models:
- **PointItem** - draggable vertex
- **WallItem** - line with length label
- **OpeningItem** - door (swing arc) or window (double line)
- **RoomLabelItem** - movable text
- **FurnitureItem** - shape with rotation handle
- **ScaleBarItem** - reference scale

Z-order: Grid(0) < Walls(5) < Furniture(6) < Openings(7) < RoomLabels(8) < Points(10) < ScaleBar(100)

### Utils (src/utils/)

- **geometry.py** - distance, midpoint, point_to_line_distance, angle calculations
- **units.py** - mm ↔ m/ft/in conversion, format_length(), parse_length()
- **pdf_export.py** - exports scene to PDF using QPrinter (not reportlab)

## File Format

`.floorplan` files are JSON:
```json
{
  "name": "string",
  "unit": "m",
  "scale": 100.0,
  "floors": [{ "points": [], "walls": [], "openings": [], "rooms": [], "furniture": [] }]
}
```

## Key Constants

- `SNAP_DISTANCE = 15` pixels (canvas.py)
- Default wall thickness: 150mm
- Grid spacing: 50px
