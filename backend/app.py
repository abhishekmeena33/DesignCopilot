import os, json
from flask import Flask, request, jsonify
from dotenv import load_dotenv
from wcag import run_all
from critique import tokenized_fix, ab_variants

load_dotenv()
PORT = int(os.getenv("PORT", "5001"))
app = Flask(__name__)

def load_tokens(url_or_path: str):
    if not url_or_path:
        return {"colors": {"text": "#111111", "primary": "#2D6CDF", "muted": "#6B7280"}, "typography": {"scale": [12,14,16,18,20,24,28,32]}}
    # For demo, treat as local file path
    try:
        with open(url_or_path, "r") as f:
            return json.load(f)
    except Exception:
        return {"colors": {"text": "#111111", "primary": "#2D6CDF", "muted": "#6B7280"}, "typography": {"scale": [12,14,16,18,20,24,28,32]}}

@app.post("/analyze")
def analyze():
    payload = request.get_json(force=True, silent=True) or {}
    graph = payload.get("graph", [])
    tokens = load_tokens(payload.get("tokensUrl", ""))
    issues = run_all(graph)

    # Produce fixes and variants
    fixes = []
    by_id = {n["id"]: n for n in graph}
    for issue in issues:
        node = by_id.get(issue["id"], {})
        fixes.append({
            "nodeId": issue["id"],
            "issue": issue,
            "fix": tokenized_fix(issue, tokens),
            "variants": ab_variants(node, tokens)
        })

    # Telemetry stub
    telemetry = {"issues": len(issues), "nodes": len(graph)}

    return jsonify({"issues": issues, "fixes": fixes, "telemetry": telemetry, "tokensUsed": tokens})

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=PORT, debug=True)
