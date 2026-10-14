import sqlite3
from flask import g

DATABASE = 'database.db'

def get_db():
    """Подключение к базе данных"""
    db = getattr(g, '_database', None)
    if db is None:
        db = g._database = sqlite3.connect(DATABASE)
        db.row_factory = sqlite3.Row
    return db

def init_db(app):
    """Создание таблиц при первом запуске"""
    with app.app_context():
        db = get_db()
        cursor = db.cursor()
        # Таблица для статей (с поддержкой разных типов)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS articles (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                slug TEXT UNIQUE NOT NULL,
                title TEXT NOT NULL,
                page_type TEXT DEFAULT 'text',
                content TEXT,
                menu_category TEXT,
                sort_order INTEGER DEFAULT 0,
                parent_id INTEGER DEFAULT NULL,
                is_published INTEGER DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        # Таблица для словаря (отдельно, особая структура)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS dictionary (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                word TEXT NOT NULL,
                translation TEXT NOT NULL,
                part_of_speech TEXT,
                letter TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')  
        db.commit()
        print("Таблицы успешно созданы!")