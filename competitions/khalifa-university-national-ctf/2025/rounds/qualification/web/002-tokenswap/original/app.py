from flask import Flask, request, redirect, render_template, make_response
import sqlite3
import jwt
import datetime

app = Flask(__name__)

# Load flag from file
FLAG = open("flag.txt").read().strip()

# Secret used to sign JWTs (and leaked in /debug/config)
JWT_SECRET = "SuperTopSecretKey"

# Database lookup - VULNERABLE TO SQL INJECTION
def get_user(username, password):
    conn = sqlite3.connect("users.db")
    cur = conn.cursor()
    # Vulnerable query - using string formatting instead of parameterized query
    query = f"SELECT username FROM users WHERE username='{username}' AND password='{password}'"
    cur.execute(query)
    result = cur.fetchone()
    conn.close()
    return result

# JWT Generator
def generate_token(username, role="user"):
    payload = {
        "user": username,
        "role": role,
        "iat": datetime.datetime.utcnow()
    }
    token = jwt.encode(payload, JWT_SECRET, algorithm="HS256")
    return token

# Login page
@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")

        user = get_user(username, password)
        if user:
            # Extract the actual username from the query result
            actual_username = user[0] if user else username
            token = generate_token(actual_username)
            resp = make_response(redirect("/dashboard"))
            # ✅ Set cookie with better compatibility
            resp.set_cookie("token", token, httponly=False, samesite="Lax", secure=False)
            return resp
        else:
            return render_template("login.html", error="Invalid credentials.")
    return render_template("login.html", error=None)

# Dashboard (GET only)
@app.route("/dashboard", methods=["GET"])
def dashboard():
    token = request.cookies.get("token")
    print("[DEBUG] JWT Token:", token)

    if not token:
        print("[!] No token provided — redirecting to login")
        return redirect("/")

    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=["HS256"])
        username = payload.get("user", "unknown")
        role = payload.get("role", "user")

        return render_template("dashboard.html", username=username, role=role)
    except Exception as e:
        print("[!] Invalid JWT:", e)
        return "Invalid token. Try logging in again."

# Handle accidental POST to /dashboard
@app.route("/dashboard", methods=["POST"])
def dashboard_post_redirect():
    return redirect("/dashboard")

# Admin panel (flag here!)
@app.route("/admin")
def admin():
    token = request.cookies.get("token")
    if not token:
        return redirect("/")

    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=["HS256"])
        username = payload.get("user", "unknown")
        role = payload.get("role", "user")

        if role == "admin":
            return f"<h1>Welcome Admin!</h1><p>Flag: <code>{FLAG}</code></p>"
        else:
            return f"<h1>Access Denied</h1><p>User '{username}' does not have admin privileges.</p>"
    except Exception as e:
        return f"Invalid token: {e}"

# Leak the secret via config
@app.route("/debug/config")
def debug_config():
    return {
        "env": "production",
        "debug": True,
        "jwt_secret": JWT_SECRET  # 👀 Leaked secret
    }

# Logout
@app.route("/logout")
def logout():
    resp = make_response(redirect("/"))
    resp.delete_cookie("token")
    return resp

# Start the app
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
