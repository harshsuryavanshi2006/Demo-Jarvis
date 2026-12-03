import customtkinter as ctk
import tkinter as tk
import math
import os
import platform
import re
import subprocess
import threading
import webbrowser
from urllib.parse import quote_plus
from datetime import datetime

import psutil

from command_engine import interpret_command
from app_control import (
    launch_any_app,
    open_notepad,
    open_calculator,
    open_file_explorer,
    open_downloads,
    open_windows_settings,
)

# ============================================================
# J.A.R.V.I.S — TACTICAL HUD DASHBOARD (CUSTOMTKINTER PORT)
# ============================================================

APP_VERSION = "7.4"
FONT_MICRO = ("Consolas", 9)
FONT_SMALL = ("Segoe UI", 10)
FONT_BODY = ("Segoe UI", 11)
FONT_HEADING = ("Bahnschrift", 13, "bold")

BG = "#050F1C"
TOPBAR = "#0A1421"
PANEL = "#121C29"
PANEL_ALT = "#16202E"
PANEL_HIGH = "#212B38"
BORDER = "#3B494C"
BORDER_GLOW = "#00E5FF"
CYAN = "#00E5FF"
CYAN_MID = "#0284C7"
CYAN_DARK = "#00626E"
GREEN = "#00F5A8"
WHITE = "#D9E3F6"
MUTED = "#849396"
AMBER = "#FFB95F"
RED = "#FF3B5C"
RED_DARK = "#440D19"

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class JarvisTacticalHUD(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("J.A.R.V.I.S. Tactical HUD Dashboard")
        self.geometry("1520x900")
        self.minsize(1200, 740)
        self.configure(fg_color=BG)

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=0)  # Top header
        self.grid_rowconfigure(1, weight=1)  # 3-column HUD
        self.grid_rowconfigure(2, weight=0)  # Bottom command & coordinate strip

        self.phase = 0.0
        self.hud_mode = "scan"  # standby | scan | overdrive
        self.motion_paused = False
        self.active_tab = "COMMAND CENTER"
        self.top_tabs = {}
        self.mode_buttons = {}
        self._telemetry_inflight = False
        self._ticks_since_win_scan = 4

        self._build_topbar()
        self._build_hud_columns()
        self._build_bottom_bar()

        self.set_mode("scan")
        self.log_action(f"J.A.R.V.I.S. Tactical HUD v{APP_VERSION} initialized.")
        self.log_action("Orbital telemetry & command engine online.")
        self.set_status("CORE ONLINE", CYAN)

        psutil.cpu_percent(interval=None)
        self.update_clock()
        self.animate_hud()
        self.schedule_telemetry()

    # ------------------------- HELPERS -------------------------

    def _hud_panel(
        self,
        parent,
        title: str,
        badge: str | None = None,
        badge_color: str = CYAN,
        height: int | None = None,
    ):
        frame = ctk.CTkFrame(
            parent,
            fg_color=PANEL,
            corner_radius=6,
            border_width=1,
            border_color=BORDER,
            height=height or 80,
        )
        if height:
            frame.grid_propagate(False)

        hdr = ctk.CTkFrame(frame, fg_color=PANEL_ALT, corner_radius=4, height=24)
        hdr.pack(fill="x", padx=3, pady=(3, 4))
        hdr.pack_propagate(False)

        ctk.CTkLabel(hdr, text=f"◈  {title}", font=FONT_MICRO, text_color=CYAN).pack(side="left", padx=8)
        if badge:
            ctk.CTkLabel(hdr, text=badge, font=FONT_MICRO, text_color=badge_color).pack(side="right", padx=8)
        return frame

    def log_action(self, message: str):
        self.feed_box.configure(state="normal")
        ts = datetime.now().strftime("%H:%M:%S")
        self.feed_box.insert("end", f"[{ts}]  {message}\n")
        self.feed_box.see("end")
        self.feed_box.configure(state="disabled")

    def set_status(self, text: str, color: str = CYAN):
        self.core_status_label.configure(text=text, text_color=color)
        self.top_status_pill.configure(text=f"● {text}", text_color=color)

    def set_mode(self, mode_name: str):
        self.hud_mode = mode_name
        for m, btn in self.mode_buttons.items():
            active = m == mode_name
            if m == "overdrive":
                btn.configure(
                    fg_color="#3A2608" if active else PANEL_HIGH,
                    border_color=AMBER if active else BORDER,
                    text_color=AMBER,
                )
            else:
                btn.configure(
                    fg_color=CYAN_DARK if active else PANEL_HIGH,
                    border_color=BORDER_GLOW if active else BORDER,
                    text_color=WHITE if active else CYAN,
                )

        if mode_name == "standby":
            self.wordmark_label.configure(text_color=MUTED)
            self.subtitle_label.configure(text="STANDBY // LOW POWER")
            self.set_status("STANDBY", AMBER)
        elif mode_name == "overdrive":
            self.wordmark_label.configure(text_color=AMBER)
            self.subtitle_label.configure(text="OVERDRIVE // MAX THROUGHPUT")
            self.set_status("OVERDRIVE", AMBER)
        else:
            self.wordmark_label.configure(text_color=CYAN)
            self.subtitle_label.configure(text="NEURAL SYNC // 99.8%")
            self.set_status("CORE ONLINE", CYAN)

        self.log_action(f"HUD mode set to {mode_name.upper()}.")

    def toggle_motion(self):
        self.motion_paused = not self.motion_paused
        if self.motion_paused:
            self.motion_btn.configure(text="▶  RESUME MOTION", border_color=AMBER, text_color=AMBER)
            self.log_action("HUD ring & equalizer motion paused.")
        else:
            self.motion_btn.configure(text="⏸  PAUSE MOTION", border_color=BORDER, text_color=CYAN)
            self.log_action("HUD ring & equalizer motion resumed.")

    def select_tab(self, tab_name: str):
        self.active_tab = tab_name
        for name, btn in self.top_tabs.items():
            is_sel = name == tab_name
            btn.configure(
                fg_color=CYAN_DARK if is_sel else PANEL_ALT,
                border_color=BORDER_GLOW if is_sel else BORDER,
                text_color=WHITE if is_sel else MUTED,
            )
        self.tab_subtitle.configure(text=f"{tab_name} // TACTICAL TELEMETRY")
        self.log_action(f"Switched view to {tab_name}.")

    def run_quick_action(self, label: str, fn):
        try:
            res = fn()
            self.log_action(f"[{label}] {res}")
            self.set_status("ACTION COMPLETE", GREEN)
        except Exception as exc:
            self.log_action(f"[{label}] ERROR: {exc}")
            self.set_status("ACTION ERROR", RED)

    def emergency_stop(self):
        self.set_mode("standby")
        self.set_status("EMERGENCY HOLD", RED)
        self.log_action("EMERGENCY STOP engaged — tactical hold active.")

    # ------------------------- AI COMMANDS -------------------------

    def execute_command(self):
        cmd = self.command_entry.get().strip()
        if not cmd:
            return
        self.command_entry.delete(0, "end")
        self.log_action(f"USER > {cmd}")
        self.set_status("PROCESSING", CYAN)

        def worker():
            try:
                result = interpret_command(cmd)
            except Exception as exc:
                result = {"action": "error", "message": str(exc)}
            try:
                self.after(0, lambda r=result: self._handle_ai_result(r))
            except tk.TclError:
                pass

        threading.Thread(target=worker, daemon=True).start()

    def _handle_ai_result(self, result):
        if not isinstance(result, dict):
            self.log_action("AI ERROR: Invalid response format.")
            self.set_status("AI ERROR", RED)
            return

        action = result.get("action")
        message = result.get("message", "")

        if action == "error":
            self.log_action(f"AI ERROR: {message}")
            self.set_status("COMMAND FAILED", RED)
        elif action == "launch_app":
            app = (result.get("target_app") or "").strip()
            if not app:
                self.log_action("AI did not identify a target application.")
                self.set_status("NO APP SPECIFIED", AMBER)
                return
            out = launch_any_app(app)
            self.log_action(out)
            ok = str(out).lower().startswith(("launching", "opened", "success"))
            self.set_status("LAUNCHING" if ok else "NOT FOUND", GREEN if ok else AMBER)
        elif action == "open_website":
            url = (result.get("url") or "").strip()
            if not url:
                self.log_action("AI did not provide a website address.")
                self.set_status("NO WEBSITE", AMBER)
                return
            if not url.startswith(("https://", "http://")):
                url = "https://" + url
            webbrowser.open(url, new=2)
            self.log_action(f"JARVIS > Opening {url}")
            self.set_status("OPENING WEBSITE", GREEN)
        elif action == "google_search":
            query = (result.get("query") or "").strip()
            if not query:
                self.log_action("AI did not provide a Google search query.")
                self.set_status("EMPTY SEARCH", AMBER)
                return
            url = "https://www.google.com/search?q=" + quote_plus(query)
            webbrowser.open(url, new=2)
            self.log_action(f"JARVIS > Google search: {query}")
            self.set_status("GOOGLE SEARCH", GREEN)
        elif action == "chat":
            self.log_action(f"JARVIS > {message}")
            self.set_status("CORE ONLINE", CYAN)
        else:
            self.log_action(f"Unsupported AI action: {action}")
            self.set_status("UNSUPPORTED", AMBER)

    # ------------------------- CLOCK & TACTICAL CORE ANIMATION -------------------------

    def update_clock(self):
        now = datetime.now()
        self.clock_label.configure(text=now.strftime("%H:%M:%S"))
        self.date_label.configure(text=now.strftime("%a %b %d, %Y").upper())
        self.after(1000, self.update_clock)

    def animate_hud(self):
        self._draw_tactical_core()
        if not self.motion_paused:
            speed = 0.6 if self.hud_mode == "standby" else (6.5 if self.hud_mode == "overdrive" else 2.8)
            self.phase = (self.phase + speed) % 360.0
        self.after(40, self.animate_hud)

    def _draw_tactical_core(self):
        c = self.core_canvas
        if not c.winfo_exists():
            return
        c.delete("all")
        w = max(320, int(c.winfo_width() or 520))
        h = max(320, int(c.winfo_height() or 520))
        cx, cy = w // 2, h // 2

        # Subtle HUD grid
        for gx in range(20, w, 40):
            c.create_line(gx, 0, gx, h, fill="#0D2236", width=1)
        for gy in range(20, h, 40):
            c.create_line(0, gy, w, gy, fill="#0D2236", width=1)

        accent = AMBER if self.hud_mode == "overdrive" else (MUTED if self.hud_mode == "standby" else CYAN)
        max_r = min(195, int(min(w, h) * 0.42))

        # Layer 1: Outer segmented degree ring (slow CW)
        r1 = max_r
        c.create_oval(cx - r1, cy - r1, cx + r1, cy + r1, outline="#263848", width=1, dash=(2, 8))
        c.create_arc(
            cx - (r1 - 8), cy - (r1 - 8), cx + (r1 - 8), cy + (r1 - 8),
            start=self.phase * 0.45, extent=140, style=tk.ARC, outline=accent, width=2
        )
        c.create_arc(
            cx - (r1 - 8), cy - (r1 - 8), cx + (r1 - 8), cy + (r1 - 8),
            start=self.phase * 0.45 + 180, extent=90, style=tk.ARC, outline=CYAN_MID, width=1.5
        )

        # Cardinal tick marks
        for deg in (0, 90, 180, 270):
            rad = math.radians(deg + self.phase * 0.45)
            x1, y1 = cx + (r1 - 14) * math.cos(rad), cy + (r1 - 14) * math.sin(rad)
            x2, y2 = cx + r1 * math.cos(rad), cy + r1 * math.sin(rad)
            c.create_line(x1, y1, x2, y2, fill=accent, width=2)

        # Layer 2: Medium counter-rotating telemetry ring
        r2 = int(max_r * 0.82)
        c.create_arc(
            cx - r2, cy - r2, cx + r2, cy + r2,
            start=-self.phase * 0.8, extent=165, style=tk.ARC, outline="#3198DC", width=3
        )
        c.create_oval(cx - (r2 - 10), cy - (r2 - 10), cx + (r2 - 10), cy + (r2 - 10), outline="#264359", width=1, dash=(4, 8))

        # Layer 3: Inner precision reticle (fast CW)
        r3 = int(max_r * 0.66)
        c.create_arc(
            cx - r3, cy - r3, cx + r3, cy + r3,
            start=self.phase * 1.4, extent=120, style=tk.ARC, outline=accent, width=2
        )
        c.create_arc(
            cx - r3, cy - r3, cx + r3, cy + r3,
            start=self.phase * 1.4 + 190, extent=75, style=tk.ARC, outline="#93CCFF", width=1.5
        )

        # Layer 4: Radar sweep wedge
        sweep_r = int(max_r * 0.86)
        sweep_start = self.phase * 2.2
        c.create_arc(
            cx - sweep_r, cy - sweep_r, cx + sweep_r, cy + sweep_r,
            start=sweep_start, extent=42, style=tk.PIESLICE, fill="#092E47", outline=""
        )
        rad_tip = math.radians(sweep_start + 42)
        c.create_line(
            cx, cy,
            cx + sweep_r * math.cos(rad_tip),
            cy - sweep_r * math.sin(rad_tip),
            fill=accent, width=1.5
        )

        # Inner framing ring & horizontal side brackets
        r_inner = int(max_r * 0.54)
        c.create_oval(cx - r_inner, cy - r_inner, cx + r_inner, cy + r_inner, fill="#071322", outline="#3B494C", width=1.5)
        bx = int(max_r * 0.44)
        c.create_line(cx - bx - 12, cy - 28, cx - bx - 22, cy - 28, cx - bx - 22, cy + 28, cx - bx - 12, cy + 28, fill=accent, width=2)
        c.create_line(cx + bx + 12, cy - 28, cx + bx + 22, cy - 28, cx + bx + 22, cy + 28, cx + bx + 12, cy + 28, fill=accent, width=2)

        # Equalizer bars inside lower core
        bar_count = 12
        bar_w = 4
        gap = 5
        total_w = bar_count * (bar_w + gap) - gap
        start_x = cx - total_w / 2
        base_y = cy + int(r_inner * 0.62)
        for i in range(bar_count):
            amp = 4 if self.motion_paused else (3 + 12 * abs(math.sin(math.radians(self.phase * 3.0 + i * 28))))
            x0 = start_x + i * (bar_w + gap)
            b_col = AMBER if (i == 4 or self.hud_mode == "overdrive") else accent
            c.create_rectangle(x0, base_y - amp, x0 + bar_w, base_y, fill=b_col, outline="")

    # ------------------------- TELEMETRY -------------------------

    @staticmethod
    def _wifi_status() -> str:
        if platform.system() != "Windows":
            return "NON-WINDOWS"
        try:
            res = subprocess.run(
                ["netsh", "wlan", "show", "interfaces"],
                capture_output=True, text=True, timeout=2,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            )
            st = re.search(r"^\s*State\s*:\s*(.+)$", res.stdout, re.MULTILINE | re.IGNORECASE)
            ssid = re.search(r"^\s*SSID\s*:\s*(.+)$", res.stdout, re.MULTILINE)
            if st and "connected" in st.group(1).lower():
                return ssid.group(1).strip() if ssid else "ONLINE"
            return "OFFLINE"
        except Exception:
            return "N/A"

    @staticmethod
    def _open_windows() -> list[str]:
        if platform.system() != "Windows":
            return ["Windows only"]
        cmd = (
            "Get-Process | Where-Object {$_.MainWindowTitle -ne ''} "
            "| Select-Object -ExpandProperty ProcessName -Unique"
        )
        try:
            res = subprocess.run(
                ["powershell", "-NoProfile", "-Command", cmd],
                capture_output=True, text=True, timeout=3,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            )
            items = [line.strip() for line in res.stdout.splitlines() if line.strip()]
            return items[:6] if items else ["No active windows"]
        except Exception:
            return ["Unavailable"]

    def schedule_telemetry(self):
        if not self._telemetry_inflight:
            self._telemetry_inflight = True
            scan_wins = self._ticks_since_win_scan >= 4
            self._ticks_since_win_scan = 0 if scan_wins else self._ticks_since_win_scan + 1
            threading.Thread(target=self._telemetry_worker, args=(scan_wins,), daemon=True).start()
        self.after(3000, self.schedule_telemetry)

    def _telemetry_worker(self, scan_wins: bool):
        try:
            cpu = psutil.cpu_percent(interval=None)
            ram = psutil.virtual_memory().percent
            disk = psutil.disk_usage(os.path.abspath(os.sep)).percent
            net = psutil.net_io_counters()
            wifi = self._wifi_status()
            windows = self._open_windows() if scan_wins else None
            payload = {
                "cpu": cpu,
                "ram": ram,
                "disk": disk,
                "net_mb": (net.bytes_sent + net.bytes_recv) / (1024 * 1024),
                "wifi": wifi,
                "windows": windows,
                "ts": datetime.now().strftime("%H:%M:%S"),
            }
            self.after(0, lambda p=payload: self._apply_telemetry(p))
        except Exception as exc:
            self.after(0, lambda e=exc: self.log_action(f"TELEMETRY ERR: {e}"))
        finally:
            self._telemetry_inflight = False

    def _apply_telemetry(self, p: dict):
        self.cpu_lbl.configure(text=f"{p['cpu']:.0f}%")
        self.cpu_bar.set(min(max(p["cpu"] / 100.0, 0.0), 1.0))

        self.ram_lbl.configure(text=f"{p['ram']:.0f}%")
        self.ram_bar.set(min(max(p["ram"] / 100.0, 0.0), 1.0))

        self.disk_lbl.configure(text=f"{p['disk']:.0f}%")
        self.disk_bar.set(min(max(p["disk"] / 100.0, 0.0), 1.0))

        self.net_lbl.configure(text=f"{p['net_mb']:.0f} MB")
        self.wifi_lbl.configure(text=p["wifi"])
        self.footer_net.configure(text=f"NET: {p['wifi']}")
        self.footer_sync.configure(text=f"SYNC {p['ts']}")

        if p["windows"] is not None:
            self.win_box.configure(state="normal")
            self.win_box.delete("1.0", "end")
            for w_name in p["windows"]:
                self.win_box.insert("end", f"▸ {w_name}   [ACTIVE]\n")
            self.win_box.configure(state="disabled")

    # ------------------------- BUILDERS -------------------------

    def _build_topbar(self):
        top = ctk.CTkFrame(self, fg_color=TOPBAR, corner_radius=0, height=48, border_width=1, border_color=BORDER)
        top.grid(row=0, column=0, sticky="ew")
        top.grid_propagate(False)

        left = ctk.CTkFrame(top, fg_color="transparent")
        left.pack(side="left", padx=14)
        ctk.CTkLabel(left, text="J.A.R.V.I.S. TACTICAL HUD", font=("Bahnschrift", 16, "bold"), text_color=CYAN).pack(side="left")
        ctk.CTkLabel(left, text=f" v{APP_VERSION}", font=FONT_MICRO, text_color=MUTED).pack(side="left", padx=(4, 12))
        self.date_label = ctk.CTkLabel(left, text="", font=FONT_MICRO, text_color=MUTED)
        self.date_label.pack(side="left", padx=(0, 10))
        self.clock_label = ctk.CTkLabel(left, text="", font=("Consolas", 12, "bold"), text_color=WHITE)
        self.clock_label.pack(side="left")

        center = ctk.CTkFrame(top, fg_color="transparent")
        center.pack(side="left", padx=20)
        for tab in ["COMMAND CENTER", "AI CORE", "SIGNAL MATRIX", "SETTINGS"]:
            is_sel = tab == self.active_tab
            btn = ctk.CTkButton(
                center,
                text=tab,
                height=28,
                width=124,
                corner_radius=5,
                fg_color=CYAN_DARK if is_sel else PANEL_ALT,
                hover_color=CYAN_MID,
                border_width=1,
                border_color=BORDER_GLOW if is_sel else BORDER,
                text_color=WHITE if is_sel else MUTED,
                font=FONT_MICRO,
                command=lambda t=tab: self.select_tab(t),
            )
            btn.pack(side="left", padx=3)
            self.top_tabs[tab] = btn

        right = ctk.CTkFrame(top, fg_color="transparent")
        right.pack(side="right", padx=14)
        self.top_status_pill = ctk.CTkLabel(right, text="● CORE ONLINE", font=FONT_MICRO, text_color=CYAN)
        self.top_status_pill.pack(side="left", padx=8)

    def _build_hud_columns(self):
        grid = ctk.CTkFrame(self, fg_color=BG, corner_radius=0)
        grid.grid(row=1, column=0, sticky="nsew", padx=8, pady=6)
        grid.grid_columnconfigure(0, weight=24, minsize=270)
        grid.grid_columnconfigure(1, weight=50, minsize=460)
        grid.grid_columnconfigure(2, weight=26, minsize=300)
        grid.grid_rowconfigure(0, weight=1)

        self._build_left_column(grid)
        self._build_center_column(grid)
        self._build_right_column(grid)

    def _build_left_column(self, parent):
        col = ctk.CTkFrame(parent, fg_color="transparent")
        col.grid(row=0, column=0, sticky="nsew", padx=(0, 5))
        col.grid_rowconfigure(2, weight=1)
        col.grid_columnconfigure(0, weight=1)

        sys_card = self._hud_panel(col, "ARC CORE LOAD", "NOMINAL")
        sys_card.grid(row=0, column=0, sticky="ew", pady=(0, 5))
        self.cpu_lbl, self.cpu_bar = self._mini_meter(sys_card, "CPU Output")
        self.ram_lbl, self.ram_bar = self._mini_meter(sys_card, "Memory Load")
        self.disk_lbl, self.disk_bar = self._mini_meter(sys_card, "Storage Load")

        net_row = ctk.CTkFrame(sys_card, fg_color="transparent")
        net_row.pack(fill="x", padx=10, pady=(3, 7))
        ctk.CTkLabel(net_row, text="Network I/O", font=FONT_MICRO, text_color=MUTED).pack(side="left")
        self.net_lbl = ctk.CTkLabel(net_row, text="-- MB", font=FONT_MICRO, text_color=CYAN)
        self.net_lbl.pack(side="right")

        conn_card = self._hud_panel(col, "SIGNAL MATRIX", "ENCRYPTED", CYAN)
        conn_card.grid(row=1, column=0, sticky="ew", pady=(0, 5))
        row_w = ctk.CTkFrame(conn_card, fg_color="transparent")
        row_w.pack(fill="x", padx=10, pady=(2, 7))
        ctk.CTkLabel(row_w, text="Wi-Fi Uplink", font=FONT_MICRO, text_color=WHITE).pack(side="left")
        self.wifi_lbl = ctk.CTkLabel(row_w, text="CHECKING", font=FONT_MICRO, text_color=GREEN)
        self.wifi_lbl.pack(side="right")

        win_card = self._hud_panel(col, "ACTIVE WINDOWS", "SCAN")
        win_card.grid(row=2, column=0, sticky="nsew")
        self.win_box = ctk.CTkTextbox(
            win_card, fg_color=BG, text_color=WHITE, font=FONT_MICRO, corner_radius=5, wrap="word"
        )
        self.win_box.pack(fill="both", expand=True, padx=7, pady=(2, 7))
        self.win_box.insert("end", "Scanning windows...\n")
        self.win_box.configure(state="disabled")

    def _build_center_column(self, parent):
        col = ctk.CTkFrame(parent, fg_color="transparent")
        col.grid(row=0, column=1, sticky="nsew", padx=5)
        col.grid_rowconfigure(0, weight=1)
        col.grid_rowconfigure(1, weight=0)
        col.grid_columnconfigure(0, weight=1)

        core_panel = self._hud_panel(col, "ORBITAL TELEMETRY // HOLOGRAPHIC CORE", "LIVE", CYAN)
        core_panel.grid(row=0, column=0, sticky="nsew", pady=(0, 5))

        top_info = ctk.CTkFrame(core_panel, fg_color="transparent")
        top_info.pack(fill="x", padx=10, pady=(1, 2))
        self.tab_subtitle = ctk.CTkLabel(
            top_info, text="COMMAND CENTER // TACTICAL TELEMETRY", font=FONT_MICRO, text_color=MUTED
        )
        self.tab_subtitle.pack(side="left")
        self.core_status_label = ctk.CTkLabel(top_info, text="CORE ONLINE", font=FONT_MICRO, text_color=CYAN)
        self.core_status_label.pack(side="right")

        # Canvas + centered J.A.R.V.I.S. wordmark overlay
        stage = ctk.CTkFrame(core_panel, fg_color=BG, corner_radius=5)
        stage.pack(fill="both", expand=True, padx=7, pady=(2, 7))
        stage.grid_rowconfigure(0, weight=1)
        stage.grid_columnconfigure(0, weight=1)

        self.core_canvas = tk.Canvas(stage, bg=BG, highlightthickness=0, bd=0)
        self.core_canvas.grid(row=0, column=0, sticky="nsew")

        overlay = ctk.CTkFrame(stage, fg_color="transparent")
        overlay.grid(row=0, column=0)
        self.wordmark_label = ctk.CTkLabel(
            overlay, text="J.A.R.V.I.S.", font=("Bahnschrift", 28, "bold"), text_color=CYAN
        )
        self.wordmark_label.pack()
        self.subtitle_label = ctk.CTkLabel(
            overlay, text="NEURAL SYNC // 99.8%", font=FONT_MICRO, text_color=MUTED
        )
        self.subtitle_label.pack()

        # Mode & Motion Controls Strip
        ctrl_panel = ctk.CTkFrame(col, fg_color=PANEL, corner_radius=6, border_width=1, border_color=BORDER, height=44)
        ctrl_panel.grid(row=1, column=0, sticky="ew")
        ctrl_panel.grid_propagate(False)

        inner = ctk.CTkFrame(ctrl_panel, fg_color="transparent")
        inner.pack(expand=True)

        for mode_id, label in [("standby", "STANDBY"), ("scan", "ACTIVE SCAN"), ("overdrive", "OVERDRIVE")]:
            btn = ctk.CTkButton(
                inner,
                text=label,
                height=28,
                width=112,
                corner_radius=5,
                fg_color=PANEL_HIGH,
                hover_color=CYAN_DARK,
                border_width=1,
                border_color=BORDER,
                text_color=CYAN,
                font=FONT_MICRO,
                command=lambda m=mode_id: self.set_mode(m),
            )
            btn.pack(side="left", padx=4)
            self.mode_buttons[mode_id] = btn

        self.motion_btn = ctk.CTkButton(
            inner,
            text="⏸  PAUSE MOTION",
            height=28,
            width=132,
            corner_radius=5,
            fg_color=PANEL_ALT,
            hover_color=PANEL_HIGH,
            border_width=1,
            border_color=BORDER,
            text_color=CYAN,
            font=FONT_MICRO,
            command=self.toggle_motion,
        )
        self.motion_btn.pack(side="left", padx=4)

    def _build_right_column(self, parent):
        col = ctk.CTkFrame(parent, fg_color="transparent")
        col.grid(row=0, column=2, sticky="nsew", padx=(5, 0))
        col.grid_rowconfigure(0, weight=1)
        col.grid_rowconfigure(1, weight=0)
        col.grid_rowconfigure(2, weight=0)
        col.grid_columnconfigure(0, weight=1)

        feed_card = self._hud_panel(col, "TACTICAL LOG", "LIVE", GREEN)
        feed_card.grid(row=0, column=0, sticky="nsew", pady=(0, 5))
        self.feed_box = ctk.CTkTextbox(
            feed_card, fg_color=BG, text_color=GREEN, font=FONT_MICRO, corner_radius=5, wrap="word"
        )
        self.feed_box.pack(fill="both", expand=True, padx=7, pady=(2, 7))
        self.feed_box.configure(state="disabled")

        qa_card = self._hud_panel(col, "QUICK ACTIONS", "DESKTOP")
        qa_card.grid(row=1, column=0, sticky="ew", pady=(0, 5))
        qa_grid = ctk.CTkFrame(qa_card, fg_color="transparent")
        qa_grid.pack(fill="x", padx=7, pady=(2, 7))
        qa_grid.grid_columnconfigure((0, 1), weight=1)

        actions = [
            ("Notepad", open_notepad),
            ("Calculator", open_calculator),
            ("Downloads", open_downloads),
            ("Explorer", open_file_explorer),
            ("Settings", open_windows_settings),
        ]
        for idx, (label, fn) in enumerate(actions):
            r, c_idx = divmod(idx, 2)
            ctk.CTkButton(
                qa_grid,
                text=f"⌘   {label}",
                height=34,
                corner_radius=5,
                fg_color=PANEL_ALT,
                hover_color=CYAN_DARK,
                border_width=1,
                border_color=BORDER,
                text_color=WHITE,
                font=("Segoe UI Symbol", 13, "bold"),
                command=lambda l=label, f=fn: self.run_quick_action(l, f),
            ).grid(row=r, column=c_idx, sticky="ew", padx=2, pady=2)

        em_card = ctk.CTkFrame(col, fg_color="#17070D", corner_radius=6, border_width=1, border_color=RED)
        em_card.grid(row=2, column=0, sticky="ew")
        ctk.CTkButton(
            em_card,
            text="EMERGENCY STOP",
            height=28,
            corner_radius=5,
            fg_color=RED_DARK,
            hover_color="#781429",
            border_width=1,
            border_color=RED,
            text_color=WHITE,
            font=FONT_MICRO,
            command=self.emergency_stop,
        ).pack(fill="x", padx=8, pady=6)

    def _build_bottom_bar(self):
        bottom = ctk.CTkFrame(self, fg_color=TOPBAR, corner_radius=0, height=54, border_width=1, border_color=BORDER)
        bottom.grid(row=2, column=0, sticky="ew")
        bottom.grid_propagate(False)
        bottom.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(bottom, text="LAT 34.0259° N // LON 118.7798° W", font=FONT_MICRO, text_color=MUTED).grid(
            row=0, column=0, padx=(12, 8), pady=8
        )

        self.command_entry = ctk.CTkEntry(
            bottom,
            height=34,
            placeholder_text="Talk to JARVIS — type a command (e.g. Open WhatsApp, launch Notepad, or ask anything)...",
            font=FONT_BODY,
            fg_color=BG,
            border_color=CYAN_MID,
            corner_radius=6,
        )
        self.command_entry.grid(row=0, column=1, sticky="ew", padx=6, pady=8)
        self.command_entry.bind("<Return>", lambda _e: self.execute_command())

        ctk.CTkButton(
            bottom,
            text="EXECUTE  ↗",
            height=34,
            width=110,
            fg_color=CYAN_MID,
            hover_color=CYAN_DARK,
            text_color=WHITE,
            font=FONT_MICRO,
            corner_radius=6,
            command=self.execute_command,
        ).grid(row=0, column=2, padx=(4, 10), pady=8)

        status_col = ctk.CTkFrame(bottom, fg_color="transparent")
        status_col.grid(row=0, column=3, padx=(0, 12), pady=6, sticky="e")
        self.footer_net = ctk.CTkLabel(status_col, text="NET: --", font=FONT_MICRO, text_color=CYAN)
        self.footer_net.pack(anchor="e")
        self.footer_sync = ctk.CTkLabel(status_col, text="SYNC --:--:--", font=FONT_MICRO, text_color=MUTED)
        self.footer_sync.pack(anchor="e")

    @staticmethod
    def _mini_meter(parent, label: str):
        wrap = ctk.CTkFrame(parent, fg_color="transparent")
        wrap.pack(fill="x", padx=9, pady=2)
        top = ctk.CTkFrame(wrap, fg_color="transparent")
        top.pack(fill="x")
        ctk.CTkLabel(top, text=label, font=FONT_MICRO, text_color=MUTED).pack(side="left")
        val = ctk.CTkLabel(top, text="--%", font=FONT_MICRO, text_color=CYAN)
        val.pack(side="right")
        bar = ctk.CTkProgressBar(wrap, height=5, corner_radius=3, fg_color=BG, progress_color=CYAN)
        bar.pack(fill="x", pady=(2, 2))
        bar.set(0)
        return val, bar


if __name__ == "__main__":
    app = JarvisTacticalHUD()
    app.mainloop()