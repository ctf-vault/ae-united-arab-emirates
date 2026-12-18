
from flask import Flask, request, jsonify, render_template_string
FLAG="KUCSC{graphql_persisted_query_field_policy_bypass}"
PUBLIC_PQ_HASH="50fae4d0147303e8af69b8817fe1a62aa9fda9aa41f72eb43c6e36bb20e1d3fe"
app=Flask(__name__)

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>GraphQL API</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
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
            background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            text-align: center;
            margin-bottom: 30px;
            font-size: 2em;
        }
        .info {
            background: #f8f9fa;
            padding: 20px;
            border-radius: 8px;
            margin: 20px 0;
            border-left: 4px solid #f5576c;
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
        <h1>🔮 GraphQL API</h1>
        <div class="info">
            <p><strong>Service:</strong> Product Query System</p>
            <p><strong>Version:</strong> 1.2.0</p>
        </div>
        <div class="status">● Service Running</div>
    </div>
</body>
</html>
"""
@app.get("/static/app.js")
def appjs():
    return "window.PQ='50fae4d0147303e8af69b8817fe1a62aa9fda9aa41f72eb43c6e36bb20e1d3fe';"
def run_query(item, trusted):
    ext=item.get("extensions",{}).get("persistedQuery",{})
    h=ext.get("sha256Hash","")
    op=item.get("operationName","")
    if h==PUBLIC_PQ_HASH or op=="PublicProducts":
        return {"data":{"products":[{"id":"1","name":"chair"},{"id":"2","name":"table"}]}}
    if op=="AdminDownload" and trusted:
        return {"data":{"adminDownloadUrl":"/flag"}}
    return {"errors":[{"message":"forbidden"}]}
@app.post("/graphql")
def graphql():
    body=request.get_json(force=True)
    if isinstance(body, list):
        trusted=any((it.get("extensions",{}).get("persistedQuery",{}).get("sha256Hash","")==PUBLIC_PQ_HASH or it.get("operationName","")=="PublicProducts") for it in body)
        return jsonify([run_query(it, trusted) for it in body])
    else:
        return jsonify(run_query(body, False))
@app.get("/flag")
def flag(): return FLAG
@app.get("/")
def home(): return render_template_string(HTML_TEMPLATE)
if __name__=="__main__": app.run(host="0.0.0.0", port=5000)
