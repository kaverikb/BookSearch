from fastapi import FastAPI, Query
from typing import List, Optional
from app.database import get_db_connection
from app.schemas import Book, Author, Format

app = FastAPI(title="Gutenberg Books API")

@app.get("/")
def root():
    return {"message": "Welcome to Gutenberg Books API"}

@app.get("/books")
def get_books(
    book_id: Optional[List[int]] = Query(None),
    language: Optional[List[str]] = Query(None),
    mime_type: Optional[List[str]] = Query(None),
    topic: Optional[List[str]] = Query(None),
    author: Optional[List[str]] = Query(None),
    title: Optional[List[str]] = Query(None),
    page: int = Query(1, ge=1)
):
    conn = get_db_connection()
    cur = conn.cursor()
    
    offset = (page - 1) * 25
    
    query = """
        SELECT DISTINCT
            b.id,
            b.gutenberg_id,
            b.title,
            b.download_count
        FROM books_book b
        WHERE 1=1
    """
    
    params = []
    
    if book_id:
        placeholders = ','.join(['%s'] * len(book_id))
        query += f" AND b.gutenberg_id IN ({placeholders})"
        params.extend(book_id)
    
    if language:
        query += """ AND b.id IN (
            SELECT bl.book_id FROM books_book_languages bl
            JOIN books_language l ON bl.language_id = l.id
            WHERE l.code = ANY(%s)
        )"""
        params.append(language)
    
    if mime_type:
        query += """ AND b.id IN (
            SELECT f.book_id FROM books_format f
            WHERE f.mime_type = ANY(%s)
        )"""
        params.append(mime_type)
    
    if topic:
        topic_conditions = []
        for t in topic:
            topic_conditions.append(f"%{t.lower()}%")
        
        query += """ AND (
            b.id IN (
                SELECT bs.book_id FROM books_book_subjects bs
                JOIN books_subject s ON bs.subject_id = s.id
                WHERE """ + " OR ".join(["LOWER(s.name) LIKE %s"] * len(topic)) + """
            ) OR b.id IN (
                SELECT bb.book_id FROM books_book_bookshelves bb
                JOIN books_bookshelf bsh ON bb.bookshelf_id = bsh.id
                WHERE """ + " OR ".join(["LOWER(bsh.name) LIKE %s"] * len(topic)) + """
            )
        )"""
        params.extend(topic_conditions * 2)
    
    if author:
        author_conditions = []
        for a in author:
            author_conditions.append(f"%{a.lower()}%")
        
        query += """ AND b.id IN (
            SELECT ba.book_id FROM books_book_authors ba
            JOIN books_author au ON ba.author_id = au.id
            WHERE """ + " OR ".join(["LOWER(au.name) LIKE %s"] * len(author)) + """
        )"""
        params.extend(author_conditions)
    
    if title:
        title_conditions = []
        for t in title:
            title_conditions.append(f"%{t.lower()}%")
        
        query += " AND (" + " OR ".join(["LOWER(b.title) LIKE %s"] * len(title)) + ")"
        params.extend(title_conditions)
    
    count_query = f"SELECT COUNT(*) as total FROM ({query}) as subquery"
    cur.execute(count_query, params)
    total_count = cur.fetchone()['total']
    
    query += " ORDER BY b.download_count DESC LIMIT 25 OFFSET %s"
    params.append(offset)
    
    cur.execute(query, params)
    books = cur.fetchall()
    
    result = []
    for book in books:
        book_id = book['id']
        
        cur.execute("""
            SELECT a.name, a.birth_year, a.death_year
            FROM books_author a
            JOIN books_book_authors ba ON a.id = ba.author_id
            WHERE ba.book_id = %s
        """, (book_id,))
        authors = [Author(**a).__dict__ for a in cur.fetchall()]
        
        cur.execute("""
            SELECT l.code
            FROM books_language l
            JOIN books_book_languages bl ON l.id = bl.language_id
            WHERE bl.book_id = %s
        """, (book_id,))
        languages = [row['code'] for row in cur.fetchall()]
        
        cur.execute("""
            SELECT s.name
            FROM books_subject s
            JOIN books_book_subjects bs ON s.id = bs.subject_id
            WHERE bs.book_id = %s
        """, (book_id,))
        subjects = [row['name'] for row in cur.fetchall()]
        
        cur.execute("""
            SELECT b.name
            FROM books_bookshelf b
            JOIN books_book_bookshelves bb ON b.id = bb.bookshelf_id
            WHERE bb.book_id = %s
        """, (book_id,))
        bookshelves = [row['name'] for row in cur.fetchall()]
        
        cur.execute("""
            SELECT mime_type, url
            FROM books_format
            WHERE book_id = %s
        """, (book_id,))
        formats = [Format(**f).__dict__ for f in cur.fetchall()]
        
        book_obj = Book(
            id=book['gutenberg_id'],
            title=book['title'],
            authors=authors,
            languages=languages,
            subjects=subjects,
            bookshelves=bookshelves,
            formats=formats,
            download_count=book['download_count']
        ).__dict__
        
        result.append(book_obj)
    
    cur.close()
    conn.close()
    
    return {
        "count": total_count,
        "results": result
    }