from datetime import date
import pytest
from models import Book, Copy, NoCopyAvailableError, LoanNotFoundError, LoanAlreadyReturnedError
from store import BookRepository, CopyRepository, LoanRepository
from library_service import LibraryService

def build_service():
    book_repo = BookRepository()
    copy_repo = CopyRepository()
    loan_repo = LoanRepository()
    book = Book(title="Clean Code", author="Robert Martin", isbn="123")
    book_repo.add(book)
    copy = Copy(copy_id="c1", book=book)
    copy_repo.add(copy)
    service = LibraryService(book_repo, copy_repo, loan_repo)
    return service, book, copy

def test_checkout_success():
    service, _, _ = build_service()
    loan = service.checkout("123", "Ziad", today=date(2026, 1, 1))
    assert loan.due_date == date(2026, 1, 15)
    assert loan.copy.is_available is False

def test_checkout_no_copies():
    service, _, _ = build_service()
    service.checkout("123", "Ziad")
    with pytest.raises(NoCopyAvailableError):
        service.checkout("123", "Omar")

def test_return_success():
    service, _, _ = build_service()
    loan = service.checkout("123", "Ziad")
    returned = service.return_copy(loan.loan_id)
    assert returned.returned is True
    assert returned.copy.is_available is True

def test_return_twice():
    service, _, _ = build_service()
    loan = service.checkout("123", "Ziad")
    service.return_copy(loan.loan_id)
    with pytest.raises(LoanAlreadyReturnedError):
        service.return_copy(loan.loan_id)

def test_return_bad_id():
    service, _, _ = build_service()
    with pytest.raises(LoanNotFoundError):
        service.return_copy("bad-id")

def test_list_overdue():
    service, _, _ = build_service()
    loan = service.checkout("123", "Ziad", today=date(2026, 1, 1))
    assert len(service.list_overdue(date(2026, 1, 20))) == 1
    assert len(service.list_overdue(date(2026, 1, 10))) == 0 