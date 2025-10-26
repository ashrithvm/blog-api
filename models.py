import sqlite3


DATABASE='blog.db'

def get_db():
    conn=sqlite3.connect(DATABASE)
    conn.row_factory=sqlite3.Row
    return conn

def init_db():
    conn=get_db()
    cursor=conn.cursor()

    cursor.execute(
        '''
        CREATE TABLE IF NOT EXISTS posts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            content TEXT NOT NULL,
            category TEXT NOT NULL,
            tags TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        '''
    )

    conn.commit()
    conn.close()

def dict_from_row(row):
    return {
        'id':row['id'],
        'title':row['title'],
        'content':row['content'],
        'category':row['category'],
        'tags':row['tags'],
        'createdAt':row['created_at'],
        'updatedAt':row['updated_at']
    }