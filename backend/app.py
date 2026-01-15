from flask import Flask, jsonify, request, render_template
from flask_cors import CORS
from database import init_db, get_db_connection

app = Flask(__name__)
CORS(app)

# Initialize database when app starts
with app.app_context():
    init_db()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/authors', methods=['GET', 'POST'])
def authors():
    conn = get_db_connection()
    
    if request.method == 'POST':
        data = request.json
        conn.execute(
            'INSERT INTO authors (name, country) VALUES (?, ?)',
            (data['name'], data['country'])
        )
        conn.commit()
        conn.close()
        return jsonify({'message': 'Author created'}), 201
    
    authors = conn.execute('SELECT * FROM authors').fetchall()
    conn.close()
    return jsonify([dict(row) for row in authors])

@app.route('/books', methods=['GET', 'POST'])
def books():
    conn = get_db_connection()
    
    if request.method == 'POST':
        data = request.json
        conn.execute(
            'INSERT INTO books (title, author_id, year) VALUES (?, ?, ?)',
            (data['title'], data['author_id'], data['year'])
        )
        conn.commit()
        conn.close()
        return jsonify({'message': 'Book created'}), 201
    
    books = conn.execute(
        'SELECT books.*, authors.name as author_name FROM books '
        'JOIN authors ON books.author_id = authors.id'
    ).fetchall()
    conn.close()
    return jsonify([dict(row) for row in books])

@app.route('/authors/<int:author_id>/books', methods=['GET'])
def author_books(author_id):
    conn = get_db_connection()
    books = conn.execute(
        'SELECT * FROM books WHERE author_id = ?', (author_id,)
    ).fetchall()
    conn.close()
    return jsonify([dict(row) for row in books])

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
