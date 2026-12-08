from fastapi import FastAPI
from pydantic import BaseModel, Field
import re

app = FastAPI(title="Enterprise AI Privacy Gateway")
PATTERNS = {
    "EMAIL": re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"),
    "ACCOUNT": re.compile(r"(?i)(?<=account: )\d{6,20}\b"),
    "PHONE": re.compile(r"(?<!\w)\+\d{1,3}[ -]\d{3}[ -]\d{3}[ -]\d{4}\b"),
}
class Request(BaseModel):
    text: str = Field(min_length=1, max_length=20000)
    policy: str = Field(default="redact", pattern="^(redact|block)$")

def inspect_text(text: str, policy: str) -> dict:
    matches = sorted((m.start(), m.end(), kind) for kind, pattern in PATTERNS.items() for m in pattern.finditer(text))
    counts = {}
    parts = []
    cursor = 0
    for start, end, kind in matches:
        if start < cursor:
            continue
        counts[kind] = counts.get(kind, 0) + 1
        parts.extend([text[cursor:start], f"[{kind}_{counts[kind]:03d}]"])
        cursor = end
    parts.append(text[cursor:])
    blocked = policy == "block" and bool(counts)
    return {"decision": "blocked" if blocked else "review_required",
            "sanitized_text": None if blocked else "".join(parts),
            "audit": {"policy": policy, "counts": counts, "provider_called": False},
            "warning": "Limited pattern coverage; human review required before forwarding."}

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/api/inspect")
def inspect(request: Request):
    return inspect_text(request.text, request.policy)
