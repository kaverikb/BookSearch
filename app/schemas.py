from typing import List, Optional

class Author:
    def __init__(self, name, birth_year=None, death_year=None):
        self.name = name
        self.birth_year = birth_year
        self.death_year = death_year

class Format:
    def __init__(self, mime_type, url):
        self.mime_type = mime_type
        self.url = url

class Book:
    def __init__(self, id, title, authors, languages, subjects, bookshelves, formats, download_count):
        self.id = id
        self.title = title
        self.authors = authors
        self.languages = languages
        self.subjects = subjects
        self.bookshelves = bookshelves
        self.formats = formats
        self.download_count = download_count