"""Folhas de estilo (QSS) geradas a partir da configuracao do usuario."""

from __future__ import annotations

from .config import Config


def overlay_qss(cfg: Config) -> str:
    bg = cfg.get("background")
    fg = cfg.get("text")
    accent = cfg.get("accent")
    size = int(cfg.get("font_size"))

    return f"""
    #panel {{
        background-color: {bg};
        border: 1px solid {accent}44;
        border-radius: 18px;
    }}
    QLabel {{
        color: {fg};
        font-size: {size}px;
        background: transparent;
    }}
    QLabel#icon {{
        font-size: {size + 7}px;
    }}
    QLabel#title {{
        font-weight: 600;
    }}
    QLabel#desc {{
        color: {fg}99;
        font-size: {max(9, size - 2)}px;
    }}
    QLabel#done {{
        color: {fg}66;
        text-decoration: line-through;
    }}
    QLabel#header {{
        color: {accent};
        font-size: {size + 1}px;
        font-weight: 700;
        letter-spacing: 1px;
    }}
    QCheckBox {{
        spacing: 0px;
        background: transparent;
    }}
    QCheckBox::indicator {{
        width: 17px;
        height: 17px;
        border-radius: 6px;
        border: 2px solid {accent}88;
        background: transparent;
    }}
    QCheckBox::indicator:hover {{
        border-color: {accent};
    }}
    QCheckBox::indicator {{
    background: transparent;
    border-color: {accent};
    image: none;
}}

QCheckBox::indicator:checked {{
    background: transparent;
    border-color: {accent};
    image: url("img/icon-x.png");
}}
    """

def settings_qss(cfg: Config) -> str:
    accent = cfg.get("accent")
    return f"""
    QDialog {{ background: #0F1420; }}
    QWidget {{ color: #E5E7EB; font-size: 13px; }}
    QGroupBox {{
        border: 1px solid #FFFFFF1A;
        border-radius: 12px;
        margin-top: 14px;
        padding: 14px 12px 12px 12px;
        font-weight: 600;
    }}
    QGroupBox::title {{ subcontrol-origin: margin; left: 12px; padding: 0 4px; color: {accent}; }}
    QLineEdit, QSpinBox, QListWidget {{
        background: #161C2B;
        border: 1px solid #FFFFFF1A;
        border-radius: 9px;
        padding: 7px 9px;
        selection-background-color: {accent};
        selection-color: #0F1420;
    }}
    QLineEdit:focus, QSpinBox:focus {{ border-color: {accent}; }}
    QListWidget::item {{ padding: 7px; border-radius: 8px; }}
    QListWidget::item:selected {{ background: {accent}33; color: #FFFFFF; }}
    QPushButton {{
        background: #1D2637;
        border: 1px solid #FFFFFF1A;
        border-radius: 9px;
        padding: 8px 14px;
    }}
    QPushButton:hover {{ background: #26314633; border-color: {accent}; }}
    QPushButton#iconBtn {{
        padding: 0px;
        font-family: "Segoe UI Emoji", "Noto Color Emoji", "Apple Color Emoji";
        font-size: 16px;
        text-align: center;
        color: #FFFFFF;
    }}
    QPushButton#primary {{ background: {accent}; color: #0F1420; font-weight: 700; border: none; }}
    QPushButton#primary:hover {{ background: {accent}CC; }}
    QSlider::groove:horizontal {{ height: 5px; background: #FFFFFF1A; border-radius: 3px; }}
    QSlider::handle:horizontal {{
        width: 16px; margin: -6px 0; border-radius: 8px; background: {accent};
    }}
    QCheckBox::indicator {{
        width: 16px; height: 16px; border-radius: 5px;
        border: 2px solid #FFFFFF33; background: transparent;
    }}
    QCheckBox::indicator:checked {{ background: {accent}; border-color: {accent}; }}
    """
