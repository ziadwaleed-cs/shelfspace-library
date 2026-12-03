from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_search_by_title():
    r = client.get("/books?q=clean")
    assert r.status_code == 200
    assert len(r.json()) >= 1
    assert r.json()[0]["title"] == "Clean Code"

def test_search_ranking_title_beats_author():
    r = client.get("/books?q=pragmatic")
    assert r.json()[0]["title"] == "The Pragmatic Programmer"

def test_search_no_query_returns_all():
    r = client.get("/books")
    assert len(r.json()) == 20

def test_available_only():
    r = client.get("/books?available_only=true")
    assert all(b["available_copies"] > 0 for b in r.json())

def test_get_book_by_isbn():
    r = client.get("/books/9780132350884")
    assert r.status_code == 200
    assert r.json()["title"] == "Clean Code"

def test_get_book_not_found():
    r = client.get("/books/000")
    assert r.status_code == 404

def test_checkout_and_return_flow():
    r = client.post("/loans", json={"isbn": "9780201616224", "borrower_name": "Ziad"})
    assert r.status_code == 200
    loan_id = r.json()["loan_id"]
    r2 = client.post(f"/loans/{loan_id}/return")
    assert r2.status_code == 200
    assert r2.json()["returned"] is True

def test_checkout_no_copy_returns_409():
    client.post("/loans", json={"isbn": "9780201633610", "borrower_name": "A"})
    client.post("/loans", json={"isbn": "9780201633610", "borrower_name": "B"})
    r =client.post("/loans", json={"isbn": "9780201633610", "borrower_name": "c"})
    assert r.status_code == 409 