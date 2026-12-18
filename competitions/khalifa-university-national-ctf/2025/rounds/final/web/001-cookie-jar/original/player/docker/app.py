
from flask import Flask, request, redirect, make_response, render_template_string
import hmac, hashlib, json, base64, os
FLAG=os.environ.get("FLAG","KUCSC{cookie_jar_weak_hmac}")
SECRET=b"secret123"

def b64u(d): return base64.urlsafe_b64encode(d).rstrip(b"=")
def b64d(s): s += "="*((4-len(s)%4)%4); return base64.urlsafe_b64decode(s.encode())
def sign(m): return hmac.new(SECRET, m, hashlib.sha256).hexdigest()

app=Flask(__name__)
HTML='\n<!doctype html><html><head><meta charset="utf-8"><title>{title}</title>\n<meta name="viewport" content="width=device-width, initial-scale=1">\n<style>\n:root {{ --bg:#0f172a; --card:#111827; --text:#e5e7eb; --muted:#9ca3af; --accent:#22c55e; }}\nbody {{ margin:0; font-family: ui-sans-serif,system-ui,Segoe UI,Roboto,Ubuntu; background:linear-gradient(180deg,#0b1220,#0f172a); color:var(--text); }}\nheader {{ padding:24px; border-bottom:1px solid #1f2937; position:sticky; top:0; background:#0b1220cc; backdrop-filter:blur(6px); }}\nh1 {{ margin:0; font-weight:700; font-size:20px; letter-spacing:.3px; }}\nmain {{ max-width:900px; margin:24px auto; padding:0 16px; }}\n.card {{ background:var(--card); border:1px solid #1f2937; border-radius:14px; padding:14px; margin:12px 0; }}\ninput[type=text], input[type=file] {{ width:100%; padding:10px 12px; border-radius:10px; border:1px solid #1f2937; background:#0b1220; color:var(--text); }}\nbutton {{ padding:10px 14px; border-radius:10px; border:0; background:var(--accent); color:#052e16; font-weight:700; cursor:pointer; }}\n.small {{ color:var(--muted); font-size:12px; }}\na {{ color:var(--accent); text-decoration:none; }}\na:hover {{ text-decoration:underline; }}\n</style></head><body><header><h1>{title}</h1></header><main>\n{body}\n</main><footer class="small" style="text-align:center;margin:36px 0 16px;">© KUCSC CTF</footer></body></html>\n'.format(title="Cookie Jar", body='''
<div class="card">
  <form method="get" action="/login">
    <input type="text" name="user" placeholder="username"><br><br>
    <button type="submit">Login</button>
  </form>
</div>
<div class="card"><a href="/admin/flag">Admin Area</a></div>
''')

@app.route("/")
def home(): return HTML

@app.route("/login")
def login():
    user=request.args.get("user","guest")
    payload=json.dumps({"user":user,"admin":False}).encode()
    token=b64u(payload).decode()+"."+sign(payload)
    r=make_response(redirect("/")); r.set_cookie("s",token); return r

@app.route("/admin/flag")
def admin():
    t=request.cookies.get("s","")
    try:
        p,hs=t.split("."); pay=b64d(p)
        if hs==sign(pay) and json.loads(pay).get("admin"): return FLAG
        return "admins only"
    except: return "bad token"

if __name__=="__main__": app.run(host="0.0.0.0",port=5000)
