from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)

def test_redaction():
    response = client.post("/api/inspect", json={"text":"Email jane@example.com; account: 123456789; phone +1 555 123 4567"})
    assert response.status_code == 200
    data = response.json()
    assert data["sanitized_text"] == "Email [EMAIL_001]; account: [ACCOUNT_001]; phone [PHONE_001]"
    assert data["audit"]["counts"] == {"EMAIL":1,"ACCOUNT":1,"PHONE":1}
    assert not data["audit"]["provider_called"]

def test_block():
    data = client.post("/api/inspect", json={"text":"jane@example.com","policy":"block"}).json()
    assert data["decision"] == "blocked"
    assert data["sanitized_text"] is None

def test_no_match_requires_review():
    assert client.post("/api/inspect",json={"text":"Jane Smith"}).json()["decision"] == "review_required"

def test_invalid_policy():
    assert client.post("/api/inspect",json={"text":"hello","policy":"allow"}).status_code == 422

def test_repeated_email():
    data = client.post("/api/inspect",json={"text":"a@example.com b@example.com"}).json()
    assert data["sanitized_text"] == "[EMAIL_001] [EMAIL_002]"
