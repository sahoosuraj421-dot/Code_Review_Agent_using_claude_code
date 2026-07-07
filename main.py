"""
Autonomous Coding Agent — CLI Entry Point

Usage:
    python main.py
    python main.py --task "Write a Python web scraper for Hacker News"
    python main.py --github https://github.com/owner/repo/issues/42
"""

import os
import sys
import argparse
from dotenv import load_dotenv

load_dotenv()


def main():
    parser = argparse.ArgumentParser(
        description="🤖 Autonomous Coding Agent powered by Google Gemini"
    )
    parser.add_argument("--task", type=str, help="Plain text task description")
    parser.add_argument("--github", type=str, help="GitHub issue URL")
    parser.add_argument("--ui", action="store_true", help="Launch Streamlit UI")
    
    args = parser.parse_args()
    
    # Launch UI
    if args.ui:
        import subprocess
        subprocess.run([sys.executable, "-m", "streamlit", "run", "ui/app.py"])
        return
    
    # Check API key
    if not os.getenv("GEMINI_API_KEY"):
        print("❌ GEMINI_API_KEY not set.")
        print("   Add it to your .env file or run: export GEMINI_API_KEY=your_key")
        sys.exit(1)
    
    # Resolve task
    task = None
    
    if args.github:
        from github_integration.github_client import fetch_issue
        print(f"🔗 Fetching GitHub issue: {args.github}")
        try:
            issue_data = fetch_issue(args.github)
            task = issue_data["task"]
            print(f"📌 Issue: {issue_data['title']}\n")
        except Exception as e:
            print(f"❌ Failed to fetch issue: {e}")
            sys.exit(1)
    
    elif args.task:
        task = args.task
    
    else:
        # Interactive mode
        print("🤖 Autonomous Coding Agent")
        print("=" * 50)
        print("Enter your coding task (or paste a GitHub issue URL):")
        print()
        task = input("Task: ").strip()
        
        if task.startswith("https://github.com"):
            from github_integration.github_client import fetch_issue
            try:
                issue_data = fetch_issue(task)
                task = issue_data["task"]
            except Exception as e:
                print(f"❌ Failed to fetch issue: {e}")
                sys.exit(1)
    
    if not task:
        print("❌ No task provided.")
        sys.exit(1)
    
    # Run the agent
    print(f"\n🚀 Starting agent with task:\n{task}\n")
    print("=" * 50)
    
    from agent.agent import run_agent
    result = run_agent(task)
    
    print("\n" + "=" * 50)
    print(f"✅ Agent finished with status: {result['status'].upper()}")
    print(f"📁 Files in sandbox_workspace/:")
    
    from agent.tools import list_files
    for f in list_files():
        print(f"   - {f}")


if __name__ == "__main__":
    main()
