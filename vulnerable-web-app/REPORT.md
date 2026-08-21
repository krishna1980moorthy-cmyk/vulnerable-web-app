# Vulnerable Web Application Security Assessment

## 1. Project Overview
This project is an intentionally vulnerable Flask web application designed to demonstrate the OWASP Top 10 vulnerabilities in a controlled local lab environment. It covers the full lifecycle of a vulnerability: discovery, exploitation, root cause analysis, and secure remediation.

## 2. Architecture
The application follows a standard Model-View-Controller (MVC-like) pattern using Flask and SQLite.
The data flow is:
```text
Browser
   ↓
HTTP Request (GET/POST params)
   ↓
Flask (Web Server)
   ↓
Route (app.py)
   ↓
Python Logic (Input processing)
   ↓
SQLite (Database query execution)
   ↓
Python (Result fetching)
   ↓
Jinja2 (Template rendering & HTML generation)
   ↓
HTTP Response
   ↓
Browser (DOM rendering & JS execution)
```

## 3. SQL Injection
### Description
SQL Injection occurs when user input is improperly sanitized and directly included in a database query, allowing attackers to manipulate the query logic.
### Root Cause
In `/login` and `/search`, the application uses Python f-strings to concatenate user input directly into the SQL string:
`query = f"SELECT * FROM users WHERE username = '{username}'"`
### Discovery
Entering a single quote `'` in the search or login fields results in a backend database syntax error, indicating that the input broke out of the intended string literal.
### Demonstration
**Endpoint:** `/login`
**Test Input:** Username: `admin' OR '1'='1' -- ` Password: `anything`
**Observed Behavior:** The user is logged in as the admin account without knowing the password.
### Impact
Authentication bypass, total data exposure, and potential database modification or deletion.
### Remediation
Use Parameterized Queries.
### Verification
The secure version: `conn.execute("SELECT * FROM users WHERE username = ?", (username,))` correctly separates the SQL code (the structure) from the data (the input). Attempting the `' OR 1=1` payload now searches for a user whose literal username is exactly that string, neutralizing the attack.

## 4. Reflected XSS
### Description
Reflected Cross-Site Scripting occurs when an application receives input in an HTTP request and includes that input within the immediate HTTP response in an unsafe way.
### Root Cause
In `/search`, the `query` parameter is rendered using `{{ query | safe }}`. The `|safe` filter disables Jinja2's automatic HTML escaping, trusting the input implicitly.
### Discovery
Searching for HTML tags like `<h1>Test</h1>` causes the text to render as a large header rather than literal text.
### Demonstration
**Endpoint:** `/search?q=`
**Test Input:** `<script>alert(document.cookie)</script>`
**Observed Behavior:** An alert box pops up displaying the session cookie.
### Impact
Attackers can steal session cookies, capture keystrokes, or perform actions on behalf of the user by tricking them into clicking a crafted link.
### Remediation
Remove the `|safe` filter. Use context-aware output encoding (which Jinja2 does by default).
### Verification
Changing the template to `{{ query }}` causes the payload to safely render on the screen as plain text because `<` and `>` are converted to `&lt;` and `&gt;`.

## 5. Stored XSS
### Description
Stored XSS occurs when malicious input is permanently stored on the target server (e.g., in a database) and later embedded in a dynamically generated page served to victims.
### Root Cause
In `/comments`, the application takes POST data and inserts it directly into the SQLite database. When rendering `comments.html`, it uses `{{ comment.comment | safe }}`.
### Discovery
Posting bold tags `<b>bold text</b>` makes the resulting comment permanently bold for all users.
### Demonstration
**Endpoint:** `/comments` (POST)
**Test Input:** `<img src="x" onerror="alert('Stored XSS')">`
**Observed Behavior:** Every time any user visits the comments page, the broken image loads and triggers the JavaScript alert.
### Impact
Highly critical for social apps. Any user visiting the page is automatically exploited without needing to click a specific malicious link.
### Remediation
Sanitize input before storage (optional, but good defense-in-depth) and heavily enforce output encoding upon rendering (remove `|safe`).
### Verification
Once `|safe` is removed, the malicious `<img>` tag is rendered as literal text strings on the page and the browser's HTML parser ignores it.

## 6. IDOR
### Description
Insecure Direct Object Reference occurs when an application provides direct access to objects based on user-supplied input without proper authorization checks.
### Root Cause
The `/profile/<user_id>` route fetches the user profile using the URL parameter `user_id`. It completely fails to verify if the currently authenticated user (`session['user_id']`) has permission to view that specific ID.
### Discovery
Creating a low-privileged account (User ID 3) and noticing the URL structure `/profile/3`.
### Demonstration
**Endpoint:** `/profile/<user_id>`
**Test Input:** Change URL from `/profile/3` to `/profile/1`
**Observed Behavior:** The application displays the administrator's private profile information.
### Impact
Unauthorized access to sensitive user data, horizontal and vertical privilege escalation.
### Remediation
Implement Server-Side Authorization checks before fulfilling the request.
### Verification
The secure patch adds:
`if session['user_id'] != user_id: return "Unauthorized", 403`. 
Attempting the exploit now yields an Access Denied error.

## 7. Weak Authentication
### Description
The authentication mechanism employs insecure practices for credential storage and session management.
### Root Cause
Passwords are stored in plaintext in the database. Rate limiting is missing. The Flask session secret key is weak (`super_secret_key`).
### Discovery
Reviewing `database.db` reveals plaintext passwords. Submitting multiple incorrect passwords rapidly yields no lockout.
### Impact
Database leaks result in immediate total credential compromise. Lack of rate limiting allows automated brute-force attacks.
### Remediation
Use strong cryptographic hashing (e.g., `werkzeug.security.generate_password_hash`). Implement login attempt counters.
### Verification
Replacing plaintext storage with hashed storage means a leaked database only reveals hashes. Implementing the commented-out rate limiting block in `app.py` blocks brute-force attempts after 5 failures.

## 8. Vulnerability Comparison
| Vulnerability | Root Cause | Impact | Main Defense |
| --- | --- | --- | --- |
| SQLi | Unsafe string concat | DB compromise | Parameterized queries |
| Reflected XSS | Unsafe HTTP output | Client script exec | Output encoding |
| Stored XSS | Unsafe stored output | Persistent script exec | Output encoding |
| IDOR | Missing auth check | Data exposure | Server-side authorization |
| Weak Auth | Plaintext storage | Credential theft | Secure Hashing |

## 9. Security Improvements
- Implemented Werkzeug's robust password hashing.
- Restored Jinja2's default context-aware escaping mechanism.
- Added strict user ownership validation to sensitive routes.
- Abstracted SQL queries into parameterized statements.

## 10. Lessons Learned
- Never trust user input, whether from an HTTP request or a database.
- Input validation protects the backend; Output encoding protects the frontend.
- Authentication (Identity) is separate from Authorization (Permissions). Both must be verified.

## 11. Conclusion
By intentionally constructing and exploiting these vulnerabilities locally, a deeper understanding of the mechanics of web exploitation is achieved. Applying the secure fixes demonstrates how modern frameworks naturally protect against these flaws when configured correctly.
