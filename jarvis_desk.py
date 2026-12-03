import customtkinter as ctk
import psutil

import math
import os
import platform
import re
import subprocess
import threading
from datetime import datetime

from command_engine import interpret_command
from app_control import (
    launch_any_app,
    open_notepad,
    open_calculator,
    open_file_explorer,
    open_downloads,
    open_windows_settings,
)

# Keep the HUD styling self-contained so this file does not depend on a
# separate design.py module.
HUD_COLORS = {
    "bg_main": "#07111f",
    "cyan": "#00e5ff",
    "cyan_grid": "#123044",
    "cyan_text": "#9af5ff",
    "amber": "#ffb000",
    "amber_text": "#ffd166",
}
HUD_FONTS = {
    "headline_lg": ("Segoe UI", 18, "bold"),
    "headline_md": ("Segoe UI", 14, "bold"),
    "mono_lg": ("Consolas", 13, "bold"),
}
HUD_CARD = {
    "fg_color": "#0c1a2a",
    "border_color": "#16445a",
    "border_width": 1,
    "corner_radius": 12,
}
HUD_BUTTON = {
    "fg_color": "#087f98",
    "hover_color": "#0aa6bf",
    "text_color": "#ffffff",
    "corner_radius": 8,
}
HUD_PROGRESS_CYAN = {
    "progress_color": HUD_COLORS["cyan"],
    "fg_color": "#183044",
}
HUD_PROGRESS_AMBER = {
    "progress_color": HUD_COLORS["amber"],
    "fg_color": "#183044",
}

ctk.set_appearance_mode("dark")

app = ctk.CTk()
app.title("J.A.R.V.I.S. Tactical HUD")
app.geometry("760x420")
app.configure(fg_color=HUD_COLORS["bg_main"])

# Header
header = ctk.CTkLabel(
    app, text="J.A.R.V.I.S. // TACTICAL TELEMETRY",
    font=HUD_FONTS["headline_lg"], text_color=HUD_COLORS["cyan"]
)
header.pack(pady=(16, 10))

# hud_widgets.py (or inside design.py)
import tkinter as tk
import customtkinter as ctk

class JarvisCoreCanvas(tk.Canvas):
    """Recreates .hud-grid-bg + .orbit-cw-slow / .orbit-ccw-med animations."""
    def __init__(self, master, size=240, **kwargs):
        super().__init__(
            master,
            width=size,
            height=size,
            bg=HUD_COLORS["bg_main"],
            highlightthickness=0,
            **kwargs
        )
        self.size = size
        self.angle_cw = 0
        self.angle_ccw = 360
        self.center_text = "ONLINE"
        self.draw_grid()
        self.animate()

    def draw_grid(self):
        # Recreates 40px x 40px .hud-grid-bg
        step = 40
        for i in range(0, self.size + step, step):
            self.create_line(i, 0, i, self.size, fill=HUD_COLORS["cyan_grid"])
            self.create_line(0, i, self.size, i, fill=HUD_COLORS["cyan_grid"])

    def animate(self):
        self.delete("ring")
        c = self.size // 2

        # Outer slow CW ring (.orbit-cw-slow)
        r1 = int(self.size * 0.42)
        for offset in (0, 120, 240):
            self.create_arc(
                c - r1, c - r1, c + r1, c + r1,
                start=self.angle_cw + offset, extent=75,
                style="arc", outline=HUD_COLORS["cyan"], width=3, tags="ring"
            )

        # Inner medium CCW ring (.orbit-ccw-med)
        r2 = int(self.size * 0.30)
        for offset in (0, 180):
            self.create_arc(
                c - r2, c - r2, c + r2, c + r2,
                start=self.angle_ccw + offset, extent=110,
                style="arc", outline=HUD_COLORS["amber"], width=2, tags="ring"
            )

        # Center Status Text
        self.create_text(
            c, c, text=self.center_text,
            fill=HUD_COLORS["cyan_text"],
            font=HUD_FONTS["headline_md"], tags="ring"
        )

        self.angle_cw = (self.angle_cw - 2) % 360
        self.angle_ccw = (self.angle_ccw + 4) % 360
        self.after(30, self.animate)


