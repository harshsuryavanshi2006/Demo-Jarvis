
import customtkinter as ctk
import tkinter as tk
import math
import time
import psutil
import platform
import threading
from datetime import datetime

from command_engine import interpret_command
from app_control import launch_any_app

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

BG = "#061321"
PANEL = "#0A1D2D"
PANEL2 = "#0D2639"
BORDER = "#17445B"
CYAN = "#20DDF5"
TEXT = "#D8F5FF"
MUTED = "#79A8BC"
GREEN = "#23E6A5"
PURPLE = "#A77BFF"


class JarvisDashboard(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.title("JARVIS — Command Center")
        self.geometry("1450x850")
        self.minsize(1100, 700)
        self.configure(fg_color=BG)

        self.grid_columnconfigure(0, weight=0, minsize=190)
        self.grid_columnconfigure(1, weight=1)
        self.grid_columnconfigure(2, weight=0, minsize=285)
        self.grid_rowconfigure(0, weight=1)

        self.build_sidebar()
        self.build_center()
        self.build_right_panel()
        self.build_bottom_bar()

        self.animate_orb()
        self.update_system()
        self.update_clock()

    def panel(self, parent, title):
        box = ctk.CTkFrame(
            parent,
            fg_color=PANEL,
            border_color=BORDER,
            border_width=1,
            corner_radius=10
        )
        heading = ctk.CTkLabel(
            box, text=title.upper(),
            text_color=CYAN,
            font=("Segoe UI", 11, "bold")
        )
        heading.pack(anchor="w", padx=12, pady=(10, 5))
        return box

    def label(self, parent, text, size=12, color=TEXT, bold=False):
        return ctk.CTkLabel(
            parent,
            text=text,
            text_color=color,
            font=("Segoe UI", size, "bold" if bold else "normal")
        )

    def build_sidebar(self):
        self.sidebar = ctk.CTkFrame(
            self, width=190, fg_color="#071827",
            corner_radius=0
        )
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_propagate(False)

        self.label(
            self.sidebar, "◉  J A R V I S",
            22, CYAN, True
        ).pack(pady=(25, 2))

        self.label(
            self.sidebar, "C O M M A N D   C E N T E R",
            8, MUTED
        ).pack(pady=(0, 25))

        pages = [
            "⌂   Command Center",
            "◉   AI Core",
            "♙   Agents",
            "☷   Tasks",
            "▦   Calendar",
            "▤   Memory",
            "▱   Conversations",
            "◇   Knowledge Base",
            "⚙   Tools & Skills",
            "⇄   Workflows"
        ]

        for page in pages:
            ctk.CTkButton(
                self.sidebar,
                text=page,
                anchor="w",
                height=36,
                fg_color="transparent",
                hover_color=PANEL2,
                text_color=TEXT,
                corner_radius=6,
                command=lambda p=page: self.show_page(p)
            ).pack(fill="x", padx=10, pady=2)

        ctk.CTkFrame(
            self.sidebar, height=2, fg_color=BORDER
        ).pack(fill="x", padx=12, pady=15)

        self.label(
            self.sidebar, "VOICE STATUS", 10, CYAN, True
        ).pack(anchor="w", padx=14)

        self.label(
            self.sidebar, "  ●  Voice module not connected",
            10, MUTED
        ).pack(anchor="w", padx=12, pady=10)

        ctk.CTkButton(
            self.sidebar,
            text="⚡  Focus Mode",
            fg_color=PANEL2,
            hover_color=BORDER,
            command=lambda: self.log("Focus mode is not connected yet.")
        ).pack(side="bottom", fill="x", padx=12, pady=18)

    def build_center(self):
        self.center = ctk.CTkFrame(self, fg_color=BG, corner_radius=0)
        self.center.grid(row=0, column=1, sticky="nsew", padx=8)
        self.center.grid_columnconfigure((0, 1), weight=1)
        self.center.grid_rowconfigure(1, weight=1)

        top = ctk.CTkFrame(self.center, fg_color=BG)
        top.grid(row=0, column=0, columnspan=2, sticky="ew", pady=8)

        self.status_label = self.label(
            top, "● SYSTEM STATUS  OPTIMAL", 11, GREEN, True
        )
        self.status_label.pack(side="left", padx=10)

        self.clock_label = self.label(top, "", 16, CYAN, True)
        self.clock_label.pack(side="right", padx=12)

        # Main holographic core
        hero = self.panel(self.center, "JARVIS AI Core")
        hero.grid(row=1, column=0, columnspan=2,
                  sticky="nsew", padx=3, pady=5)

        self.orb = tk.Canvas(
            hero, height=290,
            bg=PANEL, highlightthickness=0
        )
        self.orb.pack(fill="both", expand=True, padx=8, pady=5)

        self.orb.bind("<Configure>", lambda e: self.draw_orb())

        self.label(
            hero, "J A R V I S", 25, CYAN, True
        ).pack(pady=(0, 2))

        self.label(
            hero, "A I   C O R E     •     READY",
            10, MUTED
        ).pack(pady=(0, 12))

        # Command input
        command_panel = self.panel(self.center, "Talk to JARVIS")
        command_panel.grid(row=2, column=0, columnspan=2,
                           sticky="ew", padx=3, pady=5)

        self.command_entry = ctk.CTkEntry(
            command_panel,
            placeholder_text="Enter a command... e.g. Open Google",
            height=42,
            fg_color="#071827",
            border_color=BORDER
        )
        self.command_entry.pack(
            side="left", fill="x", expand=True,
            padx=12, pady=12
        )
        self.command_entry.bind("<Return>", lambda e: self.execute())

        ctk.CTkButton(
            command_panel,
            text="EXECUTE",
            width=110,
            height=42,
            fg_color="#087F9B",
            hover_color="#0AAACB",
            command=self.execute
        ).pack(side="right", padx=12, pady=12)

        # Activity log
        activity = self.panel(self.center, "Activity Stream")
        activity.grid(row=3, column=0, columnspan=2,
                      sticky="ew", padx=3, pady=5)

        self.activity_text = ctk.CTkTextbox(
            activity, height=95,
            fg_color="#071827",
            text_color=TEXT,
            font=("Consolas", 11)
        )
        self.activity_text.pack(fill="x", padx=10, pady=8)
        self.log("JARVIS Command Center initialized.")

    def draw_orb(self):
        self.orb.delete("all")
        w = self.orb.winfo_width()
        h = self.orb.winfo_height()
        cx, cy = w / 2, h / 2
        r = min(w, h) * 0.31

        # Orb rings
        for i in range(5):
            radius = r + i * 10
            self.orb.create_oval(
                cx-radius, cy-radius,
                cx+radius, cy+radius,
                outline="#12516B", width=1
            )

        # Orb mesh
        for i in range(24):
            angle = i * math.pi / 12
            x = cx + math.cos(angle) * r
            y = cy + math.sin(angle) * r
            self.orb.create_line(
                cx, cy, x, y,
                fill="#12516B"
            )
            self.orb.create_oval(
                x-2, y-2, x+2, y+2,
                fill=CYAN, outline=""
            )

        self.orb.create_oval(
            cx-r*0.75, cy-r*0.75,
            cx+r*0.75, cy+r*0.75,
            outline=CYAN, width=2
        )

        self.orb.create_text(
            cx, cy,
            text="◉",
            fill=CYAN,
            font=("Segoe UI", 65)
        )

    def animate_orb(self):
        self.draw_orb()
        self.after(100, self.animate_orb)

    def build_right_panel(self):
        self.right = ctk.CTkFrame(
            self, width=285, fg_color=BG,
            corner_radius=0
        )
        self.right.grid(row=0, column=2, sticky="nsew")
        self.right.grid_propagate(False)

        feed = self.panel(self.right, "Live Intelligence Feed")
        feed.pack(fill="x", padx=5, pady=5)

        self.feed_label = self.label(
            feed, "● LIVE\n\nSystem initialized\n\n"
                  "Waiting for commands...\n\n"
                  "Other integrations not connected",
            11, TEXT
        )
        self.feed_label.pack(anchor="w", padx=12, pady=10)

        timeline = self.panel(self.right, "Mission Timeline")
        timeline.pack(fill="x", padx=5, pady=5)

        self.label(
            timeline,
            "TODAY\n\n"
            "09:30  Daily Standup\n"
            "12:00  Pending task\n"
            "14:00  Project work\n\n"
            "Task integration not connected",
            11, TEXT
        ).pack(anchor="w", padx=12, pady=10)

        quick = self.panel(self.right, "Quick Commands")
        quick.pack(fill="x", padx=5, pady=5)

        quick_commands = [
            ("Open Notepad", "open notepad"),
            ("Open Calculator", "open calculator"),
            ("Open Google", "open Google"),
            ("Open WhatsApp", "open WhatsApp"),
            ("Open File Explorer", "open file explorer")
        ]

        for title, command in quick_commands:
            ctk.CTkButton(
                quick,
                text=title,
                anchor="w",
                height=32,
                fg_color=PANEL2,
                hover_color=BORDER,
                command=lambda c=command: self.run_command(c)
            ).pack(fill="x", padx=10, pady=3)

        monitor = self.panel(self.right, "System Monitor")
        monitor.pack(fill="x", padx=5, pady=5)

        self.cpu_label = self.label(monitor, "CPU: --", 12)
        self.cpu_label.pack(anchor="w", padx=12, pady=4)

        self.ram_label = self.label(monitor, "RAM: --", 12)
        self.ram_label.pack(anchor="w", padx=12, pady=4)

        self.disk_label = self.label(monitor, "Disk: --", 12)
        self.disk_label.pack(anchor="w", padx=12, pady=4)

        self.label(
            monitor,
            platform.system() + " " + platform.release(),
            10, MUTED
        ).pack(anchor="w", padx=12, pady=8)

    def build_bottom_bar(self):
        bottom = ctk.CTkFrame(
            self, height=48,
            fg_color="#071827",
            corner_radius=8
        )
        bottom.grid(
            row=1, column=0, columnspan=3,
            sticky="ew", padx=10, pady=8
        )

        self.label(
            bottom,
            "LOCATION: NOT CONNECTED     •     "
            "WEATHER: NOT CONNECTED     •     "
            "NETWORK: CHECKING",
            10, MUTED
        ).pack(side="left", padx=15, pady=12)

        self.label(
            bottom, "JARVIS SYSTEM ONLINE",
            11, CYAN, True
        ).pack(side="right", padx=15)

    def log(self, message):
        if hasattr(self, "activity_text"):
            stamp = datetime.now().strftime("%H:%M:%S")
            self.activity_text.insert(
                "end", f"[{stamp}]  {message}\n"
            )
            self.activity_text.see("end")

    def show_page(self, page):
        self.log(page + " selected.")
        self.feed_label.configure(
            text=f"{page}\n\nThis module is a UI placeholder.\n"
                 "Its functionality has not been connected yet."
        )

    def execute(self):
        command = self.command_entry.get().strip()
        if command:
            self.command_entry.delete(0, "end")
            self.run_command(command)

    def run_command(self, command):
        self.log("Command received: " + command)
        self.feed_label.configure(
            text="● PROCESSING\n\n" + command
        )

        def worker():
            try:
                result = interpret_command(command)
                self.after(0, lambda: self.handle_result(result))
            except Exception as error:
                self.after(
                    0,
                    lambda: self.log("Command error: " + str(error))
                )

        threading.Thread(target=worker, daemon=True).start()

    def handle_result(self, result):
        action = result.get("action")
        message = result.get("message", "")

        if action == "launch_app":
            app_name = result.get("target_app", "")
            self.log("Launching: " + app_name)

            def launch_worker():
                try:
                    launch_result = launch_any_app(app_name)
                    self.after(
                        0,
                        lambda: self.log(str(launch_result))
                    )
                except Exception as error:
                    self.after(
                        0,
                        lambda: self.log("Launch error: " + str(error))
                    )

            threading.Thread(
                target=launch_worker, daemon=True
            ).start()

        elif action == "chat":
            self.log("JARVIS: " + message)

        elif action == "error":
            self.log("JARVIS: " + message)

        else:
            self.log("Result: " + str(result))

        self.feed_label.configure(
            text="● LIVE\n\n" + str(message or action)
        )

    def update_system(self):
        try:
            cpu = psutil.cpu_percent()
            ram = psutil.virtual_memory().percent
            disk = psutil.disk_usage("/").percent

            self.cpu_label.configure(text=f"CPU: {cpu}%")
            self.ram_label.configure(text=f"RAM: {ram}%")
            self.disk_label.configure(text=f"Disk: {disk}%")
        except Exception:
            pass

        self.after(2000, self.update_system)

    def update_clock(self):
        self.clock_label.configure(
            text=datetime.now().strftime("%A, %d %B %Y   %I:%M:%S %p")
        )
        self.after(1000, self.update_clock)


if __name__ == "__main__":
    app = JarvisDashboard()
    app.mainloop()
