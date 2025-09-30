from __future__ import annotations
import os
from typing import List, Dict, Any, Optional
from openai import OpenAI

class LLMClient:
    """Thin wrapper over OpenAI. Swap out if needed."""
    def __init__(self, model: str = "gpt-4o-mini", temperature: float = 0.0):
        self.model = model
        self.temperature = temperature
        self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

    def complete(self, messages: List[Dict[str, str]]) -> str:
        resp = self.client.chat.completions.create(
            model=self.model,
            temperature=self.temperature,
            messages=messages
        )
        return resp.choices[0].message.content
