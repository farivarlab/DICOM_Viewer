import re

import numpy as np
from PySide6.QtGui import QPalette

from nyxel.app import MainWindow
from nyxel.theme import apply_theme, theme_colors, theme_stylesheet
from test_workflow import app, study, install


def _contrast(first, second):
    def luminance(value):
        channels = [int(value[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        red, green, blue = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
        return 0.2126 * red + 0.7152 * green + 0.0722 * blue
    light, dark = sorted((luminance(first), luminance(second)), reverse=True)
    return (light + 0.05) / (dark + 0.05)


def test_modern_highlights_use_black_or_white_text_with_strong_contrast(app):
    for name in ("cockpit", "modern-light"):
        colors = theme_colors(name)
        text = colors["selected_text"]
        # Selections, menus, pressed buttons and hovered controls all draw
        # selected_text, so it must be pure black or white, whichever reads
        # better on every one of those fills (WCAG AAA is 7:1).
        assert text in ("#000000", "#ffffff"), name
        other = "#000000" if text == "#ffffff" else "#ffffff"
        for fill in ("selected", "hover", "tab_hover"):
            assert _contrast(text, colors[fill]) >= 7, (name, fill)
            assert _contrast(text, colors[fill]) > _contrast(other, colors[fill]), (name, fill)
    stylesheet = theme_stylesheet("cockpit")
    for rule in ("QToolButton:hover, QPushButton:hover", "QTabBar::tab:!selected:hover", "QMenu::item:selected"):
        assert re.search(re.escape(rule) + r"[^{]*\{[^}]*color: #ffffff", stylesheet), rule


def test_theme_switch_keeps_image_values_selection_and_marks(app, study, tmp_path):
    window = MainWindow(settings_path=tmp_path / "settings.ini")
    window.show()
    install(window, study, app)
    before = window.image_capture(False)
    original = bytes(before.bits())
    old_icon = window.open_action.icon().cacheKey()
    try:
        window.set_theme("dark", persist=False)
        app.processEvents()
        assert window.theme_name == "dark"
        assert window.theme_actions["dark"].isChecked()
        assert window.theme_toggle.isChecked()
        assert app.palette().color(QPalette.ColorRole.Base).lightness() < 60
        assert window.open_action.icon().cacheKey() != old_icon
        assert bytes(window.image_capture(False).bits()) == original
        assert window.mode == "2D stack"
        window.theme_actions["light"].trigger()
        assert window.theme_name == "light"
        assert app.palette().color(QPalette.ColorRole.Base).lightness() > 230
    finally:
        window.close()
        apply_theme(app, "light")


def test_theme_preference_uses_portable_ini(app, tmp_path):
    settings = tmp_path / "portable.ini"
    first = MainWindow(settings_path=settings)
    first.set_theme("dark")
    first.close()
    second = MainWindow(settings_path=settings)
    try:
        assert settings.is_file()
        assert second.theme_name == "dark"
        assert second.theme_actions["dark"].isChecked()
    finally:
        second.close()
        apply_theme(app, "light")
