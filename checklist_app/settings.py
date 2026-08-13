"""
Janela de configuracao: aparencia (transparencia, cores, fonte) e itens
do checklist (icone, titulo, descricao).
"""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QFont

EMOJI_FONT = "Segoe UI Emoji"
from PySide6.QtWidgets import (
    QCheckBox,
    QColorDialog,
    QDialog,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QPushButton,
    QSlider,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from .config import Config
from .theme import settings_qss

ICON_CHOICES = [
    "✅", "📋", "💻", "📧", "📞", "📚", "🧠", "💡", "🏃", "🥤",
    "🍎", "🛏️", "🧹", "💰", "🎯", "⏰", "🔥", "🌙", "☀️", "🏁",
]


class ColorButton(QPushButton):
    """Botao que abre o seletor de cor e mostra a cor atual."""

    def __init__(self, color: str, parent=None) -> None:
        super().__init__(parent)
        self.color = color
        self.setFixedSize(46, 30)
        self.clicked.connect(self._pick)
        self._paint()

    def _paint(self) -> None:
        self.setStyleSheet(
            f"background:{self.color}; border:1px solid #FFFFFF33; border-radius:8px;"
        )

    def _pick(self) -> None:
        chosen = QColorDialog.getColor(QColor(self.color), self, "Escolher cor")
        if chosen.isValid():
            self.color = chosen.name()
            self._paint()


class SettingsDialog(QDialog):
    def __init__(self, config: Config, on_apply) -> None:
        super().__init__()
        self.config = config
        self.on_apply = on_apply

        self.setWindowTitle("FocusList - Configuracoes")
        self.setMinimumSize(720, 540)

        root = QHBoxLayout(self)
        root.setContentsMargins(16, 16, 16, 16)
        root.setSpacing(16)
        root.addWidget(self._build_appearance(), 0)
        root.addWidget(self._build_items(), 1)

        self.setStyleSheet(settings_qss(config))

    # ---------------------------------------------------------------- UI
    def _build_appearance(self) -> QWidget:
        box = QGroupBox("Aparencia")
        box.setFixedWidth(280)
        layout = QVBoxLayout(box)
        layout.setSpacing(10)

        self.opacity = QSlider(Qt.Orientation.Horizontal)
        self.opacity.setRange(15, 100)
        self.opacity.setValue(int(float(self.config.get("opacity", 0.5)) * 100))
        self.opacity_label = QLabel(f"Transparencia: {self.opacity.value()}%")
        self.opacity.valueChanged.connect(
            lambda v: self.opacity_label.setText(f"Transparencia: {v}%")
        )
        layout.addWidget(self.opacity_label)
        layout.addWidget(self.opacity)

        self.bg = ColorButton(self.config.get("background"))
        self.fg = ColorButton(self.config.get("text"))
        self.accent = ColorButton(self.config.get("accent"))
        for text, widget in (
            ("Cor do fundo", self.bg),
            ("Cor do texto", self.fg),
            ("Cor de destaque", self.accent),
        ):
            row = QHBoxLayout()
            row.addWidget(QLabel(text))
            row.addStretch(1)
            row.addWidget(widget)
            layout.addLayout(row)

        size_row = QHBoxLayout()
        size_row.addWidget(QLabel("Tamanho da fonte"))
        size_row.addStretch(1)
        self.font_size = QSpinBox()
        self.font_size.setRange(9, 24)
        self.font_size.setValue(int(self.config.get("font_size", 13)))
        size_row.addWidget(self.font_size)
        layout.addLayout(size_row)

        self.compact = QCheckBox("Modo minimizado (so icones)")
        self.compact.setChecked(bool(self.config.get("compact", True)))
        layout.addWidget(self.compact)

        layout.addStretch(1)

        apply_btn = QPushButton("Salvar e aplicar")
        apply_btn.setObjectName("primary")
        apply_btn.clicked.connect(self.apply)
        layout.addWidget(apply_btn)
        return box

    def _build_items(self) -> QWidget:
        box = QGroupBox("Itens do checklist")
        layout = QVBoxLayout(box)
        layout.setSpacing(10)

        self.list = QListWidget()
        list_font = QFont(EMOJI_FONT)
        list_font.setPointSize(10)
        self.list.setFont(list_font)
        self.list.currentRowChanged.connect(self._load_item)
        layout.addWidget(self.list, 1)

        buttons = QHBoxLayout()
        for text, slot in (
            ("+ Adicionar", self._add),
            ("Remover", self._remove),
            ("↑", lambda: self._move(-1)),
            ("↓", lambda: self._move(1)),
        ):
            btn = QPushButton(text)
            btn.clicked.connect(slot)
            buttons.addWidget(btn)
        layout.addLayout(buttons)

        layout.addWidget(QLabel("Icone (representa o titulo)"))

        # Instancia o campo de edição do ícone primeiro
        self.icon_edit = QLineEdit()
        self.icon_edit.setMaxLength(4)
        self.icon_edit.setFixedWidth(50)
        self.icon_edit.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.icon_edit.textChanged.connect(self._save_item)
        emoji_font = QFont(EMOJI_FONT)
        emoji_font.setPointSize(12)
        self.icon_edit.setFont(emoji_font)

        # Cria a grade estruturada para os ícones
        icon_grid_widget = QWidget()
        grid = QGridLayout(icon_grid_widget)
        grid.setContentsMargins(0, 0, 0, 0)
        grid.setSpacing(6)

        # Coloca o ícone de referência/edição ocupando 2 linhas na coluna 0
        grid.addWidget(self.icon_edit, 0, 0, 2, 1, Qt.AlignmentFlag.AlignCenter)

        # Distribui os 20 ícones de sugestão (10 na primeira linha, 10 na segunda)
        for i, emoji in enumerate(ICON_CHOICES):
            btn = QPushButton(emoji)
            btn.setObjectName("iconBtn")
            btn.setFont(emoji_font)
            btn.setFixedSize(32, 32)
            btn.setToolTip(emoji)
            btn.clicked.connect(lambda _=False, e=emoji: self.icon_edit.setText(e))

            row = 0 if i < 10 else 1
            col = (i % 10) + 1  # Colunas de 1 a 10, pulando a coluna 0 da referência

            grid.addWidget(btn, row, col)

        layout.addWidget(icon_grid_widget)

        layout.addWidget(QLabel("Titulo"))
        self.title_edit = QLineEdit()
        self.title_edit.textChanged.connect(self._save_item)
        layout.addWidget(self.title_edit)

        layout.addWidget(QLabel("Descricao completa"))
        self.desc_edit = QLineEdit()
        self.desc_edit.textChanged.connect(self._save_item)
        layout.addWidget(self.desc_edit)

        self._reload_list()
        return box

    # ------------------------------------------------------------- itens
    def _reload_list(self, select: int = 0) -> None:
        self.list.blockSignals(True)
        self.list.clear()
        for data in self.config.items:
            self.list.addItem(
                QListWidgetItem(f"{data.get('icon', '•')}  {data.get('title', '')}")
            )
        self.list.blockSignals(False)
        if self.config.items:
            self.list.setCurrentRow(max(0, min(select, len(self.config.items) - 1)))

    def _load_item(self, row: int) -> None:
        if row < 0 or row >= len(self.config.items):
            return
        data = self.config.items[row]
        for widget, value in (
            (self.icon_edit, data.get("icon", "")),
            (self.title_edit, data.get("title", "")),
            (self.desc_edit, data.get("description", "")),
        ):
            widget.blockSignals(True)
            widget.setText(value)
            widget.blockSignals(False)

    def _save_item(self) -> None:
        row = self.list.currentRow()
        if row < 0 or row >= len(self.config.items):
            return
        data = self.config.items[row]
        data["icon"] = self.icon_edit.text() or "•"
        data["title"] = self.title_edit.text()
        data["description"] = self.desc_edit.text()
        item = self.list.item(row)
        if item:
            item.setText(f"{data['icon']}  {data['title']}")

    def _add(self) -> None:
        self.config.items.append(
            {"icon": "✅", "title": "Nova tarefa", "description": "", "done": False}
        )
        self._reload_list(len(self.config.items) - 1)

    def _remove(self) -> None:
        row = self.list.currentRow()
        if 0 <= row < len(self.config.items):
            self.config.items.pop(row)
            self._reload_list(row - 1)

    def _move(self, delta: int) -> None:
        row = self.list.currentRow()
        new = row + delta
        items = self.config.items
        if 0 <= row < len(items) and 0 <= new < len(items):
            items[row], items[new] = items[new], items[row]
            self._reload_list(new)

    # ------------------------------------------------------------ aplicar
    def apply(self) -> None:
        self.config.set("opacity", self.opacity.value() / 100)
        self.config.set("background", self.bg.color)
        self.config.set("text", self.fg.color)
        self.config.set("accent", self.accent.color)
        self.config.set("font_size", self.font_size.value())
        self.config.set("compact", self.compact.isChecked())
        self.config.save()
        self.setStyleSheet(settings_qss(self.config))
        self.on_apply()