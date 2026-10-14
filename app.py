from flask import Flask, render_template, abort, redirect, url_for, request
from models import get_db, init_db

app = Flask(__name__)

def get_menu():
    """Загружает меню из базы данных"""
    db = get_db()
    menu_items = db.execute('''
        SELECT slug, title, menu_category, sort_order 
        FROM articles 
        WHERE menu_category IS NOT NULL AND is_published = 1
        ORDER BY menu_category, sort_order
    ''').fetchall()
    
    # Группировка по категориям
    menu = {}
    for item in menu_items:
        category = item['menu_category']
        if category not in menu:
            menu[category] = []
        menu[category].append({
            'slug': item['slug'],
            'title': item['title']
        })
    return menu

@app.route('/')
def index():
    # Загрузка статьи со slug = 'index' или 'main'
    db = get_db()
    article = db.execute('SELECT * FROM articles WHERE slug = ? AND is_published = 1', ('index',)).fetchone()
    menu = get_menu()
    return render_template('page.html', article=article, menu=menu)

@app.route('/search')
def search():
    query = request.args.get('q', '').strip()
    
    if not query:
        # Если запрос пустой, показывать главную
        return redirect(url_for('index'))
    
    db = get_db()
    
    # Поиск по статьям
    articles = db.execute('''
        SELECT slug, title, page_type, 
               substr(content, 1, 300) as preview,
               CASE 
                   WHEN title LIKE ? THEN 3
                   WHEN content LIKE ? THEN 1
                   ELSE 0
               END as relevance
        FROM articles 
        WHERE (title LIKE ? OR content LIKE ?) AND is_published = 1
        ORDER BY relevance DESC, sort_order
    ''', (f'%{query}%', f'%{query}%', f'%{query}%', f'%{query}%')).fetchall()
    
    menu = get_menu()
    
    return render_template('search_results.html', 
                          query=query, 
                          articles=articles,
                          menu=menu)

@app.route('/page/<slug>')
def page(slug):
    db = get_db()
    article = db.execute('SELECT * FROM articles WHERE slug = ? AND is_published = 1', (slug,)).fetchone()
    
    if not article:
        abort(404)
    
    menu = get_menu()
    
    # Выбор шаблона в зависимости от типа страницы
    if article['page_type'] == 'tables':
        return render_template('tables_page.html', article=article, menu=menu)
    else:
        return render_template('page.html', article=article, menu=menu)

@app.errorhandler(404)
def page_not_found(e):
    return render_template('404.html'), 404

if __name__ == '__main__':
    with app.app_context():
        init_db(app)
    app.run(debug=True)