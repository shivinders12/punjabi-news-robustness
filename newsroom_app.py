"""Newsroom Batch Sorter: upload a newspaper CSV/TXT and separate headlines into categories (with multi-label tags)."""

import base64
import json
import os
import re
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import joblib
import pymupdf

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))
from data_prep import clean_text

BUNDLE = joblib.load(os.path.join("models", "punjabi_news_clf.joblib"))
VEC = BUNDLE["vectorizer"]
CLF = BUNDLE["model"]
LE = BUNDLE["label_encoder"]

SAMPLE_NEWSPAPER = [
    "WHO ਨੇ ਵਿਸ਼ਵ ਭਰ ਵਿੱਚ ਨਵੇਂ ਵਾਇਰਸ ਨੂੰ ਲੈ ਕੇ ਸਿਹਤ ਚੇਤਾਵਨੀ ਜਾਰੀ ਕੀਤੀ",
    "World Brain Day ਦਿਮਾਗ ਦੀਆਂ ਖਤਰਨਾਕ ਬਿਮਾਰੀਆਂ ਤੋਂ ਬਚਣਾ ਚਾਹੁੰਦੇ ਹੋ ਤਾਂ ਇਨ੍ਹਾਂ ਸਿਹਤਮੰਦ ਆਦਤਾਂ ਨਾਲ ਕਰ ਲਓ ਦੋਸਤੀ",
    "ਪੁਲਿਸ ਨੇ ਚੋਰੀ ਦੇ ਮਾਮਲੇ ਵਿੱਚ ਦੋ ਮੁਲਜ਼ਮਾਂ ਨੂੰ ਕੀਤਾ ਗ੍ਰਿਫ਼ਤਾਰ, ਜਾਂਚ ਜਾਰੀ",
    "ਅਮਰੀਕਾ ਅਤੇ ਚੀਨ ਦੇ ਰਾਸ਼ਟਰਪਤੀਆਂ ਵਿਚਾਲੇ ਵਿਸ਼ਵ ਵਪਾਰ 'ਤੇ ਹੋਈ ਅਹਿਮ ਬੈਠਕ",
    "ਪੰਜਾਬ ਸਕੂਲ ਸਿੱਖਿਆ ਬੋਰਡ ਵੱਲੋਂ ਦਸਵੀਂ ਅਤੇ ਬਾਰ੍ਹਵੀਂ ਦੀਆਂ ਪ੍ਰੀਖਿਆਵਾਂ ਦੇ ਨਤੀਜੇ ਜਾਰੀ",
    "ਸ਼ੁਭਮਨ ਗਿੱਲ ਨੇ ਹੈਦਰਾਬਾਦ ਚ ਨਿਊਜ਼ੀਲੈਂਡ ਖਿਲਾਫ ਜੜਿਆ ਦੋਹਰਾ ਸੈਂਕੜਾ ਰਿਕਾਰਡ ਬਣਾਉਣ ਵਾਲੇ ਵੇਂ ਭਾਰਤੀ ਖਿਡਾਰੀ ਬਣੇ",
    "International Olympic Committee ne sports players layi nava health fitness test laagu kita",
    "Punjab university vich cyber crime awareness seminar da aayojan kita gaya",
    "Sardi vich sehat da dhyan rakhn layi doctor ne diti khaas salah ate ilaj",
    "Polcie ne theft case vich do accused nu arrest kar ke court ch pesh kita",
    "Bharti hockey team ne match jittya ate tournament vich shandar khed dikhaya",
    "ਅੰਤਰਰਾਸ਼ਟਰੀ ਅਦਾਲਤ ਵਿੱਚ ਵਿਸ਼ਵ ਪੱਧਰੀ ਸਾਈਬਰ ਅਪਰਾਧ ਮਾਮਲੇ 'ਤੇ ਸੁਣਵਾਈ",
    "ਸਰਕਾਰੀ ਸਕੂਲਾਂ ਵਿੱਚ ਵਿਦਿਆਰਥੀਆਂ ਦੀ ਸਿਹਤ ਜਾਂਚ ਲਈ ਮੁਫ਼ਤ ਮੈਡੀਕਲ ਕੈਂਪ ਲਗਾਇਆ ਗਿਆ",
    "ਵਿਸ਼ਵ ਪੰਜਾਬੀ ਸਭਾ ਕਨੇਡਾ ਵੱਲੋਂ ਦੁਬਈ ਟੀਮ ਇਕਾਈ ਦੇ ਪ੍ਰਧਾਨ ਨਿਯੁਕਤ",
    "ਮਾਪੇ ਅਧਿਆਪਕ ਮਿਲਣੀ ਦੌਰਾਨ ਜ਼ਿਲ੍ਹੇ ਦੇ ਸਰਕਾਰੀ ਸਕੂਲਾਂ ਵਿਚ ਰਹੀ ਰੌਣਕ",
]

