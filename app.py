import os
import sqlite3
from flask import Flask, render_template, request, redirect, url_for, session, jsonify

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'queueLessSecret123')

DATABASE = os.path.join(app.root_path, 'database.db')
PORT = int(os.environ.get('PORT', 5000))

def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    db = get_db()
    cursor = db.cursor()
    
    cursor.execute('''CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL
    )''')
    
    cursor.execute('''CREATE TABLE IF NOT EXISTS queue (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        token_number TEXT NOT NULL,
        service_type TEXT NOT NULL,
        status TEXT DEFAULT 'waiting',
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
    )''')
    
    db.commit()
    db.close()

@app.route('/')
def index():
    return '<h1>Welcome to QueueLess!</h1><a href="/join">Join Queue</a>'

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        db = get_db()
        cursor = db.cursor()
        try:
            cursor.execute('INSERT INTO users (username, password) VALUES (?, ?)', (username, password))
            db.commit()
            session['username'] = username
            return redirect(url_for('join'))
        except:
            return '<p>Username already exists</p>'
        finally:
            db.close()
    return '<form method="POST"><input name="username" required><input name="password" type="password" required><button>Sign Up</button></form>'

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        db = get_db()
        cursor = db.cursor()
        cursor.execute('SELECT * FROM users WHERE username = ? AND password = ?', (username, password))
        user = cursor.fetchone()
        db.close()
        if user:
            session['username'] = username
            return redirect(url_for('join'))
        return '<p>Invalid credentials</p>'
    return '<form method="POST"><input name="username" required><input name="password" type="password" required><button>Login</button></form>'

@app.route('/logout')
def logout():
    session.pop('username', None)
    return redirect(url_for('index'))

@app.route('/join')
def join():
    if 'username' not in session:
        return redirect(url_for('login'))
    return '<h1>Join Queue</h1><form method="POST" action="/join_queue"><select name="service_type"><option>General</option><option>Priority</option><option>Emergency</option></select><button>Join</button></form>'

@app.route('/admin')
def admin():
    return '<h1>Admin Dashboard</h1><button onclick="fetch(\'/next\', {method: \'POST\'})">Call Next</button>'

@app.route('/about')
def about():
    return '<h1>About QueueLess</h1>'

@app.route('/future')
def future():
    return '<h1>Future Vision</h1>'

@app.route('/join_queue', methods=['POST'])
def join_queue():
    name = request.form.get('name') or session.get('username', 'Guest')
    service_type = request.form.get('service_type', 'General')
    db = get_db()
    cursor = db.cursor()
    cursor.execute('SELECT COUNT(*) FROM queue')
    count = cursor.fetchone()[0]
    token = f'Q{101 + count}'
    cursor.execute('INSERT INTO queue (name, token_number, service_type, status) VALUES (?, ?, ?, ?)', 
                   (name, token, service_type, 'waiting'))
    db.commit()
    db.close()
    return jsonify({'token': token})

@app.route('/queue_status')
def queue_status():
    db = get_db()
    cursor = db.cursor()
    cursor.execute('''SELECT * FROM queue WHERE status != 'done' 
                      ORDER BY CASE service_type WHEN 'Emergency' THEN 0 WHEN 'Priority' THEN 1 ELSE 2 END, timestamp''')
    queue_items = cursor.fetchall()
    db.close()
    result = []
    for idx, item in enumerate(queue_items, 1):
        result.append({
            'token': item['token_number'],
            'name': item['name'],
            'service_type': item['service_type'],
            'status': item['status'],
            'position': idx,
            'estimated_time': idx * 2
        })
    return jsonify(result)

@app.route('/next', methods=['POST'])
def next_customer():
    db = get_db()
    cursor = db.cursor()
    cursor.execute('''SELECT * FROM queue WHERE status = 'waiting' 
                      ORDER BY CASE service_type WHEN 'Emergency' THEN 0 WHEN 'Priority' THEN 1 ELSE 2 END, timestamp LIMIT 1''')
    customer = cursor.fetchone()
    if customer:
        cursor.execute('UPDATE queue SET status = ? WHERE id = ?', ('serving', customer['id']))
        db.commit()
        db.close()
        return jsonify({'token': customer['token_number']})
    db.close()
    return jsonify({'error': 'No one in queue'}), 404

@app.route('/remove', methods=['POST'])
def remove_from_queue():
    token = request.form.get('token')
    db = get_db()
    cursor = db.cursor()
    cursor.execute('UPDATE queue SET status = ? WHERE token_number = ?', ('done', token))
    db.commit()
    db.close()
    return jsonify({'success': True})

if __name__ == '__main__':
    init_db()
    app.run(host='0.0.0.0', port=PORT, debug=False)
