from dataclasses import dataclass
from datetime import date

class BookNotFoundError(Exception):
    pass

class NoCopyAvailableError(Exception):
    pass

class LoanNotFoundError(Exception):
    pass

class LoanAlreadyReturnedError(Exception):
    pass

@dataclass
class Book:
    title: str
    author: str
    isbn: str
    year: int = 0

@dataclass
class Copy:
    copy_id: str
    book: Book
    is_available: bool = True

@dataclass
class Loan:
    loan_id: str
    copy: Copy
    borrower_name: str
    due_date: date
    returned: bool = False 