"""
Autonomous Coding Agent - Core Agent Logic
Uses LangGraph for state machine + Google Gemini as the LLM
"""

import os
import json
from typing import TypedDict, Annotated, List, Optional
from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from langchain_core.tools import tool

from agent.tools import (
    read_file, write_file, run_code,
    list_files, search_code, install_package
)
from agent.prompts import SYSTEM_PROMPT, PLANNER_PROMPT, CODER_PROMPT, FIXER_PROMPT


# ─── State Definition ────────────────────────────────────────────────────────

class AgentState(TypedDict):
    task: str                          # The original task / GitHub issue
    messages: Annotated[list, add_messages]
    plan: Optional[str]               # Step-by-step plan from planner
    code_files: dict                  # filename -> code content
    execution_result: Optional[str]   # stdout/stderr from sandbox
    test_result: Optional[str]        # test output
    retry_count: int                  # Self-healing retry counter
    status: str                       # planning | coding | executing | fixing | done | failed
    final_output: Optional[str]       # Final summary / diff


# ─── LLM Setup ───────────────────────────────────────────────────────────────

def get_llm():
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY environment variable not set!")
    
    return ChatGoogleGenerativeAI(
        model="gemini-2.0-flash",
        api_key=api_key,
        temperature=0.2,
        convert_system_message_to_human=True
    )


# ─── Agent Nodes ─────────────────────────────────────────────────────────────

def planner_node(state: AgentState) -> AgentState:
    """Break the task into a clear step-by-step plan."""
    print("\n🧠 [PLANNER] Analyzing task and creating plan...")
    
    llm = get_llm()
    prompt = PLANNER_PROMPT.format(task=state["task"])
    
    response = llm.invoke([
        SystemMessage(content=SYSTEM_PROMPT),
        HumanMessage(content=prompt)
    ])
    
    plan = response.content
    print(f"\n📋 Plan:\n{plan}\n")
    
    return {
        **state,
        "plan": plan,
        "status": "coding",
        "messages": state["messages"] + [
            HumanMessage(content=prompt),
            AIMessage(content=plan)
        ]
    }


def coder_node(state: AgentState) -> AgentState:
    """Generate code based on the plan."""
    print("\n💻 [CODER] Writing code...")
    
    llm = get_llm()
    prompt = CODER_PROMPT.format(
        task=state["task"],
        plan=state["plan"]
    )
    
    response = llm.invoke([
        SystemMessage(content=SYSTEM_PROMPT),
        HumanMessage(content=prompt)
    ])
    
    raw = response.content
    
    # Parse code files from response
    code_files = parse_code_blocks(raw)
    
    if not code_files:
        # Fallback: treat whole response as main.py
        code_files = {"main.py": raw}
    
    print(f"\n📁 Generated files: {list(code_files.keys())}")
    
    # Write files to sandbox
    for filename, content in code_files.items():
        write_file(filename, content)
        print(f"  ✅ Written: {filename}")
    
    return {
        **state,
        "code_files": code_files,
        "status": "executing",
        "messages": state["messages"] + [
            HumanMessage(content=prompt),
            AIMessage(content=raw)
        ]
    }


def executor_node(state: AgentState) -> AgentState:
    """Execute the generated code in the sandbox."""
    print("\n⚙️  [EXECUTOR] Running code in sandbox...")
    
    # Find entry point
    files = state.get("code_files", {})
    entry = "main.py" if "main.py" in files else list(files.keys())[0]
    
    result = run_code(entry)
    print(f"\n🖥️  Execution output:\n{result}\n")
    
    # Determine if execution succeeded
    success = "Error" not in result and "Traceback" not in result and "error" not in result.lower()
    
    return {
        **state,
        "execution_result": result,
        "status": "done" if success else "fixing",
    }


