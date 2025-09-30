from __future__ import annotations
import argparse
from agent.agent import SaaSAgent
from rich import print as rprint

def main():
    p = argparse.ArgumentParser(description="SaaS AI Agent CLI")
    p.add_argument("app_name", help="Name of the application (e.g., Zoom)")
    p.add_argument("--prompt", default="v1", choices=["v1","v2"], help="Prompt version")
    p.add_argument("--mode", default="no_tool", choices=["no_tool","tool"], help="Mode: with or without search context")
    p.add_argument("--model", default="gpt-4o-mini", help="LLM model name (OpenAI)")
    args = p.parse_args()

    agent = SaaSAgent(model=args.model)
    res = agent.analyze(app_name=args.app_name, prompt=args.prompt, mode=args.mode)
    rprint(res)

if __name__ == "__main__":
    main()
