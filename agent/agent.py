from __future__ import annotations
from typing import Dict, Any
from .llm import LLMClient
from .prompts import PROMPT_V1, PROMPT_V2, BASE_SCHEMA
from .search import make_web_context
from .utils import parse_model_json, coerce_bool

PROMPTS = {
    "v1": PROMPT_V1,
    "v2": PROMPT_V2,
}

class SaaSAgent:
    def __init__(self, model: str = "gpt-4o-mini", temperature: float = 0.0):
        self.llm = LLMClient(model=model, temperature=temperature)

    def analyze(self, app_name: str, prompt: str = "v1", mode: str = "no_tool") -> Dict[str, Any]:
        tpl = PROMPTS.get(prompt, PROMPT_V1)
        web_context = ""
        if mode == "tool":
            web_context = make_web_context(app_name)

        prompt_text = tpl.format(
            schema=BASE_SCHEMA,
            app_name=app_name,
            web_context=web_context or "(none)"
        )
        messages = [
            {"role": "system", "content": "You are a helpful assistant that only returns valid JSON."},
            {"role": "user", "content": prompt_text},
        ]
        raw = self.llm.complete(messages)
        data = parse_model_json(raw)

        official = data.get("official_website") or data.get("officialWebsite") or data.get("website")
        uses_ai = coerce_bool(data.get("uses_ai"))
        return {
            "official_website": official,
            "uses_ai": uses_ai,
            "raw": raw,
            "evidence": data.get("evidence"),
            "confidence": data.get("confidence"),
            "mode": mode,
            "prompt": prompt,
        }
