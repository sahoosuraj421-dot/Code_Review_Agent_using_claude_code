# 🤖 Autonomous Coding Agent

> An AI-powered coding assistant that plans, writes, executes, and reviews code. Now with a React frontend, FastAPI backend, Docker deployment, and chatbot-style code review.

![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python)
![FastAPI](https://img.shields.io/badge/FastAPI-0.110+-green)
![React](https://img.shields.io/badge/React-18+-blueviolet)
![Docker](https://img.shields.io/badge/Docker-ready-blue)

---

## 🎯 What It Does

This project now supports:

1. **🧠 Planning** — turns a task into a practical development plan
2. **💻 Code generation** — writes runnable Python code with LangGraph + Gemini
3. **⚙️ Execution** — runs generated code in a sandboxed workspace
4. **🔧 Self-healing** — fixes runtime errors automatically, up to 3 retries
5. **💬 Code review** — paste code into the chatbot and receive review feedback
6. **📦 Docker support** — package and run the app on any machine

---

## 🏗️ Architecture

```
autonomous-coding-agent/
├── backend/               # FastAPI API server
│   ├── api.py             # Main backend routes
│   └── main.py            # Uvicorn launcher
├── frontend/              # React + Vite web UI
│   ├── src/
│   ├── package.json
│   ├── vite.config.js
│   └── index.html
├── agent/                 # Core agent logic and prompts
├── github_integration/    # GitHub issue fetch + PR helper
├── sandbox_workspace/     # Generated code output
├── Dockerfile
├── requirements.txt
└── .env.example
```

---

## 🛠️ Tech Stack

| Component | Technology |
|-----------|------------|
| Frontend | React + Vite |
| Backend | FastAPI + Uvicorn |
| LLM | Google Gemini 2.0 Flash via langchain-google-genai |
| Agent | LangGraph + LangChain |
| Execution | Python sandbox subprocess |
| GitHub | PyGithub |
| UI | Streamlit + React |
| Container | Docker |

---

## 🚀 Quick Start

### Preview

![Autonomous Coding Agent UI](screenshots/readme-ui.png)

### 1. Clone the repo

```bash
git clone https://github.com/yourusername/autonomous-coding-agent.git
cd autonomous-coding-agent
```

### 2. Set up environment

First make sure you are inside the `autonomous-coding-agent` folder:

```bash
cd autonomous-coding-agent
```

Then create a local `.env` file from the example.

- macOS / Linux:
  ```bash
  cp .env.example .env
  ```
- Windows PowerShell:
  ```powershell
  Copy-Item .env.example .env
  ```
- Windows Command Prompt:
  ```cmd
  copy .env.example .env
  ```

Then edit `.env` and add your `GEMINI_API_KEY` and optional `GITHUB_TOKEN`.

### 3. Install dependencies

From the project root:

```bash
pip install -r requirements.txt
cd frontend
npm install
cd ..
```

### 4. Run locally

> Important: run these commands from inside the project folder `autonomous-coding-agent`.

If you are currently in the parent folder `C:\Users\HP\OneDrive\Desktop\Coding_agent`, use:

```powershell
cd autonomous-coding-agent
```

#### Backend only

```bash
python backend/main.py
```

Then open `http://localhost:8000/api/health` to confirm the backend is running.

#### Frontend only

```bash
cd frontend
npm run dev
```

Then open the local Vite URL shown in the terminal, usually `http://localhost:5173`.

#### Full stack

Open two terminals.

Terminal 1 (from the project root):
```bash
python backend/main.py
```

Terminal 2 (from the project root):
```bash
cd frontend
npm run dev
```

The frontend will proxy `/api` requests to `http://localhost:8000`.

#### Streamlit UI

```bash
python main.py --ui
```

This launches the Streamlit UI at `http://localhost:8501`.

#### Docker

Build the Docker image:

```bash
docker build -t autonomous-coding-agent .
```

Run the container:

```bash
docker run --env-file .env -p 8000:8000 autonomous-coding-agent
```

The backend API will be available at `http://localhost:8000`.

---

## ✅ How to Use

- **CLI mode**:
  ```bash
  python main.py --task "Write a Python script that fetches weather data and saves it to CSV"
  ```

- **GitHub issue mode**:
  ```bash
  python main.py --github "https://github.com/owner/repo/issues/123"
  ```

- **Streamlit UI**:
  ```bash
  python main.py --ui
  ```

- **React frontend**:
  1. Start the backend with `python backend/main.py`
  2. Start the frontend with `cd frontend && npm run dev`
  3. Open the Vite URL and submit tasks from the browser

---

## 📁 Project Structure

```
autonomous-coding-agent/
├── agent/
│   ├── agent.py          # Core LangGraph agent (nodes + graph)
│   ├── prompts.py        # LLM prompts for each node
│   └── tools.py          # File I/O + sandbox execution tools
├── github_integration/
│   └── github_client.py  # Fetch issues, create PRs
├── ui/
│   └── app.py            # Streamlit web interface
├── sandbox_workspace/     # Generated code lives here
├── main.py               # CLI entry point
├── requirements.txt
└── .env.example
```

---

## 💡 Example Tasks

```bash
# Data processing
python main.py --task "Write a script to parse a CSV file and compute summary statistics"

# Web scraping  
python main.py --task "Scrape the top 10 posts from Hacker News and save to JSON"

# Algorithms
python main.py --task "Implement binary search with unit tests"

# CLI tools
python main.py --task "Build a CLI todo app with add/list/done/delete commands saved to a JSON file"
```

---

## 🔑 Key Features

- **Self-healing**: Automatically detects and fixes runtime errors, up to 3 retries
- **Stateful**: LangGraph manages full agent state across all nodes
- **GitHub-native**: Input a GitHub issue URL and get working code out
- **Sandboxed**: All code runs in an isolated `sandbox_workspace/` directory
- **Observable**: Full plan, code, execution output, and retries are visible in the UI

---

## 📖 Resume Talking Points

- *"Built a multi-node agentic system using LangGraph with conditional routing and a self-healing retry loop"*
- *"Integrated Google Gemini 2.0 Flash via LangChain for autonomous code generation and error correction"*  
- *"Implemented a sandboxed subprocess execution layer with stdout/stderr capture and timeout handling"*
- *"Designed a GitHub integration module to ingest real issues and generate PR-ready patches"*

---

## 🔮 Future Improvements

- [ ] Docker-based sandboxing for stronger isolation
- [ ] Actual GitHub PR creation via `git` + PyGithub
- [ ] Unit test generation and test-driven fixing
- [ ] Multi-file project awareness with `tree` parsing
- [ ] LangSmith tracing for observability
- [ ] Support for JavaScript / TypeScript tasks

---

## 📄 License

MIT License — feel free to use this as a portfolio project.
