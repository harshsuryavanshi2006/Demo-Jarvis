
import customtkinter as ctk
import tkinter as tk
import math
from datetime import datetime


import threading
from command_engine import interpret_command
from app_control import launch_any_app

from app_control import (
    open_notepad,
    open_calculator,
    open_file_explorer,
    open_downloads,
    open_windows_settings
)

# PROFESSIONAL JARVIS TYPOGRAPHY

FONT_TITLE = ("Bahnschrift", 30, "bold")
FONT_HEADING = ("Bahnschrift", 19, "bold")
FONT_BODY = ("Segoe UI", 13)
FONT_BUTTON = ("Segoe UI Semibold", 12)
FONT_SMALL = ("Segoe UI", 10)
FONT_TECH = ("Consolas", 10)

# ---------------- COLORS ----------------

BG = "#070D18"
PANEL = "#0D1929"
CARD = "#12243A"
CYAN = "#35DFFF"
GREEN = "#00E6A0"
WHITE = "#EAF6FF"
MUTED = "#8BA6BC"
BORDER = "#1B4560"

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

# ---------------- MAIN WINDOW ----------------

root = ctk.CTk()
root.title("J.A.R.V.I.S - Desktop Intelligence")
root.geometry("1250x780")
root.minsize(1050, 680)
root.configure(fg_color=BG)

root.grid_columnconfigure(1, weight=1)
root.grid_rowconfigure(0, weight=1)

# ---------------- FUNCTIONS ----------------

def log_action(message):
    activity.configure(state="normal")

    time_now = datetime.now().strftime("%H:%M:%S")
    activity.insert("end", f"[{time_now}]  {message}\n")

    activity.see("end")
    activity.configure(state="disabled")


def run_action(function):
    try:
        result = function()
        log_action(result)
        status_label.configure(
            text="SYSTEM READY",
            text_color=GREEN
        )
    except Exception as e:
        log_action(f"ERROR: {e}")
        status_label.configure(
            text="ACTION FAILED",
            text_color="#FF6464"
        )


def create_side_button(parent, name, function):
    button = ctk.CTkButton(
        parent,
        text=name,
        height=45,
        corner_radius=10,
        fg_color="transparent",
        hover_color=CARD,
        text_color=WHITE,
        anchor="w",
        font=("Arial", 13, "bold"),
        command=lambda: run_action(function)
    )
    button.pack(fill="x", padx=15, pady=5)




def finish_ai_command(result):

    action = result.get("action")
    message = result.get("message", "")

    if action == "error":
        log_action(f"AI ERROR: {message}")
        status_label.configure(
            text="● COMMAND FAILED",
            text_color="#FF6464"
        )
        return

    if action == "launch_app":

        app_name = result.get("target_app", "")

        log_action(f"APPLICATION REQUESTED: {app_name}")

        launch_result = launch_any_app(app_name)

        log_action(launch_result)

        if launch_result.startswith("Launching"):
            status_label.configure(
                text="● APPLICATION LAUNCHING",
                text_color=GREEN
            )
        else:
            status_label.configure(
                text="● APPLICATION NOT FOUND",
                text_color="#FFB454"
            )

    elif action == "chat":

        log_action(f"JARVIS: {message}")

        status_label.configure(
            text="● JARVIS ONLINE",
            text_color=GREEN
        )


def execute_command():

    command = command_entry.get().strip()

    if not command:
        return

    command_entry.delete(0, "end")

    log_action(f"COMMAND RECEIVED: {command}")

    status_label.configure(
        text="● JARVIS THINKING...",
        text_color=CYAN
    )

    def ai_worker():

        result = interpret_command(command)

        root.after(
            0,
            lambda: finish_ai_command(result)
        )

    threading.Thread(
        target=ai_worker,
        daemon=True
    ).start()

def update_clock():
    now = datetime.now().strftime("%H:%M:%S")
    clock_label.configure(text=now)
    root.after(1000, update_clock)


# ---------------- SIDEBAR ----------------

sidebar = ctk.CTkFrame(
    root,
    width=235,
    corner_radius=0,
    fg_color=PANEL
)
sidebar.grid(row=0, column=0, sticky="nsew")
sidebar.grid_propagate(False)

ctk.CTkLabel(
    sidebar,
    text="J.A.R.V.I.S",
    font=("Arial", 29, "bold"),
    text_color=CYAN
).pack(pady=(35, 5))

ctk.CTkLabel(
    sidebar,
    text="DESKTOP INTELLIGENCE",
    font=("Arial", 10, "bold"),
    text_color=MUTED
).pack(pady=(0, 35))

