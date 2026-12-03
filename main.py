from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel
from datetime import date
from models import Book, Copy
from store import BookRepository, CopyRepository, LoanRepository
from library_service import LibraryService, NoCopyAvailableError, LoanNotFoundError, BookNotFoundError
from search import search_books, list_available_books

app = FastAPI(title="ShelfSpace API")

book_repo = BookRepository()
copy_repo = CopyRepository()
loan_repo = LoanRepository()
service = LibraryService(book_repo, copy_repo, loan_repo)

def seed():
    books_data = [
        ("Clean Code", "Robert Martin", "9780132350884"),
        ("The Pragmatic Programmer", "David Thomas", "9780201616224"),
        ("Design Patterns", "Erich Gamma", "9780201633610"),
        ("Refactoring", "Martin Fowler", "9780201485677"),
        ("Clean Architecture", "Robert Martin", "9780134494166"),
        ("Code Complete", "Steve McConnell", "9780735619678"),
        ("The Mythical Man-Month", "Frederick Brooks", "9780201835953"),
        ("Introduction to Algorithms", "Thomas Cormen", "9780262033848"),
        ("Structure and Interpretation of Computer Programs", "Harold Abelson", "9780262011532"),
        ("You Don't Know JS", "Kyle Simpson", "9781491904244"),
        ("Python Crash Course", "Eric Matthes", "9781593279288"),
        ("Automate the Boring Stuff", "Al Sweigart", "9781593275990"),
        ("Fluent Python", "Luciano Ramalho", "9781491946008"),
        ("Effective Java", "Joshua Bloch", "9780134685991"),
        ("Head First Design Patterns", "Eric Freeman", "9780596007126"),
        ("The Clean Coder", "Robert Martin", "9780137081073"),
        ("Working Effectively with Legacy Code", "Michael Feathers", "9780131177055"),
        ("Domain-Driven Design", "Eric Evans", "9780321125217"),
        ("Test Driven Development", "Kent Beck", "9780321146533"),
        ("The Art of Computer Programming", "Donald Knuth", "9780201896831"),
    ]
    for i, (title, author, isbn) in enumerate(books_data, start=1):
        b = Book(title, author, isbn)
        book_repo.add(b)
        # 2 copies for each book
        copy_repo.add(Copy(f"C{i}-1", b, True))
        copy_repo.add(Copy(f"C{i}-2", b, True))
    # Make Clean Code have 1 available / 1 borrowed to keep old behaviour
    # Find second copy of Clean Code and mark unavailable
    for c in copy_repo.list():
        if c.book.isbn == "9780132350884" and c.copy_id == "C1-2":
            c.is_available = False

seed()

def copies_for(isbn: str):
    return [c for c in copy_repo.list() if c.book.isbn == isbn]

class CheckoutRequest(BaseModel):
    isbn: str
    borrower_name: str

@app.get("/books")
def get_books(
    q: str = "",
    available_only: bool = False,
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    sort_by: str = Query("title",pattern="^(title|author|isbn)$"),
    sort_order: str = Query("asc",pattern="^(asc|desc)$"),
):
    if available_only:
        books = list_available_books(book_repo, copy_repo)
        if q:
            all_matched = search_books(book_repo, q)
            matched_isbns = {b.isbn for b in all_matched}
            books = [b for b in books if b.isbn in matched_isbns]
    else:
        books = search_books(book_repo, q)
    reverse = sort_order == "desc"
    books = sorted(books, key=lambda b: getattr(b, sort_by), reverse=reverse)    
    start = (page - 1) * page_size
    books = books[start:start + page_size]   
    return [
        {
            "title": b.title,
            "author": b.author,
            "isbn": b.isbn,
            "available_copies": sum(1 for c in copies_for(b.isbn) if c.is_available),
            "total_copies": len(copies_for(b.isbn))
        } for b in books
    ]

# MUST be before /books/{isbn} or FastAPI will treat "search" as isbn
@app.get("/books/search")
def search_endpoint(q: str = "", available_only: bool = False):
    return get_books(q=q, available_only=available_only)

@app.get("/books/{isbn}")
def get_book(isbn: str):
    book = book_repo.get(isbn)
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    copies = copies_for(isbn)
    return {
        "title": book.title,
        "author": book.author,
        "isbn": book.isbn,
        "copies": [{"copy_id": c.copy_id, "is_available": c.is_available} for c in copies]
    }

def _do_checkout(req: CheckoutRequest):
    try:
        loan = service.checkout(req.isbn, req.borrower_name, today=date.today())
        return {
            "loan_id": loan.loan_id,
            "isbn": req.isbn,
            "borrower_name": loan.borrower_name,
            "due_date": str(loan.due_date),
            "copy_id": loan.copy.copy_id
        }
    except BookNotFoundError:
        raise HTTPException(status_code=404, detail="Book not found")
    except NoCopyAvailableError:
        raise HTTPException(status_code=409, detail="No copy available")

def _do_return(loan_id: str):
    try:
        loan = service.return_copy(loan_id)
        return {"loan_id": loan.loan_id, "returned": True, "copy_id": loan.copy.copy_id}
    except LoanNotFoundError:
        raise HTTPException(status_code=404, detail="Loan not found or already returned")

# PDF endpoints
@app.post("/checkout")
def checkout_pdf(req: CheckoutRequest):
    return _do_checkout(req)

@app.post("/return/{loan_id}")
def return_pdf(loan_id: str):
    return _do_return(loan_id)

# Old endpoints - keep for old tests
@app.post("/loans")
def checkout(req: CheckoutRequest):
    return _do_checkout(req)

@app.post("/loans/{loan_id}/return")
def return_loan(loan_id: str):
    return _do_return(loan_id)

@app.get("/loans/overdue")
def overdue():
    overdue_loans = service.list_overdue(date.today())
    return [
        {"loan_id": l.loan_id, "borrower_name": l.borrower_name, "due_date": str(l.due_date), "isbn": l.copy.book.isbn}
        for l in overdue_loans
    ]

@app.get("/loans/{loan_id}")
def get_loan(loan_id: str):
    # Try common repo methods
    loan = None
    if hasattr(loan_repo, "get"):
        try:
            loan = loan_repo.get(loan_id)
        except Exception:
            loan = None
    if not loan and hasattr(loan_repo, "list"):
        for l in loan_repo.list():
            if l.loan_id == loan_id:
                loan = l
                break
    if not loan:
        raise HTTPException(status_code=404, detail="Loan not found")
    return {
        "loan_id": loan.loan_id,
        "isbn": loan.copy.book.isbn,
        "borrower_name": loan.borrower_name,
        "due_date": str(loan.due_date),
        "copy_id": loan.copy.copy_id
    } 
