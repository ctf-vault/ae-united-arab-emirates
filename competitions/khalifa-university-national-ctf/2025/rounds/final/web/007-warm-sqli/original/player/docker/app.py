
from flask import Flask, request, g, render_template_string
import sqlite3, os

FLAG = os.environ.get("FLAG", "KUCSC{warmup_sql_union_leak}")
app = Flask(__name__)

HTML = '\n<!doctype html><html><head><meta charset="utf-8"><title>{title}</title>\n<meta name="viewport" content="width=device-width, initial-scale=1">\n<style>\n:root {{ --bg:#0f172a; --card:#111827; --text:#e5e7eb; --muted:#9ca3af; --accent:#22c55e; }}\nbody {{ margin:0; font-family: ui-sans-serif,system-ui,Segoe UI,Roboto,Ubuntu; background:linear-gradient(180deg,#0b1220,#0f172a); color:var(--text); }}\nheader {{ padding:24px; border-bottom:1px solid #1f2937; position:sticky; top:0; background:#0b1220cc; backdrop-filter:blur(6px); }}\nh1 {{ margin:0; font-weight:700; font-size:20px; letter-spacing:.3px; }}\nmain {{ max-width:900px; margin:24px auto; padding:0 16px; }}\n.card {{ background:var(--card); border:1px solid #1f2937; border-radius:14px; padding:14px; margin:12px 0; }}\ninput[type=text], input[type=file] {{ width:100%; padding:10px 12px; border-radius:10px; border:1px solid #1f2937; background:#0b1220; color:var(--text); }}\nbutton {{ padding:10px 14px; border-radius:10px; border:0; background:var(--accent); color:#052e16; font-weight:700; cursor:pointer; }}\n.small {{ color:var(--muted); font-size:12px; }}\nul {{ list-style:none; padding:0; display:grid; grid-template-columns:repeat(auto-fill,minmax(260px,1fr)); gap:12px; }}\nli {{ background:var(--card); border:1px solid #1f2937; border-radius:14px; padding:14px; }}\n.meta {{ color:var(--muted); font-size:12px; margin-bottom:6px; }}\n</style></head><body><header><h1>{title}</h1></header><main>\n{body}\n</main><footer class="small" style="text-align:center;margin:36px 0 16px;">© KUCSC CTF</footer></body></html>\n'.format(title="Guestbook", body='''
<div class="card">
  <form method="get" action="/">
    <input type="text" name="q" placeholder="Search authors or messages…" value="{{ q|e }}"><br><br>
    <button type="submit">Search</button>
    <div class="small">Tip: Only public posts are shown here.</div>
  </form>
</div>
<ul>
  {% for r in rows %}
  <li><div class="meta">#{{ r[0] }}</div><div><strong>{{ r[1] }}</strong>: {{ r[2] }}</div></li>
  {% endfor %}
</ul>
''')

DB='/app/data.db'

def init_db():
    os.makedirs('/app', exist_ok=True)
    db=sqlite3.connect(DB); c=db.cursor()
    c.execute("CREATE TABLE IF NOT EXISTS posts(id INTEGER PRIMARY KEY, author TEXT, body TEXT)")
    db.commit()
    cnt=c.execute("SELECT COUNT(*) FROM posts").fetchone()[0]
    if cnt==0:
        c.executemany("INSERT INTO posts(author,body) VALUES(?,?)",[('alice','hello world'),('bob','i like cats'),('admin', FLAG)])
        db.commit()
    db.close()

def get_db():
    if 'db' not in g:
        g.db = sqlite3.connect(DB)
    return g.db

@app.route("/")
def index():
    init_db()
    q=request.args.get('q','')
    db=get_db(); c=db.cursor()
    if q:
        sql = "SELECT id,author,body FROM posts WHERE (author LIKE '%"+q+"%' OR body LIKE '%"+q+"%') AND author!='admin'"
    else:
        sql = "SELECT id,author,body FROM posts WHERE author!='admin'"
    try:
        rows=c.execute(sql).fetchall()
    except Exception as e:
        rows=[(-1,'error',str(e))]
    return render_template_string(HTML, rows=rows, q=q)

if __name__=="__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000)