ctk.CTkLabel(
    sidebar,
    text="APPLICATIONS",
    text_color=CYAN,
    font=("Arial", 12, "bold")
).pack(anchor="w", padx=20, pady=(10, 10))

create_side_button(sidebar, "▣  Notepad", open_notepad)
create_side_button(sidebar, "▣  Calculator", open_calculator)
create_side_button(sidebar, "▣  File Explorer", open_file_explorer)

ctk.CTkLabel(
    sidebar,
    text="SYSTEM CONTROL",
    text_color=CYAN,
    font=("Arial", 12, "bold")
).pack(anchor="w", padx=20, pady=(30, 10))

create_side_button(sidebar, "▣  Downloads", open_downloads)
create_side_button(sidebar, "⚙  Windows Settings", open_windows_settings)

ctk.CTkLabel(
    sidebar,
    text="JARVIS CORE  |  V4.0",
    text_color=MUTED,
    font=("Arial", 10)
).pack(side="bottom", pady=25)


# ---------------- MAIN DASHBOARD ----------------

main = ctk.CTkFrame(root, fg_color=BG, corner_radius=0)
main.grid(row=0, column=1, sticky="nsew", padx=25, pady=20)

main.grid_columnconfigure(0, weight=1)
main.grid_columnconfigure(1, weight=1)
main.grid_rowconfigure(2, weight=1)

# HEADER

header = ctk.CTkFrame(main, fg_color="transparent")
header.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 25))

ctk.CTkLabel(
    header,
    text="COMMAND CENTER",
    font=("Arial", 23, "bold"),
    text_color=WHITE
).pack(side="left")

clock_label = ctk.CTkLabel(
    header,
    text="",
    font=("Consolas", 17, "bold"),
    text_color=CYAN
)
clock_label.pack(side="right", padx=15)

update_clock()

# STATUS CARD

status_card = ctk.CTkFrame(
    main,
    fg_color=CARD,
    corner_radius=18,
    height=155
)
status_card.grid(
    row=1,
    column=0,
    columnspan=2,
    sticky="ew",
    pady=(0, 20)
)

ctk.CTkLabel(
    status_card,
    text="ARTIFICIAL INTELLIGENCE SYSTEM",
    font=("Arial", 12, "bold"),
    text_color=MUTED
).pack(anchor="w", padx=25, pady=(20, 5))

ctk.CTkLabel(
    status_card,
    text="J.A.R.V.I.S",
    font=("Arial", 32, "bold"),
    text_color=CYAN
).pack(anchor="w", padx=25)

status_label = ctk.CTkLabel(
    status_card,
    text="● SYSTEM READY",
    font=("Arial", 13, "bold"),
    text_color=GREEN
)
status_label.pack(anchor="w", padx=25, pady=(5, 15))



# ---------------- JARVIS HOLOGRAPHIC CORE ----------------

orb_canvas = tk.Canvas(
    status_card,
    width=230,
    height=150,
    bg=CARD,
    highlightthickness=0
)

orb_canvas.place(
    relx=1.0,
    rely=0.5,
    anchor="e",
    x=-15
)

orb_phase = 0



