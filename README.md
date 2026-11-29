# ShelfSpace: Library Lending Service - Week 1

Core domain model and in-memory service for a library lending system.

## Module Layout
- `models.py` - dataclasses: Book, Copy, Loan + custom exceptions
- `store.py` - in-memory repositories: BookRepository, CopyRepository, LoanRepository
- `library_service.py` - LibraryService with checkout / return / list_overdue business rules
- `test_library_service.py` - pytest suite for happy paths and error paths

## How to run tests
pip install pytest
pytest -v 