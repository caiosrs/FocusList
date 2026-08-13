"""
FocusList - Checklist flutuante para Windows (bandeja do sistema).

Execute com:  python main.py
Gerar .exe:   auto-py-to-exe  (modo "One File" + "Window Based")
"""

import sys

from PySide6.QtWidgets import QApplication

from checklist_app.config import Config
from checklist_app.overlay import Overlay
from checklist_app.tray import Tray


def main() -> int:
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)  # continua rodando em segundo plano
    app.setApplicationName("FocusList")

    config = Config.load()
    overlay = Overlay(config)
    tray = Tray(app, config, overlay)

    if config.data.get("show_overlay", True):
        overlay.show()

    tray.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
