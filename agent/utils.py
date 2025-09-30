from __future__ import annotations
import json
from typing import Any, Dict, Iterable, List, Optional, Tuple
import re
import tldextract

JSON_OBJ = Dict[str, Any]

def to_registered_domain(url_or_domain: str) -> str:
    if not url_or_domain:
        return ""
    # Extract registered domain (e.g., zoom.us from https://www.zoom.us/pricing/)
    ext = tldextract.extract(url_or_domain.lower().strip())
    if not ext.registered_domain:
        return url_or_domain.lower().strip().split('/')[0]
    return ext.registered_domain

def parse_model_json(s: str) -> JSON_OBJ:
    """Extract a JSON object from a string robustly.
    The model is instructed to return JSON only, but we guard anyway.
    """
    s = s.strip()
    # If already looks like JSON object
    if s.startswith('{') and s.endswith('}'):
        return json.loads(s)
    # Try to find first {...} block
    m = re.search(r'\{.*\}', s, re.DOTALL)
    if not m:
        raise ValueError("No JSON object found in model output.")
    return json.loads(m.group(0))

def coerce_bool(x: Any) -> Optional[bool]:
    if isinstance(x, bool):
        return x
    if x is None:
        return None
    if isinstance(x, (int, float)):
        return bool(x)
    if isinstance(x, str):
        v = x.strip().lower()
        if v in {"true","yes","y","1"}: return True
        if v in {"false","no","n","0"}: return False
    return None

def score_domain(pred_url: str, accepted_domains: Iterable[str]) -> bool:
    pred = to_registered_domain(pred_url)
    accepted = {to_registered_domain(d) for d in accepted_domains}
    return pred in accepted

def shortdict(d: Dict[str, Any], keys: Iterable[str]) -> Dict[str, Any]:
    return {k: d.get(k) for k in keys}
