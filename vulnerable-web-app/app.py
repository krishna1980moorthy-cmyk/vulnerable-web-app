from flask import Flask, request, render_template, redirect, url_for, session, make_response
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash
import time

app = Flask(__name__)
# INTENTIONALLY VULNERABLE: Hardcoded, easily guessable secret key
app.secret_key = 'super_secret_key' 

# Simple in-memory rate limiting dictionary for the secure implementation demonstration
login_attempts = {}

def get_db_connection():
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password') # Vulnerable: Stored as plaintext
        email = request.form.get('email')
        profile_info = request.form.get('profile_info', 'New user profile')
        
        conn = get_db_connection()
        try:
            # INTENTIONALLY VULNERABLE: Not hashing password
            conn.execute("INSERT INTO users (username, password, email, profile_info) VALUES (?, ?, ?, ?)",
                         (username, password, email, profile_info))
            conn.commit()
            return redirect(url_for('login'))
        except sqlite3.IntegrityError:
            return "Username already exists."
            
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username', '')
        password = request.form.get('password', '')
        
        # --- SECURE VERSION (Rate Limiting) ---
        # ip = request.remote_addr
        # current_time = time.time()
        # if ip in login_attempts:
        #     if current_time - login_attempts[ip]['time'] < 60 and login_attempts[ip]['count'] >= 5:
        #         return "Too many failed attempts. Please try again later.", 429
        
        conn = get_db_connection()
        
        # -------------------------------------------------------------
        # INTENTIONALLY VULNERABLE - SQL INJECTION & WEAK AUTHENTICATION
        # -------------------------------------------------------------
        query = f"SELECT * FROM users WHERE username = '{username}' AND password = '{password}'"
        
        try:
            user = conn.execute(query).fetchone()
        except sqlite3.Error as e:
            return f"Database Error (SQLi Confirmation): {e}"
            
        # -------------------------------------------------------------
        # SECURE VERSION:
        # query = "SELECT * FROM users WHERE username = ?"
        # user = conn.execute(query, (username,)).fetchone()
        # if user and check_password_hash(user['password'], password): 
        # -------------------------------------------------------------
        
        if user:
            session['user_id'] = user['id']
            session['username'] = user['username']
            # Secure version would reset rate limit here
            return redirect(url_for('profile', user_id=user['id']))
        else:
            # Secure version would increment rate limit counter here
            return "Login Failed. Invalid credentials."
            
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

@app.route('/profile/<int:user_id>')
def profile(user_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
        
    conn = get_db_connection()
    
    # -------------------------------------------------------------
    # INTENTIONALLY VULNERABLE - IDOR (Insecure Direct Object Reference)
    # -------------------------------------------------------------
    user = conn.execute('SELECT * FROM users WHERE id = ?', (user_id,)).fetchone()
    
    # -------------------------------------------------------------
    # SECURE VERSION:
    # if session['user_id'] != user_id:
    #     return "Unauthorized: You can only view your own profile!", 403
    # user = conn.execute('SELECT * FROM users WHERE id = ?', (session['user_id'],)).fetchone()
    # -------------------------------------------------------------
    
    if user:
        return render_template('profile.html', user=user)
    return "User not found", 404

@app.route('/search')
def search():
    query = request.args.get('q', '')
    conn = get_db_connection()
    
    results = []
    if query:
        # -------------------------------------------------------------
        # INTENTIONALLY VULNERABLE - SQL INJECTION
        # -------------------------------------------------------------
        sql_query = f"SELECT * FROM users WHERE username LIKE '%{query}%'"
        
        try:
            results = conn.execute(sql_query).fetchall()
        except sqlite3.Error as e:
            pass # Ignore error in UI, just return empty
            
        # -------------------------------------------------------------
        # SECURE VERSION:
        # sql_query = "SELECT * FROM users WHERE username LIKE ?"
        # results = conn.execute(sql_query, ('%'+query+'%',)).fetchall()
        # -------------------------------------------------------------
    
    return render_template('search.html', results=results, query=query)

@app.route('/comments', methods=['GET', 'POST'])
def comments():
    if 'user_id' not in session:
        return redirect(url_for('login'))
        
    conn = get_db_connection()
    if request.method == 'POST':
        comment = request.form.get('comment', '')
        username = session['username']
        
        # -------------------------------------------------------------
        # INTENTIONALLY VULNERABLE - LACK OF INPUT SANITIZATION
        # -------------------------------------------------------------
        conn.execute("INSERT INTO comments (username, comment) VALUES (?, ?)", (username, comment))
        conn.commit()
        
    all_comments = conn.execute('SELECT * FROM comments').fetchall()
    return render_template('comments.html', comments=all_comments)

if __name__ == '__main__':
    # Secure version would use host='127.0.0.1' explicitly
    app.run(debug=True, port=5000, host='127.0.0.1')
