import os, json
from datetime import datetime
from fastapi import FastAPI, Header, HTTPException, Depends
from fastapi.staticfiles import StaticFiles
from starlette.responses import FileResponse
from models.schemas import ForecastIn, ForecastOut, RationaleIn, DecisionIn, AiRequest, AiResponse
from services.sally import call_gemini
from services.forecast import forecast_math
from services.rationale import generate_rationale

if os.getenv("ENV") != "prod":
    from dotenv import load_dotenv
    load_dotenv()

API_KEY = os.getenv("API_KEY")
ENV = os.getenv("ENV", "dev")

app = FastAPI(title="Cash Flow Coach API")

def require_api_key(x_api_key: str | None = Header(default=None)):
    if API_KEY and x_api_key != API_KEY:
        raise HTTPException(status_code=401, detail="Invalid or missing API key")

@app.post("/api/forecast", response_model=ForecastOut, dependencies=[Depends(require_api_key)])
def api_forecast(inp: ForecastIn):
    out = forecast_math(inp.balance_now, inp.expected_inflows, inp.invoice_delay_days, inp.payroll_amount)
    trace_id = f"TRACE-{datetime.utcnow().strftime('%Y%m%dT%H%M%S')}"
    return {**out, "trace_id": trace_id}

@app.post("/api/rationale", dependencies=[Depends(require_api_key)])
def api_rationale(inp: RationaleIn):
    payload = {
        "balance_now": inp.balance_now,
        "expected_inflows_10d": inp.expected_inflows,
        "invoice_delay_days": inp.invoice_delay_days,
        "payroll_amount": inp.payroll_amount,
        "shortfall_pct": inp.shortfall_pct,
        "p10": round(inp.p10),
        "p50": round(inp.p50),
        "p90": round(inp.p90),
        "trust_score": inp.trust_score,
        "certainty": inp.certainty,
        "data_freshness": inp.data_freshness,
        "sensitivity": inp.sensitivity,
        "bias_pass": inp.bias_pass,
    }
    return generate_rationale(payload, inp.user_message)

@app.post("/api/decision", dependencies=[Depends(require_api_key)])
def api_decision(inp: DecisionIn):
    os.makedirs("logs", exist_ok=True)
    with open("logs/decisions.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps({"ts": datetime.utcnow().isoformat(), **inp.dict()}) + "\n")
    return {"status": "ok"}

@app.post("/api/ai", response_model=AiResponse)
async def ai_endpoint(req: AiRequest):
    account_numbers ={
        "currency": "USD",
        "balance_now": 12450,
        "window_days": 10,
        "inflows_window_total": 18200,
        "inflows_pending_invoices_count": 3,
        "outflows_window_total": 27300,
        "outflows_includes": ["payroll"],
        "payroll_next_amount": 22100,
        "payroll_next_date": "2025-10-10",
    }
    history_dicts = [m.model_dump() for m in req.history]
    reply = call_gemini(req.message, history_dicts, numbers=account_numbers)
    return {"text": reply}

# Serve React SPA from ./www
app.mount("/", StaticFiles(directory="www", html=True), name="spa")

@app.get("/{full_path:path}")
def spa_fallback(full_path: str):
    index_path = os.path.join("www", "index.html")
    if os.path.exists(index_path):
        return FileResponse(index_path)
    return {"status": "ok"}
