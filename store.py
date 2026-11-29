from models import Book, Copy, Loan
class BookRepository:
    def __init__(self):
        self._books: dict[str, Book] = {}
    def add(self, book: Book):
        self._books[book.isbn] = book
    def get(self, isbn: str):
        return self._books.get(isbn)
    def list(self):
        return list(self._books.values())

class CopyRepository:
    def __init__(self):
        self._copies: dict[str, Copy] = {}
    def add(self, copy: Copy):
        self._copies[copy.copy_id] = copy
    def get(self, copy_id: str):
        return self._copies.get(copy_id)
    def list(self):
        return list(self._copies.values())

class LoanRepository:
    def __init__(self):
        self._loans: dict[str, Loan] = {}
    def add(self, loan: Loan):
        self._loans[loan.loan_id] = loan
    def get(self, loan_id: str):
        return self._loans.get(loan_id)
    def list(self):
        return list(self._loans.values()) 