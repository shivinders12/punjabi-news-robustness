"""Lightweight web app to test the Punjabi News Classification model."""

import json
import os
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import joblib

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))
from data_prep import clean_text
from noise import apply_condition

BUNDLE = joblib.load(os.path.join("models", "punjabi_news_clf.joblib"))
VEC = BUNDLE["vectorizer"]
CLF = BUNDLE["model"]
LE = BUNDLE["label_encoder"]

SAMPLES = [
    ("Health", "ਸਿਹਤ ਵਿਭਾਗ ਵੱਲੋਂ ਡੇਂਗੂ ਦੀ ਰੋਕਥਾਮ ਲਈ ਵਿਸ਼ੇਸ਼ ਜਾਗਰੂਕਤਾ ਮੁਹਿੰਮ ਸ਼ੁਰੂ"),
    ("Crime", "ਪੁਲਿਸ ਨੇ ਚੋਰੀ ਦੇ ਮਾਮਲੇ ਵਿੱਚ ਦੋ ਮੁਲਜ਼ਮਾਂ ਨੂੰ ਕੀਤਾ ਗ੍ਰਿਫ਼ਤਾਰ, ਜਾਂਚ ਜਾਰੀ"),
    ("World", "ਅਮਰੀਕਾ ਅਤੇ ਚੀਨ ਦੇ ਰਾਸ਼ਟਰਪਤੀਆਂ ਵਿਚਾਲੇ ਵਿਸ਼ਵ ਵਪਾਰ 'ਤੇ ਹੋਈ ਅਹਿਮ ਬੈਠਕ"),
    ("Education", "ਪੰਜਾਬ ਸਕੂਲ ਸਿੱਖਿਆ ਬੋਰਡ ਵੱਲੋਂ ਦਸਵੀਂ ਅਤੇ ਬਾਰ੍ਹਵੀਂ ਦੀਆਂ ਪ੍ਰੀਖਿਆਵਾਂ ਦੇ ਨਤੀਜੇ ਜਾਰੀ"),
    ("Sports", "ਭਾਰਤੀ ਹਾਕੀ ਟੀਮ ਨੇ ਸ਼ਾਨਦਾਰ ਪ੍ਰਦਰਸ਼ਨ ਕਰਦੇ ਹੋਏ ਟੂਰਨਾਮੈਂਟ ਦਾ ਫਾਈਨਲ ਮੈਚ ਜਿੱਤਿਆ"),
]

HTML_PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Punjabi News Classifier</title>
  <style>
    * { box-sizing: border-box; }
    body {
      font-family: -apple-system, BlinkMacSystemFont, "SF Pro Text", "SF Pro Display", "Helvetica Neue", Arial, sans-serif;
      background: #f5f5f7;
      color: #1d1d1f;
      margin: 0;
      padding: 48px 20px;
      -webkit-font-smoothing: antialiased;
    }
    .container {
      max-width: 680px;
      margin: 0 auto;
      background: #ffffff;
      border: 1px solid #e5e5ea;
      border-radius: 16px;
      padding: 32px;
    }
    h1 {
      margin: 0 0 6px;
      font-size: 1.5rem;
      font-weight: 600;
      letter-spacing: -0.02em;
      color: #1d1d1f;
    }
    p.sub {
      margin: 0 0 24px;
      color: #6e6e73;
      font-size: 0.92rem;
      line-height: 1.45;
    }
    .samples {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 8px;
      margin-bottom: 14px;
    }
    .label-muted {
      color: #6e6e73;
      font-size: 0.82rem;
      margin-right: 4px;
    }
    button {
      cursor: pointer;
      font-family: inherit;
      border-radius: 8px;
      padding: 7px 13px;
      font-size: 0.84rem;
      font-weight: 500;
      border: 1px solid #d2d2d7;
      background: #ffffff;
      color: #1d1d1f;
      transition: background 0.15s, border-color 0.15s;
    }
    button:hover {
      background: #f5f5f7;
      border-color: #b8b8bd;
    }
    .sample-btn {
      background: #f5f5f7;
      border-color: transparent;
      border-radius: 999px;
      padding: 6px 12px;
      font-size: 0.82rem;
    }
    .sample-btn:hover {
      background: #e8e8ed;
    }
    textarea {
      width: 100%;
      min-height: 96px;
      border-radius: 10px;
      border: 1px solid #d2d2d7;
      background: #ffffff;
      color: #1d1d1f;
      padding: 12px 14px;
      font-family: inherit;
      font-size: 1rem;
      line-height: 1.5;
      resize: vertical;
      outline: none;
    }
    textarea:focus {
      border-color: #0071e3;
    }
    .actions {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 8px;
      margin-top: 12px;
    }
    .predict-btn {
      margin-left: auto;
      background: #0071e3;
      border-color: #0071e3;
      color: #ffffff;
      padding: 8px 18px;
      font-weight: 500;
    }
    .predict-btn:hover {
      background: #0077ed;
      border-color: #0077ed;
    }
    .result {
      margin-top: 24px;
      padding-top: 20px;
      border-top: 1px solid #e5e5ea;
      display: none;
    }
    .result-head {
      display: flex;
      align-items: center;
      justify-content: space-between;
      margin-bottom: 14px;
    }
    .result-title {
      font-size: 0.88rem;
      color: #6e6e73;
    }
    .pred-badge {
      font-weight: 600;
      font-size: 1.05rem;
      color: #1d1d1f;
    }
    .bar-row {
      display: flex;
      align-items: center;
      margin-top: 9px;
      gap: 12px;
      font-size: 0.86rem;
    }
    .bar-label {
      width: 86px;
      color: #1d1d1f;
    }
    .bar-track {
      flex: 1;
      background: #f5f5f7;
      border-radius: 999px;
      height: 8px;
      overflow: hidden;
    }
    .bar-fill {
      height: 100%;
      background: #0071e3;
      border-radius: 999px;
      transition: width 0.2s ease;
    }
    .bar-pct {
      width: 48px;
      text-align: right;
      color: #6e6e73;
      font-variant-numeric: tabular-nums;
    }
  </style>
