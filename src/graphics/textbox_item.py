"""TextBox graphics item with background rectangle."""
from PyQt6.QtWidgets import QGraphicsRectItem, QGraphicsItem
from PyQt6.QtCore import Qt, QRectF
from PyQt6.QtGui import QFont, QColor, QBrush, QPen, QPainter, QTextDocument


class TextBoxItem(QGraphicsRectItem):
    """A text box with background rectangle."""

    def __init__(self, textbox_id: str, text: str, x: float, y: float,
                 font_size: int = 12, text_color: str = "#000000",
                 background_color: str = "#FFFFFF",
                 width: float | None = None, height: float | None = None):
        super().__init__()
        self.textbox_id = textbox_id
        self._text = text
        self._font_size = font_size
        self._text_color = QColor(text_color)
        self._background_color = QColor(background_color)
        self._padding = 8
        self._explicit_width = width
        self._explicit_height = height

        self._doc = QTextDocument()
        self._update_document()

        self.setPos(x, y)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsMovable, True)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsSelectable, True)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemSendsGeometryChanges, True)
        self.setAcceptHoverEvents(True)
        self.setZValue(8)

        self._scene_ref = None

    def set_scene(self, scene):
        """Store scene reference for signaling."""
        self._scene_ref = scene

    def _update_document(self):
        """Update text document and rect size."""
        font = QFont("Arial", self._font_size)
        self._doc.setDefaultFont(font)
        self._doc.setPlainText(self._text)

        # Use explicit dimensions or auto-size to text
        if self._explicit_width is not None:
            width = self._explicit_width
            self._doc.setTextWidth(width - self._padding * 2)
        else:
            width = self._doc.idealWidth() + self._padding * 2

        if self._explicit_height is not None:
            height = self._explicit_height
        else:
            height = self._doc.size().height() + self._padding * 2

        self.setRect(0, 0, width, height)

    def paint(self, painter: QPainter, option, widget=None):
        """Paint background rect and text."""
        rect = self.rect()

        # Draw background
        painter.setBrush(QBrush(self._background_color))
        if self.isSelected():
            painter.setPen(QPen(QColor(0, 120, 215), 2))
        else:
            painter.setPen(QPen(QColor(180, 180, 180), 1))
        painter.drawRect(rect)

        # Draw text
        painter.setPen(QPen(self._text_color))
        painter.translate(self._padding, self._padding)
        self._doc.drawContents(painter)

    def update_text(self, text: str):
        """Update the text content."""
        self._text = text
        self._update_document()
        self.update()

    def update_font_size(self, size: int):
        """Update font size."""
        self._font_size = size
        self._update_document()
        self.update()

    def update_text_color(self, color: str):
        """Update text color."""
        self._text_color = QColor(color)
        self.update()

    def update_background_color(self, color: str):
        """Update background color."""
        self._background_color = QColor(color)
        self.update()

    def get_text(self) -> str:
        return self._text

    def get_font_size(self) -> int:
        return self._font_size

    def get_text_color(self) -> str:
        return self._text_color.name()

    def get_background_color(self) -> str:
        return self._background_color.name()

    def update_size(self, width: float | None, height: float | None):
        """Update explicit dimensions."""
        self._explicit_width = width
        self._explicit_height = height
        self._update_document()
        self.update()

    def get_width(self) -> float:
        """Get current width (explicit or calculated)."""
        return self.rect().width()

    def get_height(self) -> float:
        """Get current height (explicit or calculated)."""
        return self.rect().height()

    def itemChange(self, change, value):
        """Handle item changes, emit signals on move."""
        if change == QGraphicsItem.GraphicsItemChange.ItemPositionHasChanged:
            if self._scene_ref:
                self._scene_ref.textbox_moved.emit(
                    self.textbox_id, self.x(), self.y()
                )
        return super().itemChange(change, value)
