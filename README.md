# ShelfSpace: Library Lending Service - Week 2

## Overview
ShelfSpace is a small library lending service that manages books, physical copies, and loans. This repository implements a clean in-memory domain model in Python, with services for checkout, return, overdue detection, and search. This iteration adds a FastAPI web layer on top of the service, exposing REST endpoints for books, copies, and loans, with pagination, sorting, and search.

## Features
- Manage books and physical copies
- Checkout and return copies with business rules enforced
- Search books with ranked results
- List overdue loans and a member's active loans
- REST API with FastAPI
- Pagination and sorting on book listing
- In-memory repositories for fast tests

## Module Layout
- models.py - dataclasses: Book, Copy, Loan + custom exceptions
- store.py - in-memory repositories: BookRepository, CopyRepository, LoanRepository
- library_service.py - LibraryService with checkout / return / list_overdue / search_books
- search.py - search scoring logic
- main.py - FastAPI app
- test_library_service.py - pytest suite for Week 1
- test_api.py - API tests
- test_search_api.py - Search + pagination + sorting tests

## API Endpoints
### Books
POST /books - Create a book
GET /books?q=Clean Code - Search books
GET /books?available_only=true - Only books with available copies
GET /books?page=1&page_size=10 - Pagination
GET /books?sort_by=author&sort_order=asc - Sorting: title, author, year
GET /books/{book_id} - Get a book by ID

### Copies
POST /books/{book_id}/copies - Add a copy to a book
GET /books/{book_id}/copies - List copies of a book

### Loans
POST /loans - Checkout a copy
POST /loans/{loan_id}/return - Return a loan
GET /loans/overdue - List overdue loans
GET /loans?member_id=MEMBER-1 - List a member's active loans

## Data Models
### Book
- id: str
- title: str
- author: str
- isbn: str
- year: int
- total_copies: int
- available_copies: int

### Copy
- id: str
- book_id: str
- status: str - AVAILABLE, ON_LOAN, LOST, DAMAGED

### Loan
- id: str
- copy_id: str
- member_id: str
- checkout_date: date
- due_date: date
- returned_date: date | None

## Business Rules
- A copy must be AVAILABLE to be checked out
- A member can have at most 3 active loans
- A member with overdue loans cannot checkout
- Loan period is 14 days
- Return sets the copy back to AVAILABLE
- Double return raises an error

## Design Decisions
- In-memory repositories: simple, fast tests, no DB setup. Easy to swap for SQL later.
- Service layer holds business rules, API layer only validates input and maps errors to HTTP codes.
- Search is token-based with scoring: exact title match scores highest, then partial title, then author.
- Pagination uses page and page_size with total, page, page_size, total_pages in response.
- Sorting is whitelisted to title, author, year to avoid invalid field errors.

## Running Tests
pytest -q
All 26 tests pass: 14 domain tests + 12 API tests.

## Future Improvements
- Persistent storage with SQLite / Postgres
- Authentication and member management
- Reservations / waitlist
- Fine calculation for overdue loans
- Full-text search with indexing 
