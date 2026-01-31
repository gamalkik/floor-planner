"""PDF export functionality."""
from PyQt6.QtCore import QMarginsF, QRectF
from PyQt6.QtGui import QPainter, QPageSize, QPageLayout
from PyQt6.QtPrintSupport import QPrinter
from PyQt6.QtWidgets import QGraphicsScene


def export_to_pdf(scene: QGraphicsScene, settings: dict) -> bool:
    """Export scene to PDF file."""
    filepath = settings.get("filepath")
    if not filepath:
        return False

    printer = QPrinter(QPrinter.PrinterMode.HighResolution)
    printer.setOutputFormat(QPrinter.OutputFormat.PdfFormat)
    printer.setOutputFileName(filepath)

    # Paper size
    paper_size = settings.get("paper_size", "A4")
    if paper_size == "A4":
        page_size = QPageSize(QPageSize.PageSizeId.A4)
    elif paper_size == "A3":
        page_size = QPageSize(QPageSize.PageSizeId.A3)
    elif paper_size == "Letter":
        page_size = QPageSize(QPageSize.PageSizeId.Letter)
    elif paper_size == "Legal":
        page_size = QPageSize(QPageSize.PageSizeId.Legal)
    else:
        page_size = QPageSize(QPageSize.PageSizeId.A4)

    # Orientation
    orientation = settings.get("orientation", "Landscape")
    if orientation == "Portrait":
        orient = QPageLayout.Orientation.Portrait
    else:
        orient = QPageLayout.Orientation.Landscape

    margins = QMarginsF(20, 20, 20, 20)
    layout = QPageLayout(page_size, orient, margins, QPageLayout.Unit.Point)
    printer.setPageLayout(layout)

    # Render
    painter = QPainter()
    if not painter.begin(printer):
        return False

    # Get scene bounds (excluding grid - items with zvalue > 0)
    items_rect = None
    for item in scene.items():
        if item.zValue() > 0:
            item_rect = item.sceneBoundingRect()
            if items_rect is None:
                items_rect = item_rect
            else:
                items_rect = items_rect.united(item_rect)

    if items_rect:
        # Add margin around content
        items_rect.adjust(-100, -100, 100, 100)

        # Get printable area in device coordinates
        page_rect = printer.pageRect(QPrinter.Unit.DevicePixel)

        # Calculate scale to fit content on page while maintaining aspect ratio
        scale_x = page_rect.width() / items_rect.width()
        scale_y = page_rect.height() / items_rect.height()
        scale = min(scale_x, scale_y) * 0.95  # 95% to leave some margin

        # Calculate target rectangle centered on page
        target_width = items_rect.width() * scale
        target_height = items_rect.height() * scale
        target_x = (page_rect.width() - target_width) / 2
        target_y = (page_rect.height() - target_height) / 2

        target_rect = QRectF(target_x, target_y, target_width, target_height)

        # Render scene to PDF
        scene.render(painter, target_rect, items_rect)

    painter.end()
    return True
