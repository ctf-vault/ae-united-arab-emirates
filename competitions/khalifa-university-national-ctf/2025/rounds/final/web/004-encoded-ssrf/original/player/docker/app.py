
from flask import Flask, request, jsonify, make_response, render_template_string, session
import hmac, hashlib, time, urllib.parse, secrets, random, base64, json

FLAG = "KUCSC{encoded_slash_proxy_prefix_strip_ssrf_flag}"
SECRET = b"s3cr3t-sign-key"
CACHE = {}  # key: preview variant -> body
RATE_LIMIT = {}  # Track requests per session
NONCES = {}  # Anti-replay tokens
SESSION_SECRETS = {}  # Per-session signing keys

app = Flask(__name__)
app.secret_key = secrets.token_hex(32)

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>API Gateway</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
            display: flex;
            flex-direction: column;
            align-items: center;
        }
        .container {
            max-width: 600px;
            width: 100%;
            background: white;
            border-radius: 15px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
            padding: 40px;
            margin: 20px 0;
        }
        h1 {
            color: #667eea;
            text-align: center;
            margin-bottom: 30px;
            font-size: 2em;
        }
        .info {
            background: #f8f9fa;
            padding: 20px;
            border-radius: 8px;
            margin: 20px 0;
            border-left: 4px solid #667eea;
        }
        .info p {
            margin: 10px 0;
            color: #495057;
            line-height: 1.6;
        }
        .status {
            text-align: center;
            color: #28a745;
            font-weight: 600;
            margin-top: 20px;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>🔐 API Gateway</h1>
        <div class="info">
            <p><strong>Service:</strong> Internal Proxy System</p>
            <p><strong>Version:</strong> 2.4.1</p>
        </div>
        <div class="status">● Service Running</div>
    </div>
</body>
</html>
"""

def get_session_id():
    if 'sid' not in session:
        session['sid'] = secrets.token_hex(16)
        SESSION_SECRETS[session['sid']] = secrets.token_bytes(16)
        RATE_LIMIT[session['sid']] = {'count': 0, 'last_reset': time.time()}
    return session['sid']

def check_rate_limit(sid):
    now = time.time()
    if sid not in RATE_LIMIT:
        RATE_LIMIT[sid] = {'count': 0, 'last_reset': now}
    
    if now - RATE_LIMIT[sid]['last_reset'] > 60:
        RATE_LIMIT[sid] = {'count': 0, 'last_reset': now}
    
    RATE_LIMIT[sid]['count'] += 1
    
    # Exponential backoff based on request count
    max_requests = 20
    if RATE_LIMIT[sid]['count'] > max_requests:
        return False, f"Rate limit exceeded. Wait {int(60 - (now - RATE_LIMIT[sid]['last_reset']))}s"
    return True, None

def obfuscate_error(original_error):
    # Return intentionally vague errors to make debugging harder
    obfuscations = [
        "Invalid request format",
        "Request processing failed",
        "Unable to complete operation",
        "Resource unavailable",
        "Permission check failed"
    ]
    return random.choice(obfuscations)

def generate_nonce(sid):
    nonce = secrets.token_hex(8)
    NONCES[nonce] = {'sid': sid, 'created': time.time()}
    # Clean old nonces
    old_nonces = [k for k, v in NONCES.items() if time.time() - v['created'] > 300]
    for k in old_nonces:
        del NONCES[k]
    return nonce

def verify_nonce(nonce, sid):
    if nonce not in NONCES:
        return False
    if NONCES[nonce]['sid'] != sid:
        return False
    if time.time() - NONCES[nonce]['created'] > 300:
        del NONCES[nonce]
        return False
    del NONCES[nonce]
    return True

def sign_url(doc, ts, sid):
    # Use session-specific secret for signing
    session_secret = SESSION_SECRETS.get(sid, SECRET)
    # Add random padding to make HMAC harder to predict
    salt = secrets.token_hex(4)
    data = f"doc={doc}&ts={ts}&salt={salt}".encode()
    sig = hmac.new(session_secret, data, hashlib.sha256).hexdigest()
    return f"/admin/export?doc={doc}&ts={ts}&salt={salt}&sig={sig}"

def verify(doc, ts, salt, sig, sid):
    if abs(int(time.time()) - int(ts)) > 30:  # Reduced time window
        return False
    session_secret = SESSION_SECRETS.get(sid, SECRET)
    data = f"doc={doc}&ts={ts}&salt={salt}".encode()
    good = hmac.new(session_secret, data, hashlib.sha256).hexdigest()
    if not hmac.compare_digest(good, sig):
        return False
    # Add small artificial delay to slow down brute force
    time.sleep(0.05)
    return True

def decode_with_variations(raw):
    # Multiple decoding layers - but still functional
    first = urllib.parse.unquote(raw)
    
    # Strip prefix with obfuscated logic
    prefixes = ["/api/", "/v1/", "/public/"]
    for prefix in prefixes:
        if first.startswith(prefix):
            first = first[len(prefix)-1:]
            break
    
    final = urllib.parse.unquote(first)
    return final

def internal_dispatch(path, sid):
    # Add complexity to routing logic
    if "?" in path:
        route, qs = path.split("?", 1)
        params = dict(urllib.parse.parse_qsl(qs, keep_blank_values=True))
    else:
        route, params = path, {}
    
    # Obfuscate route names slightly
    route_map = {
        "/admin/sign": "sign",
        "/admin/export": "export",
        "/internal/flag": "flag"
    }
    
    route_type = route_map.get(route)
    
    if route_type == "sign":
        doc = params.get("doc", "")
        if not doc or len(doc) > 50:
            return "error: invalid document parameter"
        ts = str(int(time.time()))
        return sign_url(doc, ts, sid)
    
    if route_type == "export":
        doc = params.get("doc", "")
        ts = params.get("ts", "0")
        salt = params.get("salt", "")
        sig = params.get("sig", "")
        if verify(doc, ts, salt, sig, sid):
            if doc == "flag":
                # Additional check - must have accessed sign endpoint recently
                if sid in CACHE.get('_sign_accessed', {}):
                    return FLAG
                return "error: sign endpoint must be accessed first"
            return f"[export] {doc}"
        return "forbidden: invalid signature"
    
    if route_type == "flag":
        # Direct access blocked with misleading message
        return "This endpoint has been deprecated. Use /admin/export instead."
    
    return "not found"

@app.get("/proxy")
def proxy():
    sid = get_session_id()
    allowed, error = check_rate_limit(sid)
    if not allowed:
        return make_response(error, 429)
    
    raw = request.args.get("path", "")
    if not raw or len(raw) > 500:
        return make_response(obfuscate_error("Invalid path"), 400)
    
    # Check for suspicious patterns (anti-automation) - just add delay, don't block
    suspicious_patterns = ['%252F', '%25252F']
    pattern_count = sum(1 for p in suspicious_patterns if p in raw)
    if pattern_count > 3:
        time.sleep(random.uniform(0.5, 1.5))  # Slow down automated attacks
    
    final = decode_with_variations(raw)
    if final is None:
        return make_response(obfuscate_error("Decoding failed"), 400)
    
    body = internal_dispatch(final, sid)
    
    # Track sign endpoint access
    if '/admin/sign' in final:
        if '_sign_accessed' not in CACHE:
            CACHE['_sign_accessed'] = {}
        CACHE['_sign_accessed'][sid] = time.time()
    
    return make_response(body, 200)

@app.get("/cache/push")
def cache_push():
    sid = get_session_id()
    allowed, error = check_rate_limit(sid)
    if not allowed:
        return make_response(error, 429)
    
    nonce = request.args.get("nonce", "")
    if not verify_nonce(nonce, sid):
        return make_response("Invalid or missing nonce", 403)
    
    url = request.args.get("url", "")
    preview = request.args.get("preview", "0")
    
    if not url or len(url) > 500:
        return make_response("invalid url length", 400)
    
    # Additional validation
    if not url.startswith("/"):
        return make_response("bad url", 400)
    
    body = internal_dispatch(url, sid)
    
    # Add checksum to cached value
    cache_key = f"{preview}_{sid}"
    CACHE[cache_key] = {
        'body': body,
        'checksum': hashlib.sha256(body.encode()).hexdigest()[:16],
        'timestamp': time.time()
    }
    
    return "ok"

@app.get("/nonce")
def get_nonce():
    sid = get_session_id()
    nonce = generate_nonce(sid)
    return jsonify({"nonce": nonce, "expires_in": 300})

@app.get("/carousel.json")
def carousel():
    sid = get_session_id()
    vary = request.headers.get("X-Preview", "0")
    
    cache_key = f"{vary}_{sid}"
    if vary == "1" and cache_key in CACHE:
        cached = CACHE[cache_key]
        # Verify cache hasn't expired (5 minutes)
        if time.time() - cached['timestamp'] < 300:
            return make_response(cached['body'], 200, [("Content-Type", "application/json")])
    
    return jsonify({"images": ["/static/a.png", "/static/b.png"]})

@app.get("/")
def home():
    return render_template_string(HTML_TEMPLATE)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
