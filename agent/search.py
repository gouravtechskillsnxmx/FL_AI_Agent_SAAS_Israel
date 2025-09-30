from __future__ import annotations
import os
from typing import List, Dict
from tavily import TavilyClient

def search_web(query: str, max_results: int = 5) -> List[Dict]:
    api_key = os.getenv("TAVILY_API_KEY")
    if not api_key:
        # No key: return empty results, the agent will proceed without context
        return []
    t = TavilyClient(api_key=api_key)
    res = t.search(query=query, max_results=max_results)
    docs = []
    for item in res.get("results", []):
        docs.append({
            "title": item.get("title"),
            "url": item.get("url"),
            "content": item.get("content"),
        })
    return docs

def make_web_context(app_name: str, max_results: int = 5) -> str:
    if not os.getenv("TAVILY_API_KEY"):
        return ""
    q1 = f"{app_name} official website"
    q2 = f"{app_name} AI features"
    docs = []
    for q in (q1, q2):
        docs.extend(search_web(q, max_results=max_results))
    # Deduplicate by URL
    seen = set()
    lines = []
    for d in docs:
        url = d.get("url")
        if not url or url in seen: 
            continue
        seen.add(url)
        title = (d.get("title") or "").strip()
        content = (d.get("content") or "").strip().replace('\n',' ')
        if content:
            content = content[:500] + ("…" if len(content) > 500 else "")
        lines.append(f"- {title} | {url}\n  {content}")
    return "\n".join(lines[:max_results*2])
