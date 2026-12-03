
import sys
import math
import platform
from pathlib import Path
from datetime import datetime

import psutil
from PySide6.QtCore import Qt, QTimer, QThread, Signal
from PySide6.QtGui import QPainter, QColor, QPen, QRadialGradient, QFont
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QFrame, QLabel,
    QPushButton, QLineEdit, QVBoxLayout, QHBoxLayout,
    QGridLayout, QProgressBar
)

# Allow this file to import your existing root project modules.
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

try:
    from command_engine import interpret_command
    from app_control import launch_any_app
    BACKEND_READY = True
except ImportError as error:
    print("Backend import issue:", error)
    BACKEND_READY = False


BG = "#061321"
PANEL = "#0A1D2D"
PANEL_LIGHT = "#0D2639"
BORDER = "#17445B"
CYAN = "#20DDF5"
TEXT = "#D8F5FF"
MUTED = "#79A8BC"
GREEN = "#23E6A5"
PURPLE = "#A77BFF"


class CommandWorker(QThread):
    completed = Signal(dict)
    failed = Signal(str)

    def __init__(self, command):
        super().__init__()
        self.command = command

    def run(self):
        try:
            if not BACKEND_READY:
                raise RuntimeError("Existing backend modules could not be imported.")

            result = interpret_command(self.command)

            if result.get("action") == "launch_app":
                app_name = result.get("target_app", "")
                launch_result = launch_any_app(app_name)
                result["launch_result"] = str(launch_result)

            self.completed.emit(result)

        except Exception as error:
            self.failed.emit(str(error))


class HolographicCore(QWidget):
    """Animated holographic-style core, drawn with Qt."""

    def __init__(self):
        super().__init__()
        self.angle = 0
        self.setMinimumHeight(210)

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.animate)
        self.timer.start(40)

    def animate(self):
        self.angle = (self.angle + 1.2) % 360
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        w, h = self.width(), self.height()
        cx, cy = w / 2, h / 2
        radius = min(w * 0.19, h * 0.39)

        # Outer atmospheric glow
        glow = QRadialGradient(cx, cy, radius * 2.1)
        glow.setColorAt(0, QColor(0, 170, 220, 35))
        glow.setColorAt(1, QColor(0, 20, 40, 0))
        painter.setBrush(glow)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(
            int(cx - radius * 2.1), int(cy - radius * 2.1),
            int(radius * 4.2), int(radius * 4.2)
        )

        # Globe mesh
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(QPen(QColor(CYAN), 1.2))
        painter.drawEllipse(
            int(cx - radius), int(cy - radius),
            int(radius * 2), int(radius * 2)
        )

        painter.setPen(QPen(QColor(25, 130, 170, 110), 0.8))

        for i in range(1, 7):
            r = radius * i / 7
            painter.drawEllipse(
                int(cx - r), int(cy - r),
                int(r * 2), int(r * 2)
            )

        for i in range(12):
            angle = math.radians(i * 30 + self.angle)
            x = cx + math.cos(angle) * radius
            y = cy + math.sin(angle) * radius
            painter.drawLine(int(cx), int(cy), int(x), int(y))

        # Orbital rings
        painter.save()
        painter.translate(cx, cy)
        painter.rotate(self.angle * 0.5)
        painter.setPen(QPen(QColor(40, 190, 220, 160), 1.2))
        painter.drawEllipse(
            int(-radius * 1.75), int(-radius * 0.38),
            int(radius * 3.5), int(radius * 0.76)
        )
        painter.restore()

        # Orbiting particles
        for i in range(5):
            a = math.radians(self.angle * 2 + i * 72)
            x = cx + math.cos(a) * radius * 1.65
            y = cy + math.sin(a) * radius * 0.85

            painter.setBrush(QColor(CYAN))
            painter.setPen(Qt.PenStyle.NoPen)
            painter.drawEllipse(int(x - 3), int(y - 3), 6, 6)

        # Central glow
        core_glow = QRadialGradient(cx, cy, radius * 0.8)
        core_glow.setColorAt(0, QColor(15, 190, 225, 75))
        core_glow.setColorAt(1, QColor(5, 35, 60, 0))
        painter.setBrush(core_glow)
        painter.drawEllipse(
            int(cx - radius * 0.8), int(cy - radius * 0.8),
            int(radius * 1.6), int(radius * 1.6)
        )

        painter.setPen(QColor(CYAN))
        painter.setFont(QFont("Segoe UI", 21, QFont.Weight.Bold))
        painter.drawText(
            self.rect(), Qt.AlignmentFlag.AlignCenter, "J A R V I S"
        )

        painter.end()