HTML_PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Punjabi Newsroom Sorter</title>
  <style>
    * { box-sizing: border-box; }
    body {
      font-family: -apple-system, BlinkMacSystemFont, "SF Pro Text", "SF Pro Display", "Helvetica Neue", Arial, sans-serif;
      background: #f5f5f7;
      color: #1d1d1f;
      margin: 0;
      padding: 40px 20px;
      -webkit-font-smoothing: antialiased;
    }
    .container {
      max-width: 920px;
      margin: 0 auto;
      background: #ffffff;
      border: 1px solid #e5e5ea;
      border-radius: 16px;
      padding: 32px;
    }
    h1 { margin: 0 0 6px; font-size: 1.5rem; font-weight: 600; letter-spacing: -0.02em; }
    p.sub { margin: 0 0 22px; color: #6e6e73; font-size: 0.92rem; line-height: 1.45; }
    .controls {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 10px;
      padding: 16px;
      background: #f5f5f7;
      border-radius: 12px;
      margin-bottom: 20px;
    }
    button, .file-label {
      cursor: pointer;
      font-family: inherit;
      border-radius: 8px;
      padding: 8px 14px;
      font-size: 0.85rem;
      font-weight: 500;
      border: 1px solid #d2d2d7;
      background: #ffffff;
      color: #1d1d1f;
      display: inline-block;
    }
    button:hover, .file-label:hover { background: #f0f0f3; }
    .primary-btn {
      background: #0071e3;
      border-color: #0071e3;
      color: #ffffff;
    }
    .primary-btn:hover { background: #0077ed; }
    input[type="file"] { display: none; }
    .thresh-box {
      margin-left: auto;
      display: flex;
      align-items: center;
      gap: 8px;
      font-size: 0.84rem;
      color: #6e6e73;
    }
    .summary-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(120px, 1fr));
      gap: 10px;
      margin-bottom: 20px;
      display: none;
    }
    .stat-card {
      border: 1px solid #e5e5ea;
      border-radius: 10px;
      padding: 12px 14px;
      cursor: pointer;
      background: #ffffff;
    }
    .stat-card.active {
      border-color: #0071e3;
      background: #f5f9ff;
    }
    .stat-name { font-size: 0.8rem; color: #6e6e73; }
    .stat-num { font-size: 1.35rem; font-weight: 600; margin-top: 2px; }
    .toolbar {
      display: none;
      align-items: center;
      justify-content: space-between;
      margin-bottom: 12px;
    }
    table {
      width: 100%;
      border-collapse: collapse;
      font-size: 0.88rem;
      display: none;
    }
    th, td {
      text-align: left;
      padding: 10px 12px;
      border-bottom: 1px solid #e5e5ea;
      vertical-align: top;
    }
    th { color: #6e6e73; font-weight: 500; font-size: 0.8rem; }
    .tag {
      display: inline-block;
      padding: 2px 9px;
      border-radius: 999px;
      font-size: 0.78rem;
      font-weight: 500;
      background: #f5f5f7;
      color: #1d1d1f;
      margin-right: 4px;
      margin-bottom: 2px;
    }
    .tag.primary { background: #e8f2ff; color: #0071e3; }
  </style>
</head>
<body>
  <div class="container">
    <h1>Punjabi Newsroom Batch Sorter</h1>
    <p class="sub">Upload a newspaper CSV, TXT, or PDF file (Gurmukhi, Romanized, or English-mixed). Headlines are separated by category with secondary multi-label tags when a story spans two topics (e.g., Health + World).</p>

    <div class="controls">
      <label class="file-label" for="fileInput">Upload CSV / TXT / PDF</label>
      <input id="fileInput" type="file" accept=".csv,.txt,.pdf" onchange="handleFile(event)" />
      <button class="primary-btn" onclick="loadSample()">Load Sample Newspaper (15 Headlines)</button>
      <div class="thresh-box">
        <span>Multi-label threshold:</span>
        <input id="thresh" type="range" min="15" max="45" value="25" oninput="updateThresh()" />
        <strong id="threshVal" style="color:#1d1d1f;">25%</strong>
      </div>
    </div>

    <div id="statusMsg" style="display:none;padding:12px 14px;border-radius:10px;background:#fff5f5;border:1px solid #fecaca;color:#991b1b;font-size:0.86rem;margin-bottom:16px;"></div>

    <div id="summaryGrid" class="summary-grid"></div>

    <div id="toolbar" class="toolbar">
      <span id="filterLabel" style="font-size:0.86rem;color:#6e6e73;">Showing all headlines</span>
      <button onclick="downloadCSV()">Download Filtered CSV</button>
    </div>

    <table id="resultsTable">
      <thead>
        <tr>
          <th style="width:52%;">Headline</th>
          <th style="width:18%;">Primary</th>
          <th style="width:18%;">Secondary</th>
          <th style="width:12%;">Confidence</th>
        </tr>
      </thead>
      <tbody id="tableBody"></tbody>
    </table>
  </div>

  <script>
    let rawResults = [];
    let activeFilter = "ALL";

    function updateThresh() {
      const v = document.getElementById("thresh").value;
      document.getElementById("threshVal").textContent = v + "%";
      if (rawResults.length > 0) render();
    }

    function handleFile(ev) {
      const file = ev.target.files[0];
      if (!file) return;
      if (file.name.toLowerCase().endsWith(".pdf")) {
        const reader = new FileReader();
        reader.onload = async function(e) {
          const b64 = e.target.result.split(",")[1];
          const res = await fetch("/classify_pdf", {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify({pdf_base64: b64})
          });
          const data = await res.json();
          const msg = document.getElementById("statusMsg");
          if (data.warning) {
            msg.textContent = data.warning;
            msg.style.display = "block";
          } else {
            msg.style.display = "none";
          }
          rawResults = data.results || [];
          activeFilter = "ALL";
          render();
        };
        reader.readAsDataURL(file);
        return;
      }
      const reader = new FileReader();
      reader.onload = function(e) {
        const lines = e.target.result.split(/\\r?\\n/).map(s => s.trim()).filter(Boolean);
        // Strip header row if CSV has 'text' or 'headline'
        const firstLower = (lines[0] || "").toLowerCase();
        const startIdx = (firstLower === "text" || firstLower === "headline" || firstLower.startsWith("text,") || firstLower.startsWith("headline,")) ? 1 : 0;
        const headlines = lines.slice(startIdx).map(line => {
          // If CSV with comma, take first column (handling quotes lightly)
          if (line.startsWith('"')) {
            const endQ = line.indexOf('"', 1);
            if (endQ > 1) return line.slice(1, endQ);
          }
          return line.split(",")[0].trim();
        }).filter(Boolean);
        classifyBatch(headlines);
      };
      reader.readAsText(file, "UTF-8");
    }

    async function loadSample() {
      const res = await fetch("/sample");
      const data = await res.json();
      classifyBatch(data.headlines);
    }

    async function classifyBatch(headlines) {
      if (!headlines.length) return;
      document.getElementById("statusMsg").style.display = "none";
      const res = await fetch("/classify_batch", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({headlines})
      });
      const data = await res.json();
      rawResults = data.results;
      activeFilter = "ALL";
      render();
    }

    function getEnriched() {
      const t = parseInt(document.getElementById("thresh").value, 10) / 100.0;
      return rawResults.map(r => {
        const sorted = r.probs;
        const primary = sorted[0];
        const secondary = (sorted[1] && sorted[1].prob >= t) ? sorted[1] : null;
        return { ...r, primary: primary.label, primaryProb: primary.prob, secondary: secondary ? secondary.label : "" };
      });
    }

    function render() {
      const items = getEnriched();
      const cats = ["ALL", "Health", "Crime", "World", "Education", "Sports"];
      const counts = { ALL: items.length, Health: 0, Crime: 0, World: 0, Education: 0, Sports: 0 };
      items.forEach(it => {
        if (counts[it.primary] !== undefined) counts[it.primary]++;
        if (it.secondary && counts[it.secondary] !== undefined) counts[it.secondary]++;
      });

      const grid = document.getElementById("summaryGrid");
      grid.style.display = "grid";
      grid.innerHTML = cats.map(c => `
        <div class="stat-card ${activeFilter === c ? 'active' : ''}" onclick="setFilter('${c}')">
          <div class="stat-name">${c === 'ALL' ? 'All Headlines' : c}</div>
          <div class="stat-num">${counts[c]}</div>
        </div>
      `).join("");

      const filtered = activeFilter === "ALL"
        ? items
        : items.filter(it => it.primary === activeFilter || it.secondary === activeFilter);

      document.getElementById("toolbar").style.display = "flex";
      document.getElementById("filterLabel").textContent =
        activeFilter === "ALL" ? `Showing all ${filtered.length} headlines` : `Showing ${filtered.length} headlines tagged "${activeFilter}"`;

      const table = document.getElementById("resultsTable");
      table.style.display = "table";
      document.getElementById("tableBody").innerHTML = filtered.map(it => `
        <tr>
          <td>${escapeHtml(it.headline)}</td>
          <td><span class="tag primary">${it.primary}</span></td>
          <td>${it.secondary ? `<span class="tag">${it.secondary}</span>` : `<span style="color:#aeaeb2;">—</span>`}</td>
          <td style="color:#6e6e73;font-variant-numeric:tabular-nums;">${(it.primaryProb * 100).toFixed(1)}%</td>
        </tr>
      `).join("");
    }

    function setFilter(c) {
      activeFilter = c;
      render();
    }

    function escapeHtml(str) {
      return str.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
    }

    function downloadCSV() {
      const items = getEnriched();
      const filtered = activeFilter === "ALL"
        ? items
        : items.filter(it => it.primary === activeFilter || it.secondary === activeFilter);
      const rows = [["headline", "primary_category", "secondary_category", "confidence"]];
      filtered.forEach(it => {
        rows.push([
          `"${it.headline.replace(/"/g, '""')}"`,
          it.primary,
          it.secondary || "",
          (it.primaryProb * 100).toFixed(1) + "%"
        ]);
      });
      const csvContent = "\\uFEFF" + rows.map(r => r.join(",")).join("\\n");
      const blob = new Blob([csvContent], { type: "text/csv;charset=utf-8;" });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `punjabi_news_${activeFilter.toLowerCase()}.csv`;
      a.click();
      URL.revokeObjectURL(url);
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
            page = HTML_PAGE.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(page)))
            self.end_headers()
            self.wfile.write(page)
        elif self.path == "/sample":
            self._send_json({"headlines": SAMPLE_NEWSPAPER})
        else:
            self.send_error(404)

    def _classify_headlines(self, headlines):
        cleaned = [clean_text(h) for h in headlines]
        X = VEC.transform(cleaned)
        probs_mat = CLF.predict_proba(X)
        results = []
        for h, probs in zip(headlines, probs_mat):
            prob_list = sorted(
                [{"label": str(lbl), "prob": float(p)} for lbl, p in zip(LE.classes_, probs)],
                key=lambda x: x["prob"],
                reverse=True,
            )
            results.append({"headline": h, "probs": prob_list})
        return results

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        payload = json.loads(self.rfile.read(length).decode("utf-8"))
        if self.path == "/classify_batch":
            headlines = payload.get("headlines", [])
            results = self._classify_headlines(headlines) if headlines else []
            self._send_json({"results": results})
        elif self.path == "/classify_pdf":
            pdf_bytes = base64.b64decode(payload.get("pdf_base64", ""))
            doc = pymupdf.open(stream=pdf_bytes, filetype="pdf")

            # Collect blocks with their dominant font size so we can keep only larger headline text
            all_spans = []
            blocks_with_size = []
            for page in doc:
                d = page.get_text("dict")
                for b in d.get("blocks", []):
                    if b.get("type") != 0:
                        continue
                    block_texts = []
                    block_sizes = []
                    for ln in b.get("lines", []):
                        for sp in ln.get("spans", []):
                            t = sp.get("text", "").strip()
                            if t:
                                block_texts.append(t)
                                block_sizes.append(sp.get("size", 0))
                                all_spans.append((t, sp.get("size", 0)))
                    full_b = re.sub(r"\s+", " ", " ".join(block_texts)).strip()
                    if full_b and block_sizes:
                        avg_sz = sum(block_sizes) / len(block_sizes)
                        blocks_with_size.append((full_b, avg_sz))

            if not blocks_with_size:
                self._send_json({
                    "results": [],
                    "warning": "No selectable text found in this PDF (it appears to be a scanned/image-based PDF). Please upload a text-based Unicode PDF, CSV, or TXT file."
                })
                return

            full_sample = " ".join(t for t, _ in blocks_with_size[:40])
            has_gurmukhi = bool(re.search(r"[\u0A00-\u0A7F]", full_sample))
            symbol_noise = len(re.findall(r"[√∆‰πËÒ≈∑∫≤≥±°ªº¿¡¬ƒ]", full_sample))
            if not has_gurmukhi and symbol_noise >= 5:
                self._send_json({
                    "results": [],
                    "warning": "This PDF uses a legacy non-Unicode Gurmukhi font (e.g., Asees/Satluj/AnmolLipi), which extracts as symbols instead of Punjabi Unicode. For a true Unicode PDF, open punjabitribuneonline.com or bbc.com/punjabi in your browser and press Ctrl+P → Save as PDF (or test with sample_punjabi_newspaper.pdf)."
                })
                return

            # Keep only blocks in larger headline font sizes
            sizes_sorted = sorted(sz for _, sz in all_spans if sz > 0)
            median_sz = sizes_sorted[len(sizes_sorted) // 2] if sizes_sorted else 10.0
            max_sz = sizes_sorted[-1] if sizes_sorted else 12.0
            # If PDF has mixed sizes (like a news webpage), require > median; if uniform, keep >= 90% of max
            min_headline_sz = max(median_sz * 1.12, 11.0) if max_sz > median_sz * 1.18 else max_sz * 0.85

            seen = set()
            lines = []
            noise_re = re.compile(r"(https?://|www\.|@|Regd\. No\.|ਘੰਟੇ ਪਹਿਲਾਂ|ਮਿੰਟ ਪਹਿਲਾਂ|BBC News|^\d{1,2}/\d{1,2}/\d{2})", re.I)
            for txt, sz in blocks_with_size:
                if sz < min_headline_sz:
                    continue
                if noise_re.search(txt):
                    continue
                if len(re.findall(r"[\u0A00-\u0A7Fa-zA-Z]", txt)) < 15:
                    continue
                if txt not in seen:
                    seen.add(txt)
                    lines.append(txt)

            if not lines:
                self._send_json({
                    "results": [],
                    "warning": "No larger-font Punjabi or Romanized headlines could be extracted from this PDF."
                })
            else:
                results = self._classify_headlines(lines)
                self._send_json({"results": results})
        else:
            self.send_error(404)

    def log_message(self, format, *args):
        pass


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8001))
    server = ThreadingHTTPServer(("0.0.0.0", port), Handler)
    print(f"Newsroom Batch Sorter running at http://localhost:{port}")
    server.serve_forever()
