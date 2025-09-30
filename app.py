from __future__ import annotations
import os
from fastapi import FastAPI
from pydantic import BaseModel
from agent.agent import SaaSAgent

app = FastAPI(title="SaaS AI Agent", version="1.0.0")


class AnalyzeRequest(BaseModel):
    app_name: str
    prompt: str = "v1"
    mode: str = "no_tool"
    model: str = "gpt-4o-mini"


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/analyze")
def analyze(req: AnalyzeRequest):
    agent = SaaSAgent(model=req.model)
    result = agent.analyze(app_name=req.app_name, prompt=req.prompt, mode=req.mode)
    return result
