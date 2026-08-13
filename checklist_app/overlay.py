"""
Overlay: painel translucido, encostado na direita e centralizado verticalmente.

Modo compacto  -> apenas o quadradinho + o icone de cada item.
Modo expandido -> quadradinho + icone + titulo + descricao.

O painel fica sempre no topo, sem borda e nao aparece na barra de tarefas.
Pode ser arrastado com o botao esquerdo do mouse.
"""

from __future__ import annotations

from PySide6.QtCore import Qt, QPoint
from PySide6.QtWidgets import (
    QCheckBox,
    QFrame,
    QHBoxLayout,
    QLabel,
    QVBoxLayout,
    QWidget,
)

from .config import Config
from .theme import overlay_qss


class Overlay(QWidget):
    def __init__(self, config: Config) -> None:
        super().__init__()
        self.config = config
        self._drag_offset: QPoint | None = None
        self._is_first_run = True # Flag para a posição inicial

        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)

        self.panel = QFrame(self)
        self.panel.setObjectName("panel")
        root.addWidget(self.panel)

        self.body = QVBoxLayout(self.panel)
        self.body.setContentsMargins(14, 14, 14, 14)
        self.body.setSpacing(10)

        self.refresh()
        
        # Posiciona apenas no primeiro carregamento
        if self._is_first_run:
            self.reposition()
            self._is_first_run = False

    def refresh(self) -> None:
        """Reconstroi o painel inteiro a partir da configuracao (simples e seguro)."""
        while self.body.count():
            item = self.body.takeAt(0)
            w = item.widget()
            if w is not None:
                w.deleteLater()

        compact = bool(self.config.get("compact", True))
        
        # Verifica se todas as caixinhas estao marcadas
        all_done = len(self.config.items) > 0 and all(item.get("done") for item in self.config.items)
        
        if not compact:
            header = QLabel("CHECKLIST", self.panel)
            header.setObjectName("header")
            self.body.addWidget(header)

        for index, data in enumerate(self.config.items):
            self.body.addWidget(self._build_row(index, data, compact))

        self.setStyleSheet(overlay_qss(self.config))
        
        # Se tudo estiver concluido, define opacidade 1.0 (solido/100% visivel), senao usa a config
        target_opacity = 1.0 if all_done else float(self.config.get("opacity", 0.5))
        self.setWindowOpacity(target_opacity)
        
        self.adjustSize()

    def _on_toggle(self, index: int, checked: bool) -> None:
        items = self.config.items
        if 0 <= index < len(items):
            items[index]["done"] = checked
            self.config.save()
            self.refresh() # Agora recarrega sem mover a janela

    def _build_row(self, index: int, data: dict, compact: bool) -> QWidget:
        row = QWidget(self.panel)
        layout = QHBoxLayout(row)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(10)

        box = QCheckBox(row)
        box.setChecked(bool(data.get("done")))
        box.setCursor(Qt.CursorShape.PointingHandCursor)
        box.toggled.connect(lambda checked, i=index: self._on_toggle(i, checked))
        layout.addWidget(box, 0, Qt.AlignmentFlag.AlignVCenter)

        icon = QLabel(data.get("icon", "•"), row)
        icon.setObjectName("icon")
        icon.setToolTip(f"{data.get('title', '')}\n{data.get('description', '')}".strip())
        layout.addWidget(icon, 0, Qt.AlignmentFlag.AlignVCenter)

        if not compact:
            texts = QVBoxLayout()
            texts.setContentsMargins(0, 0, 0, 0)
            texts.setSpacing(1)

            title = QLabel(data.get("title", ""), row)
            title.setObjectName("done" if data.get("done") else "title")
            texts.addWidget(title)

            description = str(data.get("description", "")).strip()
            if description:
                desc = QLabel(description, row)
                desc.setObjectName("desc")
                desc.setWordWrap(True)
                desc.setMaximumWidth(240)
                texts.addWidget(desc)

            layout.addLayout(texts, 1)

        return row

    def _on_toggle(self, index: int, checked: bool) -> None:
        items = self.config.items
        if 0 <= index < len(items):
            items[index]["done"] = checked
            self.config.save()
            self.refresh()

    # ------------------------------------------------------------------
    def reposition(self) -> None:
        """Encosta na direita, centralizado verticalmente na tela atual."""
        screen = self.screen() or self.windowHandle().screen()
        area = screen.availableGeometry()
        x = area.right() - self.width() - 18
        y = area.center().y() - self.height() // 2
        self.move(x, y)

    # arrastar o painel -------------------------------------------------
    def mousePressEvent(self, event) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            self._drag_offset = event.globalPosition().toPoint() - self.pos()

    def mouseMoveEvent(self, event) -> None:
        if self._drag_offset is not None:
            self.move(event.globalPosition().toPoint() - self._drag_offset)

    def mouseReleaseEvent(self, event) -> None:
        self._drag_offset = None