class JarvisWindow(QMainWindow):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("JARVIS — Command Center")
        self.resize(1500, 850)
        self.setMinimumSize(1150, 700)

        self.worker = None
        self.setStyleSheet(self.stylesheet())

        root = QWidget()
        self.setCentralWidget(root)

        main = QVBoxLayout(root)
        main.setContentsMargins(8, 8, 8, 8)
        main.setSpacing(7)

        # Header
        main.addWidget(self.build_header())

        # Main dashboard: sidebar + workspace
        body = QHBoxLayout()
        body.setSpacing(7)
        body.addWidget(self.build_sidebar())

        workspace = QVBoxLayout()
        workspace.setSpacing(7)

        # First row: AI overview, globe, intelligence feed
        top = QHBoxLayout()
        top.setSpacing(7)
        top.addWidget(self.build_ai_overview(), 2)
        top.addWidget(self.build_hero(), 6)
        top.addWidget(self.build_feed(), 2)
        workspace.addLayout(top, 5)

        # Second row: agents, timeline, commands
        middle = QHBoxLayout()
        middle.setSpacing(7)
        middle.addWidget(self.build_agents(), 4)
        middle.addWidget(self.build_timeline(), 3)
        middle.addWidget(self.build_quick_commands(), 2)
        workspace.addLayout(middle, 3)

        # Third row: system monitor, memory, LLM status
        lower = QHBoxLayout()
        lower.setSpacing(7)
        lower.addWidget(self.build_monitor(), 3)
        lower.addWidget(self.build_memory(), 3)
        lower.addWidget(self.build_llm(), 5)
        workspace.addLayout(lower, 3)

        body.addLayout(workspace, 1)
        main.addLayout(body, 1)

        # Bottom status strip
        main.addWidget(self.build_bottom())

        self.clock_timer = QTimer(self)
        self.clock_timer.timeout.connect(self.update_clock)
        self.clock_timer.start(1000)

        self.system_timer = QTimer(self)
        self.system_timer.timeout.connect(self.update_system)
        self.system_timer.start(2000)

        self.update_clock()
        self.update_system()

    def stylesheet(self):
        return f"""
        QMainWindow, QWidget {{
            background-color: {BG};
            color: {TEXT};
            font-family: 'Segoe UI';
            font-size: 11px;
        }}
        QFrame#panel {{
            background-color: {PANEL};
            border: 1px solid {BORDER};
            border-radius: 7px;
        }}
        QLabel#heading {{
            color: {CYAN};
            font-size: 10px;
            font-weight: bold;
            letter-spacing: 1px;
        }}
        QLabel#muted {{
            color: {MUTED};
        }}
        QPushButton {{
            background-color: {PANEL_LIGHT};
            color: {TEXT};
            border: 1px solid {BORDER};
            border-radius: 4px;
            padding: 7px;
            text-align: left;
        }}
        QPushButton:hover {{
            background-color: #12415A;
            border-color: {CYAN};
        }}
        QLineEdit {{
            background-color: #061827;
            color: {TEXT};
            border: 1px solid {BORDER};
            border-radius: 5px;
            padding: 10px;
        }}
        QProgressBar {{
            background-color: #071827;
            border: 1px solid {BORDER};
            border-radius: 4px;
            text-align: center;
            color: {TEXT};
            height: 12px;
        }}
        QProgressBar::chunk {{
            background-color: {CYAN};
            border-radius: 3px;
        }}
        """

    def panel(self, title):
        frame = QFrame()
        frame.setObjectName("panel")
        layout = QVBoxLayout(frame)
        layout.setContentsMargins(9, 8, 9, 8)
        layout.setSpacing(5)

        heading = QLabel(title.upper())
        heading.setObjectName("heading")
        layout.addWidget(heading)

        return frame, layout

    def add_text(self, layout, text, color=TEXT, size=11):
        label = QLabel(text)
        label.setStyleSheet(f"color: {color}; font-size: {size}px;")
        label.setWordWrap(True)
        layout.addWidget(label)
        return label

    def build_header(self):
        frame = QFrame()
        frame.setFixedHeight(42)
        layout = QHBoxLayout(frame)
        layout.setContentsMargins(8, 0, 8, 0)

        self.system_status = self.add_text(
            layout, "● SYSTEM STATUS   OPTIMAL", GREEN, 11
        )
        layout.addStretch()

        self.clock = self.add_text(layout, "", CYAN, 13)
        layout.addStretch()

        search = QLineEdit()
        search.setPlaceholderText("Search...")
        search.setMaximumWidth(190)
        layout.addWidget(search)

        operator = QLabel("OPERATOR  ◉")
        operator.setStyleSheet(f"color: {CYAN}; padding: 8px;")
        layout.addWidget(operator)

        return frame

    def build_sidebar(self):
        frame, layout = self.panel("J A R V I S  /  Navigation")
        frame.setFixedWidth(155)

        items = [
            "⌂  Command Center",
            "◉  AI Core",
            "♙  Agents",
            "☷  Tasks",
            "▦  Calendar",
            "▤  Memory",
            "▱  Conversations",
            "◇  Knowledge Base",
            "⚙  Tools & Skills",
            "⇄  Workflows"
        ]

        for item in items:
            button = QPushButton(item)
            button.clicked.connect(
                lambda checked=False, name=item: self.log(
                    name + " selected — module not connected yet."
                )
            )
            layout.addWidget(button)

        layout.addStretch()
        self.add_text(layout, "VOICE STATUS", CYAN, 10)
        self.add_text(layout, "◉ Voice module not connected", MUTED, 10)

        voice = QPushButton("◎   Focus Mode")
        voice.clicked.connect(
            lambda: self.log("Focus mode is not connected yet.")
        )
        layout.addWidget(voice)

        return frame

    def build_ai_overview(self):
        frame, layout = self.panel("AI Core Overview")

        for name, status in [
            ("AI Core", "Active"),
            ("Memory", "Not connected"),
            ("Voice", "Not connected"),
            ("Agents", "Not connected"),
            ("LLMs", "Gemini backend"),
            ("System", "Optimal")
        ]:
            self.add_text(layout, f"◉  {name}", TEXT, 11)
            self.add_text(layout, f"     {status}", MUTED, 9)

        layout.addStretch()
        return frame

    def build_hero(self):
        frame, layout = self.panel("JARVIS AI Core")

        self.orb = HolographicCore()
        layout.addWidget(self.orb, 1)

        version = QLabel("A I   C O R E     •     V 1.0")
        version.setAlignment(Qt.AlignmentFlag.AlignCenter)
        version.setStyleSheet(f"color: {CYAN};")
        layout.addWidget(version)

        return frame

    def build_feed(self):
        frame, layout = self.panel("Live Intelligence Feed")

        self.feed_text = self.add_text(
            layout,
            "● LIVE\n\n"
            "System initialized\n\n"
            "Waiting for commands...",
            TEXT, 10
        )
        layout.addStretch()

        self.add_text(layout, "View All Intelligence  ›", CYAN, 9)
        return frame

    def build_agents(self):
        frame, layout = self.panel("Active Agents")

        grid = QGridLayout()
        agents = [
            ("⌘  Coding Agent", "Not connected"),
            ("⌕  Research Agent", "Not connected"),
            ("▤  Memory Agent", "Not connected"),
            ("◎  Browser Agent", "Not connected"),
            ("☷  Task Agent", "Not connected"),
            ("◉  System Agent", "Interface only")
        ]

        for index, (name, status) in enumerate(agents):
            card = QFrame()
            card.setObjectName("panel")
            card_layout = QVBoxLayout(card)
            card_layout.setContentsMargins(6, 6, 6, 6)
            self.add_text(card_layout, name, CYAN, 10)
            self.add_text(card_layout, status, MUTED, 9)
            grid.addWidget(card, index // 3, index % 3)

        layout.addLayout(grid)
        layout.addStretch()
        return frame

    def build_timeline(self):
        frame, layout = self.panel("Mission Timeline")
        self.add_text(
            layout,
            "No connected calendar or task provider.\n\n"
            "Tasks and events will appear here when integrated.",
            MUTED, 10
        )
        layout.addStretch()
        return frame

    def build_quick_commands(self):
        frame, layout = self.panel("Quick Commands")

        commands = [
            "Open Notepad",
            "Open Calculator",
            "Open Google",
            "Open WhatsApp",
            "Open File Explorer"
        ]

        for command in commands:
            button = QPushButton("＋  " + command)
            button.clicked.connect(
                lambda checked=False, c=command: self.run_command(c)
            )
            layout.addWidget(button)

        layout.addStretch()
        return frame

    def build_monitor(self):
        frame, layout = self.panel("System Monitor")

        self.cpu_bar = self.add_meter(layout, "CPU")
        self.ram_bar = self.add_meter(layout, "RAM")
        self.disk_bar = self.add_meter(layout, "DISK")

        return frame

    def add_meter(self, layout, name):
        self.add_text(layout, name, MUTED, 9)

        bar = QProgressBar()
        bar.setRange(0, 100)
        bar.setValue(0)
        bar.setFormat("%p%")
        layout.addWidget(bar)

        return bar

    def build_memory(self):
        frame, layout = self.panel("Memory Insights")
        self.add_text(layout, "MEMORY MODULE", CYAN, 12)
        self.add_text(
            layout,
            "Not connected\n\n"
            "Stored memories: --\n"
            "Session turns: --\n"
            "Tool calls: --",
            MUTED, 10
        )
        layout.addStretch()
        return frame

    def build_llm(self):
        frame, layout = self.panel("LLM Status")

        providers = [
            ("Gemini", "Existing project backend"),
            ("OpenAI", "Not connected"),
            ("Claude", "Not connected"),
            ("Groq", "Not connected"),
            ("Ollama", "Not connected"),
            ("Other providers", "Not connected")
        ]

        grid = QGridLayout()
        for index, (name, status) in enumerate(providers):
            card = QFrame()
            card.setObjectName("panel")
            card_layout = QVBoxLayout(card)
            card_layout.setContentsMargins(5, 5, 5, 5)
            self.add_text(card_layout, name, CYAN, 10)
            self.add_text(card_layout, status, MUTED, 8)
            grid.addWidget(card, index // 3, index % 3)

        layout.addLayout(grid)
        return frame

    def build_bottom(self):
        frame = QFrame()
        frame.setObjectName("panel")
        frame.setFixedHeight(48)

        layout = QHBoxLayout(frame)
        layout.setContentsMargins(8, 4, 8, 4)

        self.add_text(layout, "LOCATION  Not connected", MUTED, 9)
        self.add_text(layout, "WEATHER  Not connected", MUTED, 9)
        self.add_text(layout, "NETWORK  Checking...", MUTED, 9)
        layout.addStretch()

        self.command_input = QLineEdit()
        self.command_input.setPlaceholderText(
            "Talk to JARVIS — type a command..."
        )
        self.command_input.returnPressed.connect(self.submit_command)
        layout.addWidget(self.command_input, 2)

        send = QPushButton("EXECUTE")
        send.clicked.connect(self.submit_command)
        layout.addWidget(send)

        return frame

    def log(self, message):
        self.feed_text.setText(
            "● LIVE\n\n" + message
        )
        print("[JARVIS]", message)

    def submit_command(self):
        command = self.command_input.text().strip()
        if not command:
            return

        self.command_input.clear()
        self.run_command(command)

    def run_command(self, command):
        self.log("Processing: " + command)

        self.worker = CommandWorker(command)
        self.worker.completed.connect(self.command_completed)
        self.worker.failed.connect(
            lambda error: self.log("Error: " + error)
        )
        self.worker.start()

    def command_completed(self, result):
        action = result.get("action", "unknown")
        message = result.get("message", "")

        if action == "launch_app":
            launch_result = result.get("launch_result", "")
            self.log(
                f"Launch request: {result.get('target_app', '')}\n"
                f"{launch_result}"
            )
        else:
            self.log(f"{action.upper()}\n{message or result}")

    def update_clock(self):
        self.clock.setText(
            datetime.now().strftime("%d %b %Y   %I:%M:%S %p")
        )

    def update_system(self):
        try:
            self.cpu_bar.setValue(int(psutil.cpu_percent()))
            self.ram_bar.setValue(
                int(psutil.virtual_memory().percent)
            )
            self.disk_bar.setValue(
                int(psutil.disk_usage(str(ROOT.anchor)).percent)
            )
        except Exception as error:
            print("System monitor:", error)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = JarvisWindow()
    window.show()
    sys.exit(app.exec())
