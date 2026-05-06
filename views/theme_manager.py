"""
Theme Manager - Dark & Light mode handler
"""
import tkinter as tk


class ThemeManager:
    """Centralized theme management for Dark/Light mode"""

    DARK = {
        "bg"          : "#151524",
        "bg2"         : "#13131F",
        "card"        : "#2A2A3E",
        "card2"       : "#2A2A3E",
        "accent"      : "#063449",
        "accent2"     : "#063449",
        "success"     : "#50FA7B",
        "warning"     : "#FFB86C",
        "danger"      : "#FF5555",
        "text"        : "#FFFFFF",
        "text_dim"    : "#AAAACC",
        "border"      : "#3A3A5E",
        "entry_bg"    : "#2A2A3E",
        "sidebar"     : "#13131F",
        "header"      : "#13131F",
        "toggle_bg"   : "#2A2A3E",
        "toggle_fg"   : "#AAAACC",
        "sep"         : "#3A3A5E",
        "tree_bg"     : "#252538",
        "tree_head"   : "#1E1E2E",
        "tree_sel"    : "#063449",
        "chart_bg"    : "#2A2A3E",
        "chart_ax"    : "#3A3A5E",
        "chart_text"  : "#FFFFFF",
        "chart_dim"   : "#AAAACC",
        "chart_grid"  : "#3A3A5E",
        "chart_colors": [
            "#FF6B6B","#FFA500","#0011FF",
            "#56CFE1","#50FA7B","#FFB86C",
            "#FF79C6","#8BE9FD"
        ],
    }

    LIGHT = {
        "bg"          : "#FFFFFF",
        "bg2"         : "#FFFFFF",
        "card"        : "#ECECEC",
        "card2"       : "#ECECEC",
        "accent"      : "#005153",
        "accent2"     : "#005153",
        "success"     : "#2ECC71",
        "warning"     : "#F39C12",
        "danger"      : "#E74C3C",
        "text"        : "#000000",
        "text_dim"    : "#5A5A7A",
        "border"      : "#D0D4E8",
        "entry_bg"    : "#FFFFFF",
        "sidebar"     : "#2A2A3E",
        "header"      : "#FFFFFF",
        "toggle_bg"   : "#E4E7F0",
        "toggle_fg"   : "#5A5A7A",
        "sep"         : "#D0D4E8",
        "tree_bg"     : "#FFFFFF",
        "tree_head"   : "#F0F2F8",
        "tree_sel"    : "#005153",
        "chart_bg"    : "#FFFFFF",
        "chart_ax"    : "#D0D4E8",
        "chart_text"  : "#1A1A2E",
        "chart_dim"   : "#5A5A7A",
        "chart_grid"  : "#D0D4E8",
        "chart_colors": [
            "#E74C3C","#E67E22","#6A58E0",
            "#00B4CC","#2ECC71","#F39C12",
            "#9B59B6","#1ABC9C"
        ],
    }

    def __init__(self):
        self._mode      = "dark"
        self._callbacks = []

    @property
    def is_dark(self):
        return self._mode == "dark"

    @property
    def c(self):
        return self.DARK if self.is_dark else self.LIGHT

    def toggle(self):
        self._mode = "light" if self.is_dark else "dark"
        self._notify()

    def register_callback(self, fn):
        self._callbacks.append(fn)

    def _notify(self):
        for fn in self._callbacks:
            try:
                fn()
            except Exception:
                pass
