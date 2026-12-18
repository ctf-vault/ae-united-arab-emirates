
from flask import Flask, request, send_from_directory, abort, render_template_string
import os, urllib.parse
FLAG="KUCSC{double_decode_traversal}"
BASE="/app/public/files/documents"; os.makedirs(BASE, exist_ok=True)
os.makedirs("/app/secret", exist_ok=True)
open("/app/secret/flag.txt","w").write(FLAG)
open(os.path.join(BASE,"readme.txt"),"w").write("Welcome! Try /view?file=readme.txt")

app=Flask(__name__)
HTML='\n<!doctype html><html><head><meta charset="utf-8"><title>{title}</title>\n<meta name="viewport" content="width=device-width, initial-scale=1">\n<style>\n:root {{ --bg:#0f172a; --card:#111827; --text:#e5e7eb; --muted:#9ca3af; --accent:#22c55e; }}\nbody {{ margin:0; font-family: ui-sans-serif,system-ui,Segoe UI,Roboto,Ubuntu; background:linear-gradient(180deg,#0b1220,#0f172a); color:var(--text); }}\nheader {{ padding:24px; border-bottom:1px solid #1f2937; position:sticky; top:0; background:#0b1220cc; backdrop-filter:blur(6px); }}\nh1 {{ margin:0; font-weight:700; font-size:20px; letter-spacing:.3px; }}\nmain {{ max-width:900px; margin:24px auto; padding:0 16px; }}\n.card {{ background:var(--card); border:1px solid #1f2937; border-radius:14px; padding:14px; margin:12px 0; }}\ninput[type=text], input[type=file] {{ width:100%; padding:10px 12px; border-radius:10px; border:1px solid #1f2937; background:#0b1220; color:var(--text); }}\nbutton {{ padding:10px 14px; border-radius:10px; border:0; background:var(--accent); color:#052e16; font-weight:700; cursor:pointer; }}\n.small {{ color:var(--muted); font-size:12px; }}\nul {{ list-style:none; padding:0; display:grid; grid-template-columns:repeat(auto-fill,minmax(260px,1fr)); gap:12px; }}\nli {{ background:var(--card); border:1px solid #1f2937; border-radius:14px; padding:14px; }}\n.meta {{ color:var(--muted); font-size:12px; margin-bottom:6px; }}\n</style></head><body><header><h1>{title}</h1></header><main>\n{body}\n</main><footer class="small" style="text-align:center;margin:36px 0 16px;">© KUCSC CTF</footer></body></html>\n'.format(title="File Viewer", body='''
<div class="card">
  <form method="get" action="/view">
    <input type="text" name="file" placeholder="filename"><br><br>
    <button type="submit">View</button>
  </form>
  <div class="small">Blocks obvious '../' and absolute paths.</div>
</div>
''')

def safe(name):
    if ".." in name or name.startswith("/"):
        abort(400)
    return name

@app.route("/")
def home(): return HTML

@app.route("/view")
def view():
    # Flask automatically decodes once, so request.args.get() gives us first decode
    raw = request.args.get("file", "")

    # ❌ Validate the already-decoded value (buggy filter)
    if ".." in raw or raw.startswith("/"):
        abort(400)

    # 2) Second decode happens AFTER validation (this is the vuln)
    fname = urllib.parse.unquote(raw)

    # Join and read directly (no safe_join)
    p = os.path.join(BASE, fname)
    try:
        with open(p, "rb") as fh:
            data = fh.read()
        # return raw bytes; Flask will set a default text/plain if needed
        return data
    except FileNotFoundError:
        abort(404)

if __name__=="__main__": app.run(host="0.0.0.0",port=5000)
