
from flask import Flask, request, jsonify
import time, os
FLAG=os.environ.get("FLAG","KUCSC{desync_cache_poison_sim}")
app=Flask(__name__)
CACHE={}

HTML='''<!doctype html>
<html><head><meta charset="utf-8"><title>Image Carousel</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
:root { --bg:#0f172a; --card:#111827; --text:#e5e7eb; --muted:#9ca3af; --accent:#8b5cf6; }
* { margin:0; padding:0; box-sizing:border-box; }
body { font-family: system-ui, -apple-system, sans-serif; background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%); 
       color:var(--text); min-height:100vh; display:flex; flex-direction:column; }
header { background: rgba(17, 24, 39, 0.8); backdrop-filter: blur(10px); border-bottom: 1px solid rgba(139, 92, 246, 0.3);
         padding: 1.5rem 2rem; position: sticky; top: 0; z-index: 100; }
h1 { font-size: 1.5rem; font-weight: 700; color: var(--accent); letter-spacing: -0.5px; }
main { flex: 1; max-width: 900px; width: 100%; margin: 0 auto; padding: 2rem 1rem; }
.card { background: var(--card); border: 1px solid rgba(139, 92, 246, 0.2); border-radius: 1rem; padding: 2rem; 
        margin-bottom: 1.5rem; box-shadow: 0 4px 6px rgba(0, 0, 0, 0.3); }
button { padding: 0.75rem 1.5rem; border-radius: 0.5rem; border: 0; background: var(--accent); 
         color: white; font-weight: 700; cursor: pointer; font-size: 1rem; }
button:hover { opacity: 0.9; }
#output { background: #0b1220; border: 1px solid #1f2937; border-radius: 0.5rem; padding: 1rem; 
          font-family: 'Courier New', monospace; min-height: 100px; margin-top: 1rem; }
footer { text-align: center; padding: 2rem; color: var(--muted); font-size: 0.875rem; }
</style>
</head>
<body>
<header><h1>�️ Image Carousel</h1></header>
<main>
  <div class="card">
    <h2 style="margin-bottom:1rem;">Carousel Images</h2>
    <button onclick="loadCarousel()">📡 Load Images</button>
    <div id="output"></div>
  </div>
</main>
<footer>© KUCSC CTF</footer>
<script>
const output = document.getElementById('output');
async function loadCarousel() {
  output.textContent = 'Loading...';
  try {
    const res = await fetch('/carousel.json');
    const data = await res.json();
    output.textContent = JSON.stringify(data, null, 2);
  } catch(e) { output.textContent = 'Error: ' + e.message; }
}
</script>
</body></html>'''

@app.route("/")
def home():
    return HTML

@app.route("/carousel.json")
def car():
    vary=request.headers.get("X-Poison","0")
    # serve cached variant if present
    if vary in CACHE and (time.time()-CACHE[vary][0])<120:
        return CACHE[vary][1]
    data={"images":["/static/a.png","/static/b.png"]}
    resp=app.response_class(response=jsonify(data).get_data(), mimetype="application/json")
    CACHE[vary]=(time.time(),resp)
    return resp

@app.route("/poison")
def poison():
    # put a poisoned variant using X-Poison: 1
    CACHE["1"]=(time.time(), app.response_class(response=FLAG, mimetype="application/json"))
    return "ok"

if __name__=="__main__": app.run(host="0.0.0.0",port=5000)

