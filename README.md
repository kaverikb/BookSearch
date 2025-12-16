# Gutenberg Books API

A REST API to search and filter books from Project Gutenberg.

## Setup

1. Install dependencies:
```
pip install -r requirements.txt
```

2. Make sure PostgreSQL is running with gutenberg_db database

3. Update database password in app/database.py

4. Run the API:
```
uvicorn app.main:app --reload
```

5. Access API at: http://localhost:8000

## API Endpoints

### GET /books

Search books with filters:

- book_id: Filter by Gutenberg ID
- language: Filter by language code (en, fr, etc)
- mime_type: Filter by format
- topic: Search in subjects and bookshelves
- author: Search by author name
- title: Search by book title
- page: Page number (default 1, 25 books per page)

Example: http://localhost:8000/books?language=en&topic=child&page=1