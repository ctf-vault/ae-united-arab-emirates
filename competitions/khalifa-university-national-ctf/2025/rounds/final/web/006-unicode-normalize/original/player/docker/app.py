
from flask import Flask, request, render_template_string
import unicodedata, os
FLAG=os.environ.get("FLAG","KUCSC{unicode_nfd_bypass}")
app=Flask(__name__)

HTML_TEMPLATE = '''
<!doctype html>
<html>
<head>
    <meta charset="utf-8">
    <title>Unicode Normalizer</title>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <style>
        :root {
            --bg: #0f172a;
            --card: #111827;
            --text: #e5e7eb;
            --muted: #9ca3af;
            --accent: #3b82f6;
            --danger: #ef4444;
            --success: #22c55e;
        }
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        body {
            font-family: 'Segoe UI', system-ui, -apple-system, sans-serif;
            background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%);
            color: var(--text);
            min-height: 100vh;
            display: flex;
            flex-direction: column;
        }
        header {
            background: rgba(17, 24, 39, 0.8);
            backdrop-filter: blur(10px);
            border-bottom: 1px solid rgba(59, 130, 246, 0.3);
            padding: 1.5rem 2rem;
            position: sticky;
            top: 0;
            z-index: 100;
        }
        h1 {
            font-size: 1.5rem;
            font-weight: 700;
            color: var(--accent);
            letter-spacing: -0.5px;
        }
        .subtitle {
            color: var(--muted);
            font-size: 0.875rem;
            margin-top: 0.25rem;
        }
        main {
            flex: 1;
            max-width: 900px;
            width: 100%;
            margin: 0 auto;
            padding: 2rem 1rem;
        }
        .card {
            background: var(--card);
            border: 1px solid rgba(59, 130, 246, 0.2);
            border-radius: 1rem;
            padding: 2rem;
            margin-bottom: 1.5rem;
            box-shadow: 0 4px 6px rgba(0, 0, 0, 0.3);
        }
        .status {
            display: inline-block;
            padding: 0.5rem 1rem;
            border-radius: 0.5rem;
            font-weight: 600;
            font-size: 1.125rem;
            margin-bottom: 1rem;
        }
        .status.blocked {
            background: rgba(239, 68, 68, 0.2);
            color: var(--danger);
            border: 1px solid var(--danger);
        }
        .status.allowed {
            background: rgba(34, 197, 94, 0.2);
            color: var(--success);
            border: 1px solid var(--success);
        }
        .status.ok {
            background: rgba(148, 163, 184, 0.2);
            color: var(--muted);
            border: 1px solid var(--muted);
        }
        .path-info {
            background: rgba(59, 130, 246, 0.1);
            border-left: 3px solid var(--accent);
            padding: 1rem;
            border-radius: 0.5rem;
            font-family: 'Courier New', monospace;
            margin-bottom: 1rem;
        }
        .hint {
            background: rgba(245, 158, 11, 0.1);
            border-left: 3px solid #f59e0b;
            padding: 1rem;
            border-radius: 0.5rem;
            color: #fbbf24;
            font-size: 0.875rem;
        }
        .flag {
            background: linear-gradient(135deg, #10b981 0%, #059669 100%);
            color: white;
            padding: 1.5rem;
            border-radius: 0.75rem;
            font-size: 1.25rem;
            font-weight: 700;
            text-align: center;
            box-shadow: 0 0 20px rgba(16, 185, 129, 0.4);
            font-family: 'Courier New', monospace;
        }
        .admin-zone {
            background: rgba(59, 130, 246, 0.2);
            border: 2px solid var(--accent);
            padding: 1.5rem;
            border-radius: 0.75rem;
            text-align: center;
            font-size: 1.125rem;
            color: var(--accent);
        }
        footer {
            text-align: center;
            padding: 2rem;
            color: var(--muted);
            font-size: 0.875rem;
        }
        code {
            background: rgba(59, 130, 246, 0.1);
            padding: 0.2rem 0.5rem;
            border-radius: 0.25rem;
            font-family: 'Courier New', monospace;
            color: var(--accent);
        }
    </style>
</head>
<body>
    <header>
        <h1>🔤 Unicode Normalization Challenge</h1>
    </header>
    
    <main>
        <div class="card">
            <div class="status {{ status_class }}">{{ status_text }}</div>
            
            {% if path %}
            <div class="path-info">
                <strong>📍 Requested Path:</strong> {{ path }}<br>
                <strong>🔍 NFC Form:</strong> {{ nfc_form }}<br>
                <strong>🔍 NFD Form:</strong> {{ nfd_form }}
            </div>
            {% endif %}
            
            {% if flag %}
            <div class="flag">
                🎉 {{ flag }}
            </div>
            {% elif admin_zone %}
            <div class="admin-zone">
                🔐 Admin Zone - Try accessing <code>/admin/flag</code>
            </div>
            {% endif %}
        </div>
    </main>
    
    <footer>
        © KUCSC CTF
    </footer>
</body>
</html>
'''

def blocked(path):
    # naive WAF: blocks only in NFC form
    return unicodedata.normalize('NFC', path).startswith("/admin")

@app.route("/", defaults={"path":""})
@app.route("/<path:path>")
def any(path):
    p="/" + path
    nfc_form = unicodedata.normalize('NFC', p)
    nfd_form = unicodedata.normalize('NFD', p)
    
    status_text = "OK"
    status_class = "ok"
    flag = None
    admin_zone = False
    
    if blocked(p):
        status_text = "🚫 BLOCKED"
        status_class = "blocked"
    elif nfd_form.startswith("/admin"):
        if p.endswith("flag"):
            status_text = "✅ ACCESS GRANTED"
            status_class = "allowed"
            flag = FLAG
        else:
            status_text = "✅ ADMIN ZONE"
            status_class = "allowed"
            admin_zone = True
    
    return render_template_string(
        HTML_TEMPLATE,
        path=p,
        nfc_form=nfc_form,
        nfd_form=nfd_form,
        status_text=status_text,
        status_class=status_class,
        flag=flag,
        admin_zone=admin_zone
    )

if __name__=="__main__": app.run(host="0.0.0.0",port=5000)
