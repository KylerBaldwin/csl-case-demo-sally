from pydantic import BaseModel
from typing import List, Literal

class ForecastIn(BaseModel):
    balance_now: float
    expected_inflows: float
    invoice_delay_days: int
    payroll_amount: float

class ForecastOut(BaseModel):
    shortfall_pct: int
    p10: float
    p50: float
    p90: float
    trust_score: int
    certainty: int
    data_freshness: int
    sensitivity: int
    bias_pass: bool
    trace_id: str

class RationaleIn(ForecastIn, ForecastOut):
    user_message: str

class DecisionIn(BaseModel):
    trace_id: str
    persona: str
    decision: str
    rationale: str

class Message(BaseModel):
    sender: Literal["user", "sally", "assistant"]
    text: str

class AiRequest(BaseModel):
    message: str
    history: List[Message] = []

class AiResponse(BaseModel):
    text: str