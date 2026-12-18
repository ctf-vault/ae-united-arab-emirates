from flask import Flask, request, render_template, redirect, make_response
import sqlite3
import jwt

app = Flask(__name__)
FLAG = open("flag.txt").read().strip()

SECRET_KEY = "SuperTopSecretKey123"

def get_user(username, password):
    conn = sqlite3.connect("users.db")
    cur = conn.cursor()

    # HARDER SQLi: wrapped conditions and obfuscated password logic
    query = (
        f"SELECT username FROM users "
        f"WHERE (username = '{username}' AND (password || '') = '{password}') LIMIT 1;"
    )

    print("[DEBUG] SQL:", query)  # remove for prod

    try:
        cur.execute(query)
        result = cur.fetchone()
    except Exception as e:
        result = None
        print("[!] SQL Error:", e)
    
    conn.close()
    return result


@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")

        user = get_user(username, password)

        if user and user[0] == "admin":
            payload = {
                "user": user[0],
                "role": "user"  # Always issue with role: user
            }
            token = jwt.encode(payload, SECRET_KEY, algorithm="HS256")
            resp = make_response(redirect("/dashboard"))
            resp.set_cookie("token", token)
            return resp
        else:
            return render_template("login.html", error="Invalid credentials.")
    return render_template("login.html", error=None)

@app.route("/dashboard")
def dashboard():
    token = request.cookies.get("token")
    if not token:
        return redirect("/")

    try:
        # ⚠️ Signature verification intentionally disabled (vuln)
        payload = jwt.decode(token, options={"verify_signature": False})
        username = payload.get("user", "guest")
        role = payload.get("role", "user")

        if username != "admin":
            return "Only admin can access this page."

        if role == "admin":
            return f"<h1>Welcome, admin!</h1><p>Flag: <code>{FLAG}</code></p>"
        else:
            return f"<h1>Welcome, admin!</h1><p>You are a user, not an admin. No flag for you.</p>"
    except Exception as e:
        return f"Invalid token: {str(e)}"

@app.route("/logout")
def logout():
    resp = make_response(redirect("/"))
    resp.delete_cookie("token")
    return resp

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
