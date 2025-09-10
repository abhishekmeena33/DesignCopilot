# DesignCopilot

Figma plugin + backend to audit, critique, and auto-fix UI frames using WCAG 2.2 heuristics and explainable rules.

## Features
- Parse Figma frames → layout graph (nodes, text, fills, sizes, constraints).
- WCAG 2.2 checks: contrast ratios, tap-target sizes, font scales, basic grid/alignment.
- Rule-based critique engine (server) with draft A/B/C variants and token-grounded fixes.
- Telemetry: iteration time, acceptance rate, rework markers (opt-in).
- One-click "Apply Fix" demo for color/typography suggested patches.

## Repo Structure
```
DesignCopilot/
├─ figma-plugin/
│  ├─ manifest.json
│  ├─ code.js
│  ├─ ui.html
│  ├─ styles.css
├─ backend/
│  ├─ app.py
│  ├─ wcag.py
│  ├─ critique.py
│  ├─ requirements.txt
│  ├─ .env.example
├─ tokens/
│  └─ tokens.json
├─ .gitignore
├─ LICENSE
└─ README.md
```

## Quick Start

### 1) Backend (Flask)
```bash
cd backend
python -m venv .venv && source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env  # set PORT and optional OPENAI_API_KEY / GOOGLE_API_KEY
python app.py
```
Server runs on `http://127.0.0.1:5001` by default.

### 2) Figma Plugin (development)
1. Open Figma Desktop → `Plugins` → `Development` → `New Plugin...` → `Link existing manifest...`
2. Select `DesignCopilot/figma-plugin/manifest.json`
3. Run the plugin on a test file with frames + text layers.

> The plugin performs local checks and can send the layout graph to the backend for deeper critique and token-grounded auto-fixes.

### 3) Tokens
Edit `tokens/tokens.json` for your design-system colors/typography. The backend maps suggested fixes to nearest tokens.

### 4) Telemetry (optional)
The plugin emits anonymous counters; the backend logs basic metrics to stdout. Replace with your own analytics pipeline.

## Notes
- This demo uses **rule-based** critiques by default. You can enable LLM calls by adding an API key in `.env`.
- WCAG checks here are simplified for speed; for production, expand test coverage and color-space handling.
- No external services are required to run the demo.

## License
MIT
