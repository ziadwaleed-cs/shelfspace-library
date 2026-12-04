from datetime import date, timedelta
import uuid
from models import Copy, Loan, BookNotFoundError, NoCopyAvailableError, LoanNotFoundError, LoanAlreadyReturnedError

class LibraryService:
    def __init__(self, book_repo, copy_repo, loan_repo):
        self._book_repo = book_repo
        self._copy_repo = copy_repo
        self._loan_repo = loan_repo

    def checkout(self, isbn: str, borrower_name: str, today: date | None = None):
        use_date = today or date.today()
        book = self._book_repo.get(isbn)
        if book is None:
            raise BookNotFoundError(f"Book {isbn} not found")

        available = None
        for c in self._copy_repo.list():
            if c.book.isbn == isbn and c.is_available:
                available = c
                break
        if available is None:
            raise NoCopyAvailableError(f"No copy available for {isbn}")

        available.is_available = False
        loan = Loan(
            loan_id=str(uuid.uuid4())[:8],
            copy=available,
            borrower_name=borrower_name,
            due_date=use_date + timedelta(days=14),
            returned=False
        )
        self._loan_repo.add(loan)
        return loan

    def return_copy(self, loan_id: str):
        loan = self._loan_repo.get(loan_id)
        if loan is None:
            raise LoanNotFoundError(f"Loan {loan_id} not found")
        if loan.returned:
            raise LoanAlreadyReturnedError(f"Loan {loan_id} already returned")
        loan.returned = True
        loan.copy.is_available = True
        return loan

    def list_overdue(self, today: date):
        return [l for l in self._loan_repo.list() if not l.returned and l.due_date < today]
    def search_books(self, query: str):
        q = query.lower().strip()
        if not q:
            return self._book_repo.list()

        scored = []
        for b in self._book_repo.list():
            score = 0
            if b.title.lower() == q:
                score += 10
            if q in b.title.lower():
                score += 5
            if q in b.author.lower():
                score += 3
            if score > 0:
                scored.append((score, b))

        scored.sort(key=lambda x: x[0], reverse=True)
        return [b for _, b in scored[:10]] 