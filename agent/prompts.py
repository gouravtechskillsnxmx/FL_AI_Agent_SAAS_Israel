from __future__ import annotations

BASE_SCHEMA = """
Return ONLY a single JSON object with this schema (no prose, no markdown):
{
  "official_website": "https://...",    // The primary official homepage URL (prefer https)
  "uses_ai": true,                        // true or false
  "evidence": "One or two short sentences justifying the answer",
  "confidence": 0.0                       // float 0.0–1.0
}
"""

PROMPT_V1 = """You are a strict SaaS fact-checker.
Task: Given the name of a SaaS application, output its official website and whether it incorporates AI features.
Rules:
- Prefer the vendor's primary homepage; avoid resellers, social profiles, app stores.
- If there are multiple valid official domains (brand/acquisition), pick the main brand homepage.
- Only claim "uses_ai" if the app has AI-powered features (assistant, automation, ML-driven functionality). If unclear, answer false.
- Base your answer on the provided context if any.

{schema}

Input:
- App name: "{app_name}"
- Web context (may be empty): 
{web_context}

Your output must be valid JSON only.
"""

PROMPT_V2 = """You are a cautious SaaS analyst who cites evidence.
Decide the official website and whether the app uses AI. Only rely on patterns in the name and any web snippets.
Guidelines:
- Domain must be the official vendor site (most authoritative). Avoid support subdomains, login pages, or unrelated companies.
- "Uses AI" means the product markets AI features or assistants; generic automation without AI does not count.
- If the context conflicts, pick the most authoritative domain and be conservative about "uses_ai".

{schema}

Input:
- App name: "{app_name}"
- Web context (may be empty): 
{web_context}

Output JSON only.
"""