def animate_orb():
    global orb_phase

    orb_canvas.delete("all")

    cx = 115
    cy = 68

    pulse = math.sin(math.radians(orb_phase * 2))
    radius = 31 + pulse * 4

    # Background particles
    for i in range(16):
        x = (i * 37 + orb_phase * (i % 2 + 1)) % 230
        y = (i * 23) % 145

        orb_canvas.create_oval(
            x, y, x+2, y+2,
            fill="#087D9C",
            outline=""
        )

    # Outer orbit
    orb_canvas.create_oval(
        cx-88, cy-28,
        cx+88, cy+28,
        outline="#075477",
        width=2
    )

    # Rotating holographic rings
    orb_canvas.create_arc(
        cx-78, cy-48,
        cx+78, cy+48,
        start=orb_phase,
        extent=180,
        style=tk.ARC,
        outline="#00D9FF",
        width=3
    )

    orb_canvas.create_arc(
        cx-68, cy-55,
        cx+68, cy+55,
        start=-orb_phase,
        extent=160,
        style=tk.ARC,
        outline="#087D9C",
        width=2
    )

    # Sphere glow layers
    for i in range(5, 0, -1):
        r = radius + i * 5

        orb_canvas.create_oval(
            cx-r, cy-r,
            cx+r, cy+r,
            fill="",
            outline="#075477",
            width=2
        )

    # 3D-style shaded sphere
    orb_canvas.create_oval(
        cx-radius, cy-radius,
        cx+radius, cy+radius,
        fill="#06334B",
        outline="#00D9FF",
        width=3
    )

    orb_canvas.create_oval(
        cx-21, cy-21,
        cx+21, cy+21,
        fill="#087D9C",
        outline="#5CEBFF",
        width=2
    )

    # Inner energy core
    orb_canvas.create_oval(
        cx-8, cy-8,
        cx+8, cy+8,
        fill="#DDFBFF",
        outline="white"
    )

    # Orbiting energy particles
    for angle in [
        orb_phase,
        orb_phase + 120,
        orb_phase + 240
    ]:
        rad = math.radians(angle)

        x = cx + 87 * math.cos(rad)
        y = cy + 29 * math.sin(rad)

        orb_canvas.create_oval(
            x-3, y-3,
            x+3, y+3,
            fill="#00EFFF",
            outline=""
        )

    # Holographic label
    orb_canvas.create_text(
        cx, 137,
        text="J.A.R.V.I.S CORE",
        fill="#00D9FF",
        font=("Arial", 9, "bold")
    )

    orb_phase = (orb_phase + 5) % 360

    root.after(40, animate_orb)

animate_orb()


# LEFT CONTENT

left_content = ctk.CTkFrame(main, fg_color="transparent")
left_content.grid(row=2, column=0, sticky="nsew", padx=(0, 10))

left_content.grid_columnconfigure(0, weight=1)
left_content.grid_rowconfigure(2, weight=1)

# COMMAND BAR

ctk.CTkLabel(
    left_content,
    text="COMMAND INPUT",
    font=("Arial", 14, "bold"),
    text_color=CYAN
).grid(row=0, column=0, sticky="w", pady=(0, 10))

command_entry = ctk.CTkEntry(
    left_content,
    height=48,
    placeholder_text="Type a command... e.g. Open Notepad",
    font=("Arial", 13),
    fg_color=PANEL,
    border_color=CYAN,
    corner_radius=12
)
command_entry.grid(row=1, column=0, sticky="ew")

command_entry.bind(
    "<Return>",
    lambda event: execute_command()
)

ctk.CTkButton(
    left_content,
    text="EXECUTE COMMAND",
    height=40,
    fg_color="#087D9C",
    hover_color="#09617A",
    command=execute_command
).grid(row=1, column=1, padx=(8, 0))


# ACTIVITY LOG

log_card = ctk.CTkFrame(
    left_content,
    fg_color=PANEL,
    corner_radius=15
)
log_card.grid(row=2, column=0, columnspan=2,
              sticky="nsew", pady=(25, 0))

ctk.CTkLabel(
    log_card,
    text="LIVE ACTIVITY LOG",
    font=("Arial", 14, "bold"),
    text_color=CYAN
).pack(anchor="w", padx=18, pady=15)

activity = ctk.CTkTextbox(
    log_card,
    fg_color="#0B1422",
    text_color=GREEN,
    font=("Consolas", 12),
    corner_radius=10
)
activity.pack(fill="both", expand=True, padx=15, pady=(0, 15))
activity.configure(state="disabled")


# RIGHT CONTENT

right_content = ctk.CTkFrame(main, fg_color="transparent")
right_content.grid(row=2, column=1, sticky="nsew", padx=(10, 0))

ctk.CTkLabel(
    right_content,
    text="QUICK ACTIONS",
    font=("Arial", 14, "bold"),
    text_color=CYAN
).pack(anchor="w", pady=(0, 10))

quick_actions = [
    ("OPEN NOTEPAD", open_notepad),
    ("OPEN CALCULATOR", open_calculator),
    ("OPEN DOWNLOADS", open_downloads),
    ("WINDOWS SETTINGS", open_windows_settings),
    ("FILE EXPLORER", open_file_explorer)
]

for name, function in quick_actions:
    ctk.CTkButton(
        right_content,
        text=name,
        height=48,
        corner_radius=10,
        fg_color=CARD,
        hover_color="#087D9C",
        text_color=WHITE,
        font=("Arial", 12, "bold"),
        command=lambda f=function: run_action(f)
    ).pack(fill="x", pady=7)


# INITIAL LOGS

log_action("JARVIS V4 interface initialized.")
log_action("Desktop control module connected.")
log_action("Waiting for commands...")


# ---------------- START ----------------

root.mainloop()
