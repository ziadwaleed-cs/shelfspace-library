from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_checkout_success():
    r = client.post("/checkout", json={"isbn": "9780201616224", "borrower_name": "Ziad"})
    assert r.status_code == 200
    data = r.json()
    assert data["isbn"] == "9780201616224"
    assert "loan_id" in data

def test_checkout_no_copies_409():
    # Clean Code has only 1 available copy
    isbn = "9780132350884"
    r1 = client.post("/checkout", json={"isbn": isbn, "borrower_name": "A"})
    assert r1.status_code == 200
    # Second checkout should fail - no copies left
    r2 = client.post("/checkout", json={"isbn": isbn, "borrower_name": "B"})
    assert r2.status_code == 409

def test_get_unknown_loan_404():
    r = client.get("/loans/does-not-exist-123")
    assert r.status_code == 404

def test_search_ordered():
    r = client.get("/books/search", params={"q": "Clean Code"})
    assert r.status_code == 200
    results = r.json()
    assert len(results) > 0
    # Exact match should be first
    assert results[0]["title"] == "Clean Code" 