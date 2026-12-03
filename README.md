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
## Week 2 - API & Search

### Run the app
```bash
uvicorn main:app --reload 
```
Docs: http://127.0.0.1:8000/docs

### Run tests
```bash
py -m pytest -q
``` 

### API Endpoints

**GET /books**
List all books with pagination.
```
GET /books?skip=0&limit=10
GET /books?skip=10&limit=10
```

**GET /books/{id}**
Get a single book by ID. 
GET /books/1
**POST /books**
Create a new book. 

{
 "title":"Dune",
 "author":"Frank Herbert",
 "year":1965   
}

**PUT /books/{id}**
Update a book by ID. 

{
 "title":"Dune",
 "author":"Frank Herbert",
 "year":1965   
}

**DELETE /books/{id}**
Delete a book by ID. 

DELETE /books/1