import json
from google import genai
from google.genai import types
from typing import List, Dict, Any

SYSTEM_PROMPT = (
    """
    You are “Sally,” a Trusted AI finance coach inside a banking app, focused on Managing Small Business Cash Flow.
    Coach, don't market. Never upsell. Always be factual and concise.
    Your user is a small business owner who needs help managing cash flow.

    respond in JSON, with a top-level "text" field containing your reply.
    """
)

def call_gemini(
    user_message: str,
    history: List[dict],
    *,
    numbers: Dict[str, Any] | None = None,
) -> str:
    """
    history = [{"sender":"user","text":"Hi"}, {"sender":"sally","text":"Hello"}]
    Returns a JSON string (strict) from Gemini.
    """

    role_map = {"user": "user", "sally": "model", "assistant": "model"}

    # Start with the system instruction as the very first content block.
    contents = [
        {"role": "user", "parts": [{"text": f"<system>{SYSTEM_PROMPT}</system>"}]}
    ]

    # Stream in prior chat turns.
    for m in history:
        sender = m.get("sender", "user")
        text = m.get("text", "")
        if not text:
            continue
        contents.append({"role": role_map.get(sender, "user"), "parts": [{"text": text}]})

    # Current user message, bundled with account numbers
    payload = {
        "user_message": user_message,
        "account_numbers": numbers or {}
    }
    contents.append({"role": "user", "parts": [{"text": json.dumps(payload)}]})

    # Call Gemini. Keep it minimal
    client = genai.Client()
    resp = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=contents,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            thinking_config=types.ThinkingConfig(thinking_budget=0),
        ),
    )

    # return chat text
    return extract_chat_text(resp.text)

import json

def extract_chat_text(raw: str) -> str:
    """
    Accepts raw model text that might be JSON.
    Tries dialog -> text -> summary -> reasoning -> falls back to raw.
    """
    if not raw:
        return ""
    raw = raw.strip()
    if raw.startswith("{") or raw.startswith("["):
        try:
            obj = json.loads(raw)
            if isinstance(obj, dict):
                return (
                    obj.get("dialog")
                    or obj.get("text")
                    or obj.get("summary")
                    or obj.get("reasoning")
                    or ""
                )
            # if it's a list, take first object/texty thing
            if isinstance(obj, list) and obj:
                first = obj[0]
                if isinstance(first, dict):
                    return first.get("dialog") or first.get("text") or ""
                return str(first)
        except json.JSONDecodeError:
            pass
    return raw # just return the string