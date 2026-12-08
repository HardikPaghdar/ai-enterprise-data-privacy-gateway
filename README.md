# AI Enterprise Data Privacy Gateway

A FastAPI prototype for inspecting text before a proposed LLM request. It detects selected sensitive patterns, redacts or blocks matches and returns audit metadata without including matched raw values in that metadata.

[![CI](https://github.com/HardikPaghdar/ai-enterprise-data-privacy-gateway/actions/workflows/ci.yml/badge.svg)](https://github.com/HardikPaghdar/ai-enterprise-data-privacy-gateway/actions)

> Local synthetic-data demonstration only. No LLM forwarding, authentication, persistent audit storage or compliance guarantee. Unrecognized sensitive data may remain in the output.

## Business case

Support teams may need to remove sensitive customer details before using an LLM. This prototype demonstrates a preflight review boundary. See [case study](docs/case-study.md).

![Architecture](docs/architecture.svg)

## Features

- Pattern detection for email addresses, explicitly labeled numeric accounts and a limited international phone format.
- Redact or block policy.
- Numbered placeholders and per-type counts.
- All nonblocked requests require human review, even when no match is found.
- FastAPI Swagger UI, input validation, unit/API tests and CI HTTP smoke checks.

## Quick start

Python 3.11 or later.

```bash
git clone https://github.com/HardikPaghdar/ai-enterprise-data-privacy-gateway.git
cd ai-enterprise-data-privacy-gateway
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m pytest -q
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000/docs or use another terminal:

```bash
curl -fsS -H 'Content-Type: application/json' -d @examples/request.json http://127.0.0.1:8000/api/inspect
```

Expected response:

```json
{
  "decision": "review_required",
  "sanitized_text": "Contact [EMAIL_001] about account: [ACCOUNT_001]",
  "audit": {
    "policy": "redact",
    "counts": {"EMAIL": 1, "ACCOUNT": 1},
    "provider_called": false
  },
  "warning": "Limited pattern coverage; human review required before forwarding."
}
```

Use policy "block" to suppress the sanitized text when a supported pattern is detected.

## Docker (configuration supplied; build not independently verified)

```bash
docker build -t privacy-gateway .
docker run --rm -p 127.0.0.1:8000:8000 privacy-gateway
```

## Project structure

- app/main.py — API and deterministic pattern inspection
- tests/test_api.py — redaction, block, repeated matches and validation
- examples/request.json — synthetic request
- docs/ — architecture and business case
- .github/workflows/ci.yml — Python 3.11/3.12 tests and runtime smoke checks

## Limitations and roadmap

Do not submit real confidential data or expose the service publicly. Regex coverage is deliberately narrow: names, addresses, secrets, other phone formats and many identifiers are not detected. No Presidio, database, actual LLM provider, persistent logs or browser dashboard is implemented. Planned improvements include broader detection, labeled evaluation datasets, authentication, protected audit storage and reviewed provider integration. CI status is available above.

[Related agent governance demo](https://github.com/HardikPaghdar/ai-agent-sandbox-governance)
