"""Main application window."""
from PyQt6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                             QTabBar, QPushButton, QStatusBar, QFileDialog,
                             QMessageBox, QSplitter)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QAction, QKeySequence

from src.views.canvas import Canvas, DrawMode
from src.views.toolbar import Toolbar
from src.views.properties_panel import PropertiesPanel
from src.views.dialogs.export_dialog import ExportDialog
from src.models import Building
from src.models.units import LengthUnit, Units
from src.utils.pdf_export import export_to_pdf


class MainWindow(QMainWindow):
    """Main application window."""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Floor Plan - Untitled")
        self.setMinimumSize(1024, 768)

        self._current_file = None
        self._setup_ui()
        self._setup_menus()
        self._connect_signals()

    def _setup_ui(self):
        # Central widget
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Toolbar
        self.toolbar = Toolbar()
        self.addToolBar(self.toolbar)

        # Floor tabs
        floor_widget = QWidget()
        floor_layout = QHBoxLayout(floor_widget)
        floor_layout.setContentsMargins(5, 2, 5, 2)

        self.floor_tabs = QTabBar()
        self.floor_tabs.addTab("Floor 1")
        self.floor_tabs.setTabsClosable(True)
        floor_layout.addWidget(self.floor_tabs)

        add_floor_btn = QPushButton("+")
        add_floor_btn.setFixedWidth(30)
        add_floor_btn.clicked.connect(self._add_floor)
        floor_layout.addWidget(add_floor_btn)
        floor_layout.addStretch()

        main_layout.addWidget(floor_widget)

        # Splitter for canvas and properties
        splitter = QSplitter(Qt.Orientation.Horizontal)

        self.canvas = Canvas()
        splitter.addWidget(self.canvas)

        self.properties = PropertiesPanel()
        splitter.addWidget(self.properties)

        splitter.setSizes([800, 200])
        main_layout.addWidget(splitter)

        # Status bar
        self.status = QStatusBar()
        self.setStatusBar(self.status)
        self._update_status()

    def _setup_menus(self):
        menubar = self.menuBar()

        # File menu
        file_menu = menubar.addMenu("&File")

        new_action = QAction("&New", self)
        new_action.setShortcut(QKeySequence.StandardKey.New)
        new_action.triggered.connect(self._new_file)
        file_menu.addAction(new_action)

        open_action = QAction("&Open...", self)
        open_action.setShortcut(QKeySequence.StandardKey.Open)
        open_action.triggered.connect(self._open_file)
        file_menu.addAction(open_action)

        file_menu.addSeparator()

        save_action = QAction("&Save", self)
        save_action.setShortcut(QKeySequence.StandardKey.Save)
        save_action.triggered.connect(self._save_file)
        file_menu.addAction(save_action)

        save_as_action = QAction("Save &As...", self)
        save_as_action.setShortcut(QKeySequence("Ctrl+Shift+S"))
        save_as_action.triggered.connect(self._save_file_as)
        file_menu.addAction(save_as_action)

        file_menu.addSeparator()

        export_action = QAction("&Export PDF...", self)
        export_action.setShortcut(QKeySequence("Ctrl+E"))
        export_action.triggered.connect(self._export_pdf)
        file_menu.addAction(export_action)

        file_menu.addSeparator()

        exit_action = QAction("E&xit", self)
        exit_action.setShortcut(QKeySequence.StandardKey.Quit)
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)

        # Edit menu
        edit_menu = menubar.addMenu("&Edit")

        undo_action = QAction("&Undo", self)
        undo_action.setShortcut(QKeySequence.StandardKey.Undo)
        edit_menu.addAction(undo_action)

        redo_action = QAction("&Redo", self)
        redo_action.setShortcut(QKeySequence.StandardKey.Redo)
        edit_menu.addAction(redo_action)

        edit_menu.addSeparator()

        delete_action = QAction("&Delete", self)
        delete_action.setShortcut(QKeySequence.StandardKey.Delete)
        delete_action.triggered.connect(self.canvas._delete_selected)
        edit_menu.addAction(delete_action)

        # View menu
        view_menu = menubar.addMenu("&View")

        zoom_in = QAction("Zoom &In", self)
        zoom_in.setShortcut(QKeySequence.StandardKey.ZoomIn)
        zoom_in.triggered.connect(lambda: self.canvas.scale(1.2, 1.2))
        view_menu.addAction(zoom_in)

        zoom_out = QAction("Zoom &Out", self)
        zoom_out.setShortcut(QKeySequence.StandardKey.ZoomOut)
        zoom_out.triggered.connect(lambda: self.canvas.scale(0.8, 0.8))
        view_menu.addAction(zoom_out)

        zoom_fit = QAction("&Fit to Window", self)
        zoom_fit.setShortcut(QKeySequence("Ctrl+0"))
        view_menu.addAction(zoom_fit)

    def _connect_signals(self):
        self.toolbar.mode_changed.connect(self.canvas.set_mode)
        self.toolbar.unit_changed.connect(self._on_unit_changed)
        self.floor_tabs.currentChanged.connect(self._on_floor_changed)
        self.floor_tabs.tabCloseRequested.connect(self._remove_floor)
        self.canvas.selection_changed.connect(self._on_selection_changed)

    def _update_status(self):
        mode = self.canvas.mode.value.capitalize()
        unit = self.canvas.unit.value
        self.status.showMessage(f"Mode: {mode} | Unit: {unit}")

    def _on_unit_changed(self, unit: LengthUnit):
        self.canvas.update_unit(unit)
        self.properties.set_unit(unit)
        self._update_status()

    def _on_floor_changed(self, index: int):
        self.canvas.set_floor(index)
        self.properties.set_floor(self.canvas.current_floor)

    def _on_selection_changed(self, item):
        self.properties.set_floor(self.canvas.current_floor)
        self.properties.update_selection(item)

    def _add_floor(self):
        floor = self.canvas.building.add_floor()
        self.floor_tabs.addTab(floor.name)
        self.floor_tabs.setCurrentIndex(len(self.canvas.building.floors) - 1)

    def _remove_floor(self, index: int):
        if len(self.canvas.building.floors) <= 1:
            return
        self.canvas.building.remove_floor(index)
        self.floor_tabs.removeTab(index)

    def _new_file(self):
        self.canvas.new_building()
        self._current_file = None
        self.setWindowTitle("Floor Plan - Untitled")

        # Reset floor tabs
        while self.floor_tabs.count() > 1:
            self.floor_tabs.removeTab(1)
        self.floor_tabs.setTabText(0, "Floor 1")

    def _open_file(self):
        filepath, _ = QFileDialog.getOpenFileName(
            self, "Open Floor Plan", "",
            "Floor Plan Files (*.floorplan);;JSON Files (*.json);;All Files (*)"
        )
        if filepath:
            try:
                building = Building.load(filepath)
                self.canvas.load_building(building)
                self._current_file = filepath
                self.setWindowTitle(f"Floor Plan - {filepath}")

                # Update floor tabs
                while self.floor_tabs.count() > 0:
                    self.floor_tabs.removeTab(0)
                for floor in building.floors:
                    self.floor_tabs.addTab(floor.name)

                # Update unit selector
                self.toolbar.set_unit(building.unit)

            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to open file:\n{e}")

    def _save_file(self):
        if self._current_file:
            self._do_save(self._current_file)
        else:
            self._save_file_as()

    def _save_file_as(self):
        filepath, _ = QFileDialog.getSaveFileName(
            self, "Save Floor Plan", "",
            "Floor Plan Files (*.floorplan);;JSON Files (*.json)"
        )
        if filepath:
            if not filepath.endswith(('.floorplan', '.json')):
                filepath += '.floorplan'
            self._do_save(filepath)

    def _do_save(self, filepath: str):
        try:
            self.canvas.building.save(filepath)
            self._current_file = filepath
            self.setWindowTitle(f"Floor Plan - {filepath}")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to save file:\n{e}")

    def _export_pdf(self):
        dialog = ExportDialog(self)
        if dialog.exec():
            settings = dialog.get_settings()
            if export_to_pdf(self.canvas._scene, settings):
                QMessageBox.information(self, "Export",
                                       f"Exported to {settings['filepath']}")
            else:
                QMessageBox.critical(self, "Error", "Failed to export PDF")
