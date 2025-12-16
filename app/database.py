import psycopg2
from psycopg2.extras import RealDictCursor
import os
def get_db_connection():

    database_url = os.getenv('DATABASE_URL')

    if database_url:
        conn = psycopg2.connect(database_url, cursor_factory=RealDictCursor)
    else:
        conn = psycopg2.connect(

            host="localhost",
            database="gutenberg_db",
            user="postgres",
            password="root",
            cursor_factory=RealDictCursor

        )
    return conn