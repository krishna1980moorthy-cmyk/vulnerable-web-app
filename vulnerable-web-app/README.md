# Vulnerable Web Application Lab

## Project Purpose
This project provides a deliberately vulnerable web application for learning fundamental cybersecurity concepts. It allows developers and security students to practice exploiting and patching OWASP Top 10 vulnerabilities in a safe, offline environment.

## Technologies
- Python 3
- Flask (Web Framework)
- SQLite (Database)
- Jinja2 (Templating)
- HTML5 / CSS3

## Installation & Setup

1. **Clone/Navigate to Project:**
   ```bash
   cd vulnerable-web-app
   ```

2. **Create a Virtual Environment:**
   ```bash
   python -m venv venv
   # On Windows:
   .\venv\Scripts\activate
   # On Mac/Linux:
   source venv/bin/activate
   ```

3. **Install Dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Initialize the Database:**
   ```bash
   python database.py
   ```
   *This creates `database.db` with dummy vulnerable accounts.*

5. **Run the Application:**
   ```bash
   python app.py
   ```

6. **Local URLs:**
   - Home: `http://127.0.0.1:5000/`
   - Login: `http://127.0.0.1:5000/login`
   - Register: `http://127.0.0.1:5000/register`

## Testing Procedure
1. Create a dummy account via `/register`.
2. Visit `/login` and test the SQLi payload: `admin' OR '1'='1' -- `.
3. Visit `/search` and test Reflected XSS: `<script>alert('XSS')</script>`.
4. Visit `/comments` and test Stored XSS: `<img src="x" onerror="alert('Stored!')">`.
5. Visit `/profile/<id>` and test IDOR by changing the ID number.
6. Check `app.py` to view the secure patches. Comment out the vulnerable blocks and uncomment the secure blocks to verify the fixes.

## Vulnerability List
1. SQL Injection (SQLi)
2. Reflected Cross-Site Scripting (XSS)
3. Stored Cross-Site Scripting (XSS)
4. Insecure Direct Object Reference (IDOR)
5. Weak Authentication

## Project Limitations & Legal Scope
**WARNING:** This application contains serious security vulnerabilities. 
- It is designed for **localhost testing only**.
- Do NOT deploy this code to a production environment.
- Do NOT use the techniques demonstrated here against third-party systems or external websites.

---

## Interview Preparation

### Web Fundamentals

**What is HTTP?**
- *Short Answer:* The foundational protocol of the World Wide Web used to transfer data between a client and server.
- *Technical Explanation:* It is a stateless, application-layer protocol where browsers send Requests (GET, POST) and servers return Responses (HTML, JSON) containing status codes (200 OK, 404 Not Found).
- *Project Example:* When clicking "Login", the browser sends an HTTP POST request to the server with the form data.

**GET vs POST?**
- *Short Answer:* GET retrieves data (parameters in URL); POST submits data (parameters in body).
- *Technical Explanation:* GET requests are idempotent and cacheable, used for fetching resources. POST requests change server state and are used for sensitive data submission to avoid logging credentials in URLs.
- *Project Example:* The `/search` route uses GET (`?q=query`), while `/login` uses POST to hide the password from the URL.

**What is a cookie?**
- *Short Answer:* A small piece of data stored on the user's computer by the web browser.
- *Technical Explanation:* Cookies solve HTTP's statelessness. The server sets a cookie (like a Session ID) via the `Set-Cookie` header, and the browser automatically includes it in subsequent requests to maintain state.
- *Project Example:* Flask automatically creates a secure cookie to track the `session['user_id']` after a successful login.

**What is a session?**
- *Short Answer:* A temporary state of authenticated interaction between a user and the server.
- *Technical Explanation:* Since HTTP is stateless, a session maps a temporary token (stored in a client-side cookie) to specific user data (stored client-side securely or server-side). 
- *Project Example:* Logging in sets `session['username'] = 'admin'`, allowing the server to remember who is logged in across different pages.

**What is Flask?**
- *Short Answer:* A lightweight Python web framework.
- *Technical Explanation:* It provides routing, request handling, and template rendering (via Jinja2) without enforcing a specific project layout or database ORM.
- *Project Example:* We used Flask to quickly stand up the vulnerable web server and map URLs to Python functions.

**What is a route?**
- *Short Answer:* A URL pattern mapped to a specific backend function.
- *Technical Explanation:* In web frameworks, the router inspects the incoming HTTP Request URL and executes the corresponding controller logic.
- *Project Example:* `@app.route('/login')` tells Flask to run the `login()` function when a user visits that URL.

**What happens when a browser requests a Flask endpoint?**
- *Short Answer:* HTTP Request -> Flask Router -> Python Function -> Database Query -> Template Generation -> HTTP Response.
- *Technical Explanation:* The browser initiates a TCP connection and sends an HTTP Request. Flask parses it, matches the URL to a `@app.route`, executes the Python logic (which may fetch SQLite data), passes variables to a Jinja2 template, generates raw HTML, and returns an HTTP 200 Response.
- *Project Example:* Visiting `/profile/1` routes to `profile(user_id=1)`, queries SQLite, and renders `profile.html`.