# Main Container
body = ctk.CTkFrame(app, fg_color="transparent")
body.pack(fill="both", expand=True, padx=24, pady=10)

# Left: Animated Arc Core
core = JarvisCoreCanvas(body, size=240)
core.pack(side="left", padx=(0, 20))

# hud_widgets.py (or inside design.py)
import tkinter as tk
import customtkinter as ctk

class JarvisCoreCanvas(tk.Canvas):
    """Recreates .hud-grid-bg + .orbit-cw-slow / .orbit-ccw-med animations."""
    def __init__(self, master, size=240, **kwargs):
        super().__init__(
            master,
            width=size,
            height=size,
            bg=HUD_COLORS["bg_main"],
            highlightthickness=0,
            **kwargs
        )
        self.size = size
        self.angle_cw = 0
        self.angle_ccw = 360
        self.center_text = "ONLINE"
        self.draw_grid()
        self.animate()

    def draw_grid(self):
        # Recreates 40px x 40px .hud-grid-bg
        step = 40
        for i in range(0, self.size + step, step):
            self.create_line(i, 0, i, self.size, fill=HUD_COLORS["cyan_grid"])
            self.create_line(0, i, self.size, i, fill=HUD_COLORS["cyan_grid"])

    def animate(self):
        self.delete("ring")
        c = self.size // 2

        # Outer slow CW ring (.orbit-cw-slow)
        r1 = int(self.size * 0.42)
        for offset in (0, 120, 240):
            self.create_arc(
                c - r1, c - r1, c + r1, c + r1,
                start=self.angle_cw + offset, extent=75,
                style="arc", outline=HUD_COLORS["cyan"], width=3, tags="ring"
            )

        # Inner medium CCW ring (.orbit-ccw-med)
        r2 = int(self.size * 0.30)
        for offset in (0, 180):
            self.create_arc(
                c - r2, c - r2, c + r2, c + r2,
                start=self.angle_ccw + offset, extent=110,
                style="arc", outline=HUD_COLORS["amber"], width=2, tags="ring"
            )

        # Center Status Text
        self.create_text(
            c, c, text=self.center_text,
            fill=HUD_COLORS["cyan_text"],
            font=HUD_FONTS["headline_md"], tags="ring"
        )

        self.angle_cw = (self.angle_cw - 2) % 360
        self.angle_ccw = (self.angle_ccw + 4) % 360
        self.after(30, self.animate)

# Right: System Metrics Card (psutil)
metrics_card = ctk.CTkFrame(body, **HUD_CARD)
metrics_card.pack(side="left", fill="both", expand=True)

cpu_label = ctk.CTkLabel(metrics_card, text="CPU LOAD: 0%", font=HUD_FONTS["mono_lg"], text_color=HUD_COLORS["cyan_text"])
cpu_label.pack(anchor="w", padx=16, pady=(16, 4))
cpu_bar = ctk.CTkProgressBar(metrics_card, **HUD_PROGRESS_CYAN)
cpu_bar.pack(fill="x", padx=16, pady=(0, 16))

ram_label = ctk.CTkLabel(metrics_card, text="MEMORY ALLOCATION: 0%", font=HUD_FONTS["mono_lg"], text_color=HUD_COLORS["amber_text"])
ram_label.pack(anchor="w", padx=16, pady=(4, 4))
ram_bar = ctk.CTkProgressBar(metrics_card, **HUD_PROGRESS_AMBER)
ram_bar.pack(fill="x", padx=16, pady=(0, 20))

def update_telemetry():
    cpu = psutil.cpu_percent()
    ram = psutil.virtual_memory().percent

    cpu_label.configure(text=f"CPU LOAD: {cpu:.1f}%")
    cpu_bar.set(cpu / 100)

    ram_label.configure(text=f"MEMORY ALLOCATION: {ram:.1f}%")
    ram_bar.set(ram / 100)

    core.center_text = f"{cpu:.0f}%"
    app.after(1000, update_telemetry)

btn = ctk.CTkButton(metrics_card, text="FORCE DIAGNOSTIC SCAN", command=update_telemetry, **HUD_BUTTON)
btn.pack(anchor="e", padx=16, pady=(0, 16))

update_telemetry()
app.mainloop()


