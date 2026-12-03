from typing import List
from models import Book
from store import BookRepository, CopyRepository

def search_books(book_repo: BookRepository, query: str) -> List[Book]:
    if not query or not query.strip():
        return book_repo.list()
   
    q = query.lower().strip()
    scored = []
    for book in book_repo.list():
        title = book.title.lower()
        author = book.author.lower()
        score = 0
        if q in title:
            score += 10
            if title.startswith(q):
                score += 5
        if q in author:
            score += 5
        if q in book.isbn.lower():
            score += 8
       
        if score > 0:
            scored.append((score, book))
   
    scored.sort(key=lambda x: x[0], reverse=True)
    return [b for _, b in scored]

def list_available_books(book_repo: BookRepository, copy_repo: CopyRepository) -> List[Book]:
    result = []
    for book in book_repo.list():
        copies = [c for c in copy_repo.list() if c.book.isbn == book.isbn]
        if any(c.is_available for c in copies):
            result.append(book)
    return result 