def fixer_node(state: AgentState) -> AgentState:
    """Self-healing: analyze errors and fix the code."""
    retry = state.get("retry_count", 0)
    
    if retry >= 3:
        print("\n❌ [FIXER] Max retries reached. Marking as failed.")
        return {**state, "status": "failed"}
    
    print(f"\n🔧 [FIXER] Attempting fix (retry {retry + 1}/3)...")
    
    llm = get_llm()
    
    # Build context of current files
    files_context = "\n\n".join([
        f"### {fname}\n```python\n{content}\n```"
        for fname, content in state.get("code_files", {}).items()
    ])
    
    prompt = FIXER_PROMPT.format(
        task=state["task"],
        files=files_context,
        error=state.get("execution_result", "Unknown error")
    )
    
    response = llm.invoke([
        SystemMessage(content=SYSTEM_PROMPT),
        HumanMessage(content=prompt)
    ])
    
    raw = response.content
    fixed_files = parse_code_blocks(raw)
    
    if not fixed_files:
        fixed_files = state.get("code_files", {})
    
    # Update files on disk
    for filename, content in fixed_files.items():
        write_file(filename, content)
        print(f"  🔄 Fixed: {filename}")
    
    return {
        **state,
        "code_files": {**state.get("code_files", {}), **fixed_files},
        "retry_count": retry + 1,
        "status": "executing",
        "messages": state["messages"] + [
            HumanMessage(content=prompt),
            AIMessage(content=raw)
        ]
    }


def summarizer_node(state: AgentState) -> AgentState:
    """Generate final summary and diff of what was built."""
    print("\n📝 [SUMMARIZER] Generating final output...")
    
    files_summary = "\n".join([
        f"  - {fname} ({len(content.splitlines())} lines)"
        for fname, content in state.get("code_files", {}).items()
    ])
    
    output = f"""
╔══════════════════════════════════════════════════════════╗
║           AUTONOMOUS CODING AGENT - COMPLETE             ║
╚══════════════════════════════════════════════════════════╝

📋 TASK:
{state['task']}

📁 FILES GENERATED:
{files_summary}

⚙️  EXECUTION RESULT:
{state.get('execution_result', 'N/A')}

🔁 RETRIES USED: {state.get('retry_count', 0)}/3

✅ STATUS: {state['status'].upper()}
"""
    
    print(output)
    return {**state, "final_output": output}


# ─── Routing Logic ────────────────────────────────────────────────────────────

def route_after_execution(state: AgentState) -> str:
    if state["status"] == "done":
        return "summarizer"
    elif state["status"] == "fixing":
        return "fixer"
    return "summarizer"


def route_after_fixing(state: AgentState) -> str:
    if state["status"] == "failed":
        return "summarizer"
    return "executor"


# ─── Graph Builder ────────────────────────────────────────────────────────────

def build_agent():
    graph = StateGraph(AgentState)
    
    # Add nodes
    graph.add_node("planner", planner_node)
    graph.add_node("coder", coder_node)
    graph.add_node("executor", executor_node)
    graph.add_node("fixer", fixer_node)
    graph.add_node("summarizer", summarizer_node)
    
    # Entry point
    graph.set_entry_point("planner")
    
    # Edges
    graph.add_edge("planner", "coder")
    graph.add_edge("coder", "executor")
    graph.add_conditional_edges("executor", route_after_execution, {
        "summarizer": "summarizer",
        "fixer": "fixer"
    })
    graph.add_conditional_edges("fixer", route_after_fixing, {
        "executor": "executor",
        "summarizer": "summarizer"
    })
    graph.add_edge("summarizer", END)
    
    return graph.compile()


# ─── Helpers ─────────────────────────────────────────────────────────────────

def parse_code_blocks(text: str) -> dict:
    """Extract filename -> code from markdown code blocks."""
    import re
    files = {}
    
    # Pattern: ```python filename\n...code...\n```
    pattern = r'```(?:python)?\s*(?:#\s*)?([^\n]+\.py)?\n(.*?)```'
    matches = re.findall(pattern, text, re.DOTALL)
    
    for i, (filename, code) in enumerate(matches):
        filename = filename.strip() if filename.strip() else f"solution_{i}.py"
        if not filename.endswith('.py'):
            filename += '.py'
        files[filename] = code.strip()
    
    return files


def review_code(code: str, instructions: str) -> str:
    """Use the LLM to review pasted code and return feedback."""
    if not code.strip():
        return "No code provided for review."

    llm = get_llm()
    prompt = f"Review the following code and provide actionable feedback, bug fixes, and style improvements. Instructions: {instructions}\n\nCode:\n```python\n{code}\n```"
    response = llm.invoke([
        SystemMessage(content=SYSTEM_PROMPT),
        HumanMessage(content=prompt)
    ])
    return response.content


# ─── Run ─────────────────────────────────────────────────────────────────────

def run_agent(task: str) -> AgentState:
    agent = build_agent()
    
    initial_state = AgentState(
        task=task,
        messages=[],
        plan=None,
        code_files={},
        execution_result=None,
        test_result=None,
        retry_count=0,
        status="planning",
        final_output=None
    )
    
    result = agent.invoke(initial_state)
    return result
