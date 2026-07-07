"""
Autonomous Coding Agent - Streamlit UI
Run with: streamlit run ui/app.py
"""

import streamlit as st
import sys
import os
from pathlib import Path

# Add parent to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from agent.agent import run_agent
from agent.tools import list_files, read_file, clear_sandbox
from github_integration.github_client import fetch_issue, generate_diff


# ─── Page Config ─────────────────────────────────────────────────────────────

st.set_page_config(
    page_title="Autonomous Coding Agent",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ─── Custom CSS ──────────────────────────────────────────────────────────────

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;600&family=Inter:wght@400;500;600;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    .main-header {
        background: linear-gradient(135deg, #0f0f23 0%, #1a1a3e 50%, #0d1117 100%);
        padding: 2.5rem 2rem;
        border-radius: 16px;
        margin-bottom: 2rem;
        border: 1px solid #30363d;
        position: relative;
        overflow: hidden;
    }

    .main-header::before {
        content: '';
        position: absolute;
        top: -50%;
        left: -50%;
        width: 200%;
        height: 200%;
        background: radial-gradient(circle, rgba(88, 166, 255, 0.06) 0%, transparent 60%);
        pointer-events: none;
    }

    .main-header h1 {
        font-family: 'JetBrains Mono', monospace;
        font-size: 2rem;
        font-weight: 600;
        color: #e6edf3;
        margin: 0;
        letter-spacing: -0.5px;
    }

    .main-header p {
        color: #8b949e;
        font-size: 0.95rem;
        margin: 0.5rem 0 0;
    }

    .accent {
        color: #58a6ff;
    }

    .status-badge {
        display: inline-block;
        padding: 0.25rem 0.75rem;
        border-radius: 20px;
        font-size: 0.8rem;
        font-weight: 600;
        font-family: 'JetBrains Mono', monospace;
    }

    .status-planning { background: #1f3a5f; color: #58a6ff; }
    .status-coding   { background: #1a3a2a; color: #3fb950; }
    .status-executing{ background: #3a2a1a; color: #f0883e; }
    .status-fixing   { background: #3a1a2a; color: #f85149; }
    .status-done     { background: #1a3a2a; color: #3fb950; }
    .status-failed   { background: #3a1a1a; color: #f85149; }

    .file-card {
        background: #161b22;
        border: 1px solid #30363d;
        border-radius: 8px;
        padding: 1rem;
        margin-bottom: 0.75rem;
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.85rem;
    }

    .file-name {
        color: #58a6ff;
        font-weight: 600;
        margin-bottom: 0.5rem;
    }

    .pipeline-step {
        display: flex;
        align-items: center;
        gap: 0.75rem;
        padding: 0.6rem 0;
        border-bottom: 1px solid #21262d;
        font-size: 0.9rem;
    }

    .step-icon { font-size: 1.1rem; }
    .step-label { color: #c9d1d9; }
    .step-active { color: #58a6ff; font-weight: 600; }
    .step-done { color: #3fb950; }
    .step-pending { color: #484f58; }

    div[data-testid="stButton"] button {
        background: linear-gradient(135deg, #238636, #2ea043);
        color: white;
        border: none;
        border-radius: 8px;
        font-weight: 600;
        padding: 0.6rem 1.5rem;
        font-family: 'Inter', sans-serif;
        font-size: 0.95rem;
        transition: all 0.2s;
    }

    div[data-testid="stButton"] button:hover {
        background: linear-gradient(135deg, #2ea043, #3fb950);
        transform: translateY(-1px);
    }

    .output-box {
        background: #0d1117;
        border: 1px solid #30363d;
        border-radius: 8px;
        padding: 1rem;
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.82rem;
        color: #c9d1d9;
        white-space: pre-wrap;
        max-height: 400px;
        overflow-y: auto;
    }
</style>
""", unsafe_allow_html=True)


# ─── Header ──────────────────────────────────────────────────────────────────

st.markdown("""
<div class="main-header">
    <h1>🤖 <span class="accent">Autonomous</span> Coding Agent</h1>
    <p>Powered by Google Gemini · Built with LangGraph · Portfolio Project</p>
</div>
""", unsafe_allow_html=True)


# ─── Sidebar ─────────────────────────────────────────────────────────────────

with st.sidebar:
    st.markdown("### ⚙️ Configuration")
    
    api_key = st.text_input(
        "Gemini API Key",
        type="password",
        placeholder="AIza...",
        help="Get your key from https://aistudio.google.com"
    )
    
    if api_key:
        os.environ["GEMINI_API_KEY"] = api_key
        st.success("API key set ✓")
    
    st.divider()
    
    github_token = st.text_input(
        "GitHub Token (optional)",
        type="password",
        placeholder="ghp_...",
        help="Required for fetching private issues or creating PRs"
    )
    if github_token:
        os.environ["GITHUB_TOKEN"] = github_token
    
    st.divider()
    
    st.markdown("### 🔄 Pipeline")
    st.markdown("""
    <div class="pipeline-step">
        <span class="step-icon">🧠</span>
        <span class="step-label">Plan</span>
    </div>
    <div class="pipeline-step">
        <span class="step-icon">💻</span>
        <span class="step-label">Code</span>
    </div>
    <div class="pipeline-step">
        <span class="step-icon">⚙️</span>
        <span class="step-label">Execute</span>
    </div>
    <div class="pipeline-step">
        <span class="step-icon">🔧</span>
        <span class="step-label">Fix (up to 3x)</span>
    </div>
    <div class="pipeline-step">
        <span class="step-icon">📝</span>
        <span class="step-label">Report</span>
    </div>
    """, unsafe_allow_html=True)
    
    st.divider()
    
    if st.button("🗑️ Clear Sandbox", use_container_width=True):
        clear_sandbox()
        st.success("Sandbox cleared!")


# ─── Main Content ─────────────────────────────────────────────────────────────

tab1, tab2, tab3 = st.tabs(["🚀 Run Agent", "📁 Sandbox Files", "ℹ️ How It Works"])

with tab1:
    col1, col2 = st.columns([2, 1])
    
    with col1:
        input_mode = st.radio(
            "Input mode",
            ["💬 Text Task", "🔗 GitHub Issue URL"],
            horizontal=True
        )
        
        if input_mode == "💬 Text Task":
            task_input = st.text_area(
                "Describe your coding task",
                placeholder="e.g. Write a Python script that fetches weather data from the OpenWeatherMap API for a given city and saves it to a CSV file.",
                height=150
            )
        else:
            github_url = st.text_input(
                "GitHub Issue URL",
                placeholder="https://github.com/owner/repo/issues/123"
            )
            task_input = None
        
        run_btn = st.button("▶ Run Agent", use_container_width=False)
    
    with col2:
        st.markdown("#### 💡 Example Tasks")
        examples = [
            "Build a CLI todo app with add/list/delete commands saved to JSON",
            "Create a script that scrapes headlines from Hacker News and saves to CSV",
            "Write a number guessing game with score tracking",
            "Build a simple calculator with error handling",
        ]
        for ex in examples:
            if st.button(f"↗ {ex[:45]}...", key=ex, use_container_width=True):
                st.session_state["prefill"] = ex
    
    # Handle prefill
    if "prefill" in st.session_state and input_mode == "💬 Text Task":
        st.info(f"Selected: {st.session_state['prefill']}")
    
    st.divider()
    
    # ─── Agent Execution ──────────────────────────────────────────────────────
    
    if run_btn:
        if not os.getenv("GEMINI_API_KEY"):
            st.error("⚠️ Please enter your Gemini API key in the sidebar first.")
            st.stop()
        
        # Resolve task
        task = None
        
        if input_mode == "💬 Text Task":
            task = task_input or st.session_state.get("prefill")
        else:
            if not github_url:
                st.error("Please enter a GitHub issue URL.")
                st.stop()
            with st.spinner("Fetching GitHub issue..."):
                try:
                    issue_data = fetch_issue(github_url)
                    task = issue_data["task"]
                    st.info(f"📌 Issue: **{issue_data['title']}**")
                except Exception as e:
                    st.error(f"Failed to fetch issue: {e}")
                    st.stop()
        
        if not task:
            st.warning("Please enter a task.")
            st.stop()
        
        # Run the agent
        st.markdown("### 🤖 Agent Running...")
        
        with st.spinner("Agent is working... this may take 30-60 seconds"):
            try:
                result = run_agent(task)
            except Exception as e:
                st.error(f"Agent error: {e}")
                st.stop()
        
        # ─── Results ──────────────────────────────────────────────────────────
        
        st.markdown("### ✅ Results")
        
        status = result.get("status", "unknown")
        status_colors = {
            "done": "🟢", "failed": "🔴", "fixing": "🟡"
        }
        
        col_a, col_b, col_c = st.columns(3)
        with col_a:
            st.metric("Status", f"{status_colors.get(status, '⚪')} {status.upper()}")
        with col_b:
            st.metric("Retries Used", f"{result.get('retry_count', 0)} / 3")
        with col_c:
            st.metric("Files Generated", len(result.get("code_files", {})))
        
        # Plan
        if result.get("plan"):
            with st.expander("🧠 Agent's Plan", expanded=False):
                st.markdown(result["plan"])
        
        # Generated files
        if result.get("code_files"):
            st.markdown("#### 📁 Generated Files")
            for fname, content in result["code_files"].items():
                with st.expander(f"📄 {fname}"):
                    st.code(content, language="python")
        
        # Execution output
        if result.get("execution_result"):
            st.markdown("#### ⚙️ Execution Output")
            st.code(result["execution_result"], language="bash")
        
        # Diff
        if result.get("code_files"):
            with st.expander("📋 View Diff"):
                st.code(generate_diff(result["code_files"]), language="diff")
        
        # Final summary
        if result.get("final_output"):
            with st.expander("📝 Full Summary"):
                st.text(result["final_output"])


with tab2:
    st.markdown("### 📁 Sandbox Workspace")
    files = list_files()
    
    if not files:
        st.info("No files yet. Run the agent to generate code.")
    else:
        for f in files:
            with st.expander(f"📄 {f}"):
                content = read_file(f)
                st.code(content, language="python")


with tab3:
    st.markdown("""
    ### How This Agent Works

    This project is a fully autonomous coding agent built with:
    - **Google Gemini 2.0 Flash** — the LLM brain
    - **LangGraph** — state machine orchestration
    - **Streamlit** — this UI
    - **Subprocess sandbox** — safe local code execution

    #### The Pipeline
    
    ```
    Task Input
        ↓
    🧠 Planner Node    — Breaks task into steps
        ↓
    💻 Coder Node      — Writes Python code
        ↓
    ⚙️  Executor Node   — Runs code in sandbox
        ↓
    ❌ Error? → 🔧 Fixer Node (up to 3 retries)
        ↓
    📝 Summarizer Node — Final report
    ```

    #### Key Design Decisions
    - **Self-healing loop**: The agent retries up to 3 times with error context
    - **Stateful graph**: LangGraph manages the full state across nodes
    - **Sandboxed execution**: Code runs in an isolated workspace directory
    - **GitHub-ready**: Feed it a GitHub issue URL to auto-solve real issues

    #### Resume Talking Points
    - *"Built a multi-node agentic system using LangGraph with conditional routing and self-healing retry logic"*
    - *"Integrated Google Gemini 2.0 via LangChain for autonomous code generation and error correction"*
    - *"Implemented a sandboxed code execution layer with subprocess isolation"*
    """)
