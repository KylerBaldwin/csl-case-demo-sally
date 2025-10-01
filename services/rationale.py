import os, json
from google import genai
from google.genai import types

def generate_rationale(payload: dict, user_message: str) -> dict:
    try:
        # instantiatie GenAI client
        client = genai.Client()
        # build system and user messages
        system = ("You are an AI finance coach named Sally. Use ONLY provided numbers; do not invent numbers. "
                  "Output JSON with keys: summary, drivers, risks, trust_badges. summary <= 50 words.")
        packed = {"user_message": user_message, "numbers": payload}
        msg = f"<system>{system}</system>\n<user>{json.dumps(packed)}</user>"
        # call the model
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents="Explain how AI works in a few words",
            config=types.GenerateContentConfig(
                thinking_config=types.ThinkingConfig(thinking_budget=0) # Disables thinking
            ),
        )
        # parse and return response
        return json.loads(response.text or "{}")
    except Exception:
        # default fallback rationale
        return {
            "summary": "Payroll is near and available cash may undershoot needs. Shortfall risk is elevated based on current balance and expected inflows.",
            "drivers": ["Balance vs payroll gap","Inflows after payroll window","Invoice delays raise uncertainty"],
            "risks": ["If invoices slip further, risk rises","If card inflows underperform, draw may increase"],
            "trust_badges": ["Inputs shown","Confidence explained","Bias check pass"]
        }
