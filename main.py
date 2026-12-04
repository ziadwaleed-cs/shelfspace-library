from fastapi import FastAPI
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
        ("Clean Code", "Robert C. Martin", "9780132350884", 2008),
        ("The Pragmatic Programmer", "Andrew Hunt", "9780201616224", 1999),
        ("Design Patterns", "Erich Gamma", "9780201633610", 1994),
        ("Refactoring", "Martin Fowler", "9780201485677", 1999),
        ("Introduction to Algorithms", "Thomas H. Cormen", "9780262033848", 2009),
        ("Code Complete", "Steve McConnell", "9780735619678", 2004),
        ("Python Crash Course", "Eric Matthes", "9781593279288", 2019),
        ("Automate the Boring Stuff", "Al Sweigart", "9781593275990", 2015),
        ("Effective Python", "Brett Slatkin", "9780134034287", 2015),
        ("Fluent Python", "Luciano Ramalho", "9781491946008", 2015),
        ("Learning Python", "Mark Lutz", "9781449355739", 2013),
        ("Head First Python", "Paul Barry", "9781491919538", 2016),
        ("Think Python", "Allen B. Downey", "9781491939369", 2015),
        ("Python Tricks", "Dan Bader", "9781775093305", 2017),
        ("Deep Learning", "Ian Goodfellow", "9780262035613", 2016),
        ("Clean Architecture", "Robert C. Martin", "9780134494166", 2017),
        ("The Clean Coder", "Robert C. Martin", "9780137081073", 2011),
        ("You Don't Know JS", "Kyle Simpson", "9781491904244", 2015),
        ("Eloquent JavaScript", "Marijn Haverbeke", "9781593279509", 2018),
        ("Python for Data Analysis", "Wes McKinney", "9781098104030", 2022), 

    ]
    for i, (title, author, isbn, year) in enumerate(books_data, start=1):
        b = Book(title, author, isbn, year)
        book_repo.add(b)
        copy_repo.add(Copy(f"C{i}-1", b, True))
        copy_repo.add(Copy(f"C{i}-2", b, True))
    for c in copy_repo.list():
        if c.book.isbn == "9780132350884" and c.copy_id == "C1-2":
            c.is_available = False

seed() 


def copies_for(isbn: str):
    return [c for c in copy_repo.list() if c.book.isbn == isbn]

class CheckoutRequest(BaseModel):
    isbn: str
    borrower_name: str

from fastapi import Query

from fastapi import HTTPException

@app.get("/books")
def get_books(q: str = "", available_only: bool = False, page: int = 1, page_size: int = 10, sort_by: str = "title", sort_order: str = "asc"):
    # validation يدوي عشان يرجع 422 زي التستات
    if page < 1 or page_size < 1 or page_size > 100:
        raise HTTPException(status_code=422, detail="Invalid pagination")
    if sort_by not in ["title", "author", "isbn"]:
        raise HTTPException(status_code=422, detail="Invalid sort_by")
    if sort_order not in ["asc", "desc"]:
        raise HTTPException(status_code=422, detail="Invalid sort_order")

    if q:
        books = service.search_books(q)
    else:
        books = book_repo.list()

    if available_only:
        books = [b for b in books if any(c.is_available and c.book.isbn == b.isbn for c in copy_repo.list())]

    reverse = (sort_order == "desc")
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

@app.get("/books/search")
def search_endpoint(q: str = "", available_only: bool = False, page: int = 1, page_size: int = 10, sort_by: str = "title", sort_order: str = "asc"):
    return get_books(q=q, available_only=available_only, page=page, page_size=page_size, sort_by=sort_by, sort_order=sort_order) 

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
