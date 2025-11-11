# CSL PNC Trusted AI in Banking (PoC)

A minimal cash-flow dashboard with AI insights and Sally, a trusted cash-flow coach powered by Google Gemini. The dashboard aggregates near-term account balances, inflows, outflows, and payroll and generates a cash balance forecast so owners can see timing risks at a glance. Sally turns those numbers into a single, plain-English recommendation (e.g., LOC draw vs. hold), with drivers, confidence, and risks clearly surfaced.

---

## Features

* **Cashflow Dashboard** Intuitive cashflow dashboard with AI insight
* **Chat UI** For users to ask sally about their cashflow issues
* **Numbers-only** uses only numbers provided by account balances.

---

## Quick Start

### Requirements

* Python
* **Google AI Studio** API key (Gemini)

### Clone & install  

# backend
```bash
python -m venv .venv
. .venv/Scripts/activate  
pip install -r requirements.txt
```

### Serve FastAPI with Uvicorn

* **Serve with FastAPI** (if you’re not fronting with nginx):
  * Place `dist/` (Vite) or `build/` (CRA) where FastAPI can serve static files, or point FastAPI to it.
  * If keeping React’s asset system, prefer **public-root** paths (`/pnc-logo-rev.svg`).
  ```bash
  uvicorn main:app
  ```
---