### SQL Injection

**What is SQL Injection?**
- *Short Answer:* A vulnerability where an attacker manipulates backend database queries by injecting malicious SQL code via user input.
- *Technical Explanation:* When an application improperly concatenates unsanitized user input into dynamic SQL strings, the database engine misinterprets the input as executable commands rather than literal data.
- *Project Example:* Submitting `admin' OR '1'='1' --` on the login page bypasses the password check.

**Why is string concatenation dangerous?**
- *Short Answer:* It mixes code and data.
- *Technical Explanation:* The database engine receives a single string and parses it blindly. It cannot distinguish between what the developer intended as the query structure and what the user provided as input.
- *Project Example:* `f"SELECT * FROM users WHERE username = '{username}'"` allows the user to break out of the single quotes.

**What are parameterized queries?**
- *Short Answer:* Pre-compiled SQL statements that treat user input strictly as data, not executable code.
- *Technical Explanation:* The application sends the SQL query structure with placeholders (e.g., `?`) first, and the database compiles it. The parameters are sent separately and applied safely, entirely neutralizing injection attempts.
- *Project Example:* The secure fix: `conn.execute('SELECT * FROM users WHERE username = ?', (username,))`.

### XSS

**What is XSS?**
- *Short Answer:* Cross-Site Scripting allows attackers to execute malicious client-side JavaScript in the victim's browser.
- *Technical Explanation:* It occurs when untrusted data is included in a web page without proper validation or encoding. The victim's browser executes the script because it trusts the source of the page.
- *Project Example:* Injecting `<script>alert(1)</script>` into the search bar.

**Reflected vs Stored XSS?**
- *Short Answer:* Reflected XSS bounces off the server immediately; Stored XSS is saved in the database permanently.
- *Technical Explanation:* Reflected XSS requires tricking a victim into clicking a crafted link containing the payload. Stored XSS poisons the database, so anyone who normally visits the affected page is automatically attacked.
- *Project Example:* Reflected XSS is in our `/search` route. Stored XSS is in our `/comments` route.

**Why does XSS happen?**
- *Short Answer:* Because untrusted input is interpreted by the browser as executable HTML/JS.
- *Technical Explanation:* If special characters like `<` and `>` are not encoded into safe HTML entities (`&lt;`), the browser's DOM parser will execute them as tags or scripts instead of displaying them as text.
- *Project Example:* We artificially created XSS by disabling Jinja2's auto-escaping using the `|safe` filter.

**How do you prevent XSS?**
- *Short Answer:* Context-aware output encoding.
- *Technical Explanation:* Convert dangerous characters into their safe HTML entity equivalents before rendering. Modern frameworks (like React, Angular, and Jinja2) do this automatically.
- *Project Example:* Removing the `|safe` filter from the templates fixes the vulnerability.

### IDOR

**What is IDOR?**
- *Short Answer:* Insecure Direct Object Reference allows attackers to access unauthorized data by manipulating an identifier.
- *Technical Explanation:* The application uses user-supplied input (like a URL parameter) to directly access an object in the database, but fails to verify if the requesting user actually has authorization to access that specific object.
- *Project Example:* Changing the URL from `/profile/3` to `/profile/1` to view admin data.

**Authentication vs Authorization?**
- *Short Answer:* Authentication is "Who are you?" Authorization is "What are you allowed to do?"
- *Technical Explanation:* Authentication verifies identity (e.g., verifying a password). Authorization verifies permissions (e.g., checking if the identified user owns the requested file). IDOR is a failure of Authorization, not Authentication.
- *Project Example:* You must be authenticated to view `/profile/1`, but the app fails to authorize if you *should* view it.

**How do you prevent IDOR?**
- *Short Answer:* Server-side access control checks.
- *Technical Explanation:* Every time a direct reference to an object is requested, the backend must verify the current user's session against the object's ownership or Access Control List (ACL).
- *Project Example:* The secure fix: `if session['user_id'] != requested_user_id: abort(403)`.

### Authentication

**Why should passwords be hashed?**
- *Short Answer:* So they cannot be read if the database is stolen.
- *Technical Explanation:* Hashing is a one-way mathematical function. A compromised database will only yield hashes, protecting users who reuse passwords on other sites.
- *Project Example:* The vulnerable app stores 'admin123' in plain text. The secure fix uses `generate_password_hash()`.

**What are secure cookie attributes?**
- *Short Answer:* Flags that tell the browser how to protect the cookie.
- *Technical Explanation:* `HttpOnly` prevents JavaScript from accessing the cookie (mitigating XSS session theft). `Secure` ensures the cookie is only sent over encrypted HTTPS connections.
- *Project Example:* A real-world Flask app configures `SESSION_COOKIE_HTTPONLY = True`.

**Why is rate limiting useful?**
- *Short Answer:* It stops brute-force and credential-stuffing attacks.
- *Technical Explanation:* By limiting the number of login attempts an IP address or account can make in a given timeframe, automated attacks attempting thousands of password guesses become mathematically unfeasible.
- *Project Example:* The secure implementation includes a time-based check to lock out users after 5 failed attempts.
