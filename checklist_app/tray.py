"""Icone na bandeja do Windows (icones ocultos) com o menu do aplicativo."""

from __future__ import annotations

from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QAction, QBrush, QColor, QIcon, QPainter, QPen, QPixmap
from PySide6.QtWidgets import QApplication, QMenu, QSystemTrayIcon

from .config import Config
from .overlay import Overlay
from .settings import SettingsDialog


def build_icon(accent: str) -> QIcon:
    """Desenha o icone (checkbox com um check) - evita depender de arquivo externo."""
    pixmap = QPixmap(64, 64)
    pixmap.fill(Qt.GlobalColor.transparent)

    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    painter.setBrush(QBrush(QColor(accent)))
    painter.setPen(Qt.PenStyle.NoPen)
    painter.drawRoundedRect(QRectF(6, 6, 52, 52), 14, 14)

    pen = QPen(QColor("#0F1420"))
    pen.setWidth(8)
    pen.setCapStyle(Qt.PenCapStyle.RoundCap)
    pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
    painter.setPen(pen)
    painter.drawLine(19, 33, 28, 43)
    painter.drawLine(28, 43, 45, 22)
    painter.end()

    return QIcon(pixmap)


class Tray(QSystemTrayIcon):
    def __init__(self, app: QApplication, config: Config, overlay: Overlay) -> None:
        super().__init__(build_icon(config.get("accent")))
        self.app = app
        self.config = config
        self.overlay = overlay
        self.dialog: SettingsDialog | None = None

        self.setToolTip("FocusList - checklist flutuante")

        menu = QMenu()
        self.toggle_action = QAction("Mostrar checklist", menu, checkable=True)
        self.toggle_action.setChecked(bool(config.get("show_overlay", True)))
        self.toggle_action.triggered.connect(self.toggle_overlay)
        menu.addAction(self.toggle_action)

        settings_action = QAction("Configurar...", menu)
        settings_action.triggered.connect(self.open_settings)
        menu.addAction(settings_action)

        reset_action = QAction("Desmarcar tudo", menu)
        reset_action.triggered.connect(self.reset_checks)
        menu.addAction(reset_action)

        center_action = QAction("Recentralizar na direita", menu)
        center_action.triggered.connect(self.overlay.reposition)
        menu.addAction(center_action)

        menu.addSeparator()
        quit_action = QAction("Sair", menu)
        quit_action.triggered.connect(self.app.quit)
        menu.addAction(quit_action)

        self.setContextMenu(menu)
        self.activated.connect(self._on_activated)

    # ------------------------------------------------------------------
    def _on_activated(self, reason) -> None:
        if reason == QSystemTrayIcon.ActivationReason.Trigger:  # clique simples
            self.open_settings()

    def toggle_overlay(self, checked: bool) -> None:
        self.config.set("show_overlay", checked)
        self.config.save()
        self.overlay.setVisible(checked)

    def reset_checks(self) -> None:
        for item in self.config.items:
            item["done"] = False
        self.config.save()
        self.overlay.refresh()

    def open_settings(self) -> None:
        if self.dialog is None:
            self.dialog = SettingsDialog(self.config, self.apply_changes)
        self.dialog.show()
        self.dialog.raise_()
        self.dialog.activateWindow()

    def apply_changes(self) -> None:
        self.overlay.refresh()
        self.setIcon(build_icon(self.config.get("accent")))
        if self.config.get("show_overlay", True):
            self.overlay.show()
