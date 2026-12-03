# ⚡ J.A.R.V.I.S — AI Desktop Assistant
(Just a demo version till now)
> Your Desktop. Your Commands. Your JARVIS. 🚀

An AI-powered Windows desktop assistant built with Python and Google Gemini. J.A.R.V.I.S combines natural-language command understanding, desktop application control, AI conversations, and a futuristic Tactical HUD interface.

---

## 🌟 Overview

J.A.R.V.I.S is a Python-based desktop assistant designed to make everyday computer interactions more intuitive.

Instead of manually navigating through applications, users can communicate with J.A.R.V.I.S using natural-language commands.

Powered by Google's Gemini AI, the assistant interprets user requests, identifies the intended action, and connects with the desktop-control modules to perform supported operations.

The project aims to evolve into an intelligent desktop command center with application management, web search, file operations, system controls, and an interactive AI interface.

---

## 🚀 Key Features

| Module | What It Does |
|---|---|
| 🧠 Gemini AI Engine | Uses Google Gemini to understand user requests and generate conversational responses. |
| 💬 Natural Language Processing | Interprets commands written in everyday language instead of requiring exact command syntax. |
| 🖥️ Application Control | Identifies requested applications and attempts to launch them dynamically. |
| 🌐 Google Search Integration | Planned command capability for searching the web using natural-language requests. |
| 🎨 Tactical HUD Dashboard | Futuristic desktop interface with a dark theme, cyan highlights, and animated visual elements. |
| 📊 System Monitor | Displays system information such as CPU, memory, and storage usage. |
| 📁 File Management | Dedicated module for desktop file and folder operations; integration is under development. |
| ⚙️ Windows Control | Dedicated module for Windows desktop and system-control functionality. |
| 📝 Activity Feed | Displays assistant activity and command-related status information. |

---

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| Python | Core application development and desktop automation. |
| Google Gemini API | AI-powered command interpretation and conversations. |
| Google Gen AI SDK | Communication with Google's Gemini models. |
| CustomTkinter | Modern desktop dashboard interface. |
| Python-dotenv | Secure environment-variable configuration. |
| PSUtil | System resource monitoring. |
| JSON | Structured communication between the AI engine and command engine. |
| Git & GitHub | Version control and project collaboration. |

---

## 🧠 How J.A.R.V.I.S Works

The application follows a modular architecture:

1. **User Input:** The user enters a natural-language command.
2. **AI Interpretation:** The command engine sends the request to Google Gemini.
3. **Structured Response:** Gemini returns a structured JSON response identifying the intended action.
4. **Action Execution:** The application processes supported actions through the relevant desktop-control module.
5. **Feedback:** J.A.R.V.I.S displays the result or a conversational response.

### Example Commands

| User Command | Expected Behaviour |
|---|---|
| Open Google | Opens Google. |
| Open WhatsApp | Attempts to launch WhatsApp. |
| Open Calculator | Launches Calculator. |
| Introduce yourself | Generates an AI response. |
| Explain Python programming | Gemini provides an explanation. |
| Search YouTube on Google | Planned web-search workflow. |

---

## 📁 Project Structure

```text
JARVIS-AI-Desktop-Assistant/
│
├── main_jarvis_redesigned.py   # Main dashboard and application entry point
│
├── ai_engine.py               # Google Gemini API integration
│
├── command_engine.py          # AI command interpretation and JSON processing
│
├── app_control.py             # Application launching and control
│
├── file_manager.py            # File and folder management module
│
├── windows_control.py         # Windows desktop control module
│
├── requirements.txt            # Python dependencies
│
├── .env                       # API key configuration (not committed)
│
└── .gitignore                 # Git exclusion rules
```

---

## ⚙️ Getting Started

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/JARVIS-AI-Desktop-Assistant.git
```

### 2. Navigate to the Project

```bash
cd JARVIS-AI-Desktop-Assistant
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

If installing manually:

```bash
pip install customtkinter google-genai python-dotenv psutil
```

### 4. Configure Gemini API

Create a `.env` file in the project root:

```env
GEMINI_API_KEY=your_gemini_api_key
```

Replace the placeholder with your own API key.

**Important:** Never upload your `.env` file or expose your API key on GitHub.

### 5. Run J.A.R.V.I.S

```bash
python main_jarvis_redesigned.py
```

---

## 🔐 Security & Configuration

- API credentials are loaded through environment variables.
- The `.env` file is excluded from version control.
- AI-generated responses are interpreted as structured data rather than executed as arbitrary terminal commands.
- Destructive desktop operations should require user confirmation.

---

## 📌 Project Status

🟡 **Active Development**

J.A.R.V.I.S is an evolving desktop-assistant project.

The current development focuses on:

- Improving Gemini command interpretation.
- Expanding dynamic application control.
- Integrating Google Search.
- Developing file and Windows management capabilities.
- Improving the Tactical HUD interface.
- Building a more reliable interaction between AI intelligence and desktop automation.

Some modules and planned features are not yet fully integrated.

---

## 🔮 Future Enhancements

- 🎙️ Voice-controlled interaction.
- 🌐 Intelligent web browsing and search.
- 📂 Advanced file and folder operations.
- 🪟 Expanded Windows settings control.
- 🤖 Multi-agent task execution.
- 🧠 Persistent conversational memory.
- ⚡ Workflow automation.
- ✨ Advanced animated holographic AI visualization.

---

## 🧑‍💻 Developer

**Harsh Suryavanshi**

GitHub: (@harshsuryavanshi2006)

---

*J.A.R.V.I.S — Making desktop interaction smarter, simpler, and more intuitive.*

⭐ If you find this project interesting, consider giving the repository a star!
