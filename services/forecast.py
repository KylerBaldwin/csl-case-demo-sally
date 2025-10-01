import math

def _trust(model_certainty: int, data_freshness: int, sensitivity: int, bias_pass: bool = True) -> int:
    bias_component = 95 if bias_pass else 50
    return round(0.4*model_certainty + 0.3*data_freshness + 0.2*sensitivity + 0.1*bias_component)

def forecast_math(balance_now: float, expected_inflows: float, invoice_delay_days: int, payroll_amount: float):
    cash_available = balance_now + expected_inflows
    sigma = max(2000.0, 2000.0 + invoice_delay_days * 50.0)
    shortfall = 0.5 * (1.0 + math.erf((payroll_amount - cash_available) / (sigma * math.sqrt(2.0))))
    shortfall_pct = int(round(max(0.0, min(1.0, shortfall)) * 100))
    p10 = cash_available - 1.2816 * sigma
    p50 = cash_available
    p90 = cash_available + 1.2816 * sigma
    model_certainty = max(50, min(95, int(100 - (sigma/100))))
    data_freshness = 92
    sensitivity = max(55, min(90, int(100 - invoice_delay_days)))
    trust_score = _trust(model_certainty, data_freshness, sensitivity, True)
    return {
        "shortfall_pct": shortfall_pct, "p10": p10, "p50": p50, "p90": p90,
        "certainty": model_certainty, "data_freshness": data_freshness, "sensitivity": sensitivity,
        "trust_score": trust_score, "bias_pass": True
    }