</head>
<body>
  <div class="container">
    <h1>Punjabi News Classifier</h1>
    <p class="sub">Char n-gram TF-IDF + Logistic Regression trained on clean, Romanized, typo-noisy, and English-mixed headlines.</p>

    <div class="samples">
      <span class="label-muted">Samples:</span>
      __SAMPLE_BUTTONS__
    </div>

    <textarea id="headline" placeholder="Enter a Punjabi, Romanized, or English-mixed news headline..."></textarea>

    <div class="actions">
      <button onclick="applyNoise('romanized')">Romanize</button>
      <button onclick="applyNoise('typo_20')">20% Typos</button>
      <button onclick="applyNoise('english_mix')">English Mix</button>
      <button onclick="applyNoise('combined')">Romanized + Typos</button>
      <button class="predict-btn" onclick="predict()">Predict</button>
    </div>

    <div id="result" class="result">
      <div class="result-head">
        <span class="result-title">Predicted Category</span>
        <span id="predLabel" class="pred-badge"></span>
      </div>
      <div id="bars"></div>
    </div>
  </div>

  <script>
    function setSample(txt) {
      document.getElementById('headline').value = txt;
      predict();
    }
    async function applyNoise(cond) {
      const text = document.getElementById('headline').value;
      if (!text.trim()) return;
      const res = await fetch('/noise', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({text, condition: cond})
      });
      const data = await res.json();
      document.getElementById('headline').value = data.text;
      predict();
    }
    async function predict() {
      const text = document.getElementById('headline').value;
      if (!text.trim()) return;
      const res = await fetch('/predict', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({text})
      });
      const data = await res.json();
      document.getElementById('result').style.display = 'block';
      document.getElementById('predLabel').textContent = data.prediction;
      const bars = document.getElementById('bars');
      bars.innerHTML = data.probabilities.map(p => `
        <div class="bar-row">
          <div class="bar-label">${p.label}</div>
          <div class="bar-track"><div class="bar-fill" style="width:${(p.prob*100).toFixed(1)}%"></div></div>
          <div class="bar-pct">${(p.prob*100).toFixed(1)}%</div>
        </div>
      `).join('');
    }
  </script>
</body>
</html>
"""


class Handler(BaseHTTPRequestHandler):
    def _send_json(self, obj, status=200):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/":
            btns = "".join(
                f'<button class="sample-btn" onclick="setSample({json.dumps(txt)})">{cat}</button>'
                for cat, txt in SAMPLES
            )
            page = HTML_PAGE.replace("__SAMPLE_BUTTONS__", btns).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(page)))
            self.end_headers()
            self.wfile.write(page)
        else:
            self.send_error(404)

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        payload = json.loads(self.rfile.read(length).decode("utf-8"))
        text = payload.get("text", "")

        if self.path == "/noise":
            cond = payload.get("condition", "clean")
            noisy = apply_condition(clean_text(text), cond, seed=42)
            self._send_json({"text": noisy})
        elif self.path == "/predict":
            cleaned = clean_text(text)
            X = VEC.transform([cleaned])
            probs = CLF.predict_proba(X)[0]
            idx = int(probs.argmax())
            pred = LE.inverse_transform([idx])[0]
            prob_list = sorted(
                [
                    {"label": str(lbl), "prob": float(p)}
                    for lbl, p in zip(LE.classes_, probs)
                ],
                key=lambda x: x["prob"],
                reverse=True,
            )
            self._send_json({"prediction": str(pred), "probabilities": prob_list})
        else:
            self.send_error(404)

    def log_message(self, format, *args):
        pass


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    server = ThreadingHTTPServer(("0.0.0.0", port), Handler)
    print(f"Server running at http://localhost:{port}")
    server.serve_forever()
