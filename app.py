"""Enterprise AI Customer Support Chatbot - Flask backend powered by Groq LLM."""

import os
import uuid

from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request
from groq import Groq

# override=True: values in .env win over any variable already set in the terminal/OS
load_dotenv(override=True)

app = Flask(__name__)

GROQ_API_KEY = (os.getenv("GROQ_API_KEY") or "").strip().strip('"').strip("'") or None
GROQ_MODEL = (os.getenv("GROQ_MODEL") or "openai/gpt-oss-120b").strip().strip('"').strip("'")
PREFERRED_MODELS = ["openai/gpt-oss-120b", "llama-3.3-70b-versatile",
                    "openai/gpt-oss-20b", "llama-3.1-8b-instant"]
print(f"[startup] Using model: {GROQ_MODEL} | API key loaded: {bool(GROQ_API_KEY)}")
MAX_HISTORY = 20          # max messages (user + assistant) kept per conversation
MAX_MESSAGE_LENGTH = 2000  # characters

SYSTEM_PROMPT = (
    "You are an enterprise customer support assistant. Help users politely and "
    "provide accurate information. Keep answers clear, concise and professional. "
    "If you do not know something or it requires account-specific access, say so "
    "honestly and offer to escalate the issue to a human support agent. "
    "Never invent order numbers, policies, prices or personal data."
)

# In-memory conversation store: {session_id: [{"role": ..., "content": ...}, ...]}
# NOTE: on serverless platforms (e.g. Vercel) memory may reset between cold starts.
# To make memory robust, the frontend also sends its own history (see below).
conversations = {}

if GROQ_API_KEY and GROQ_API_KEY.startswith("sk-"):
    print("WARNING: GROQ_API_KEY looks like an OpenAI key (sk-...). "
          "Groq keys start with 'gsk_'. Get one at https://console.groq.com")

client = Groq(api_key=GROQ_API_KEY) if GROQ_API_KEY else None


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/health")
def health():
    return jsonify({"status": "ok", "api_key_configured": bool(GROQ_API_KEY)})


@app.route("/chat", methods=["POST"])
def chat():
    # --- Error handling: missing API key ---
    if client is None:
        return jsonify({
            "error": "Server is not configured: GROQ_API_KEY is missing. "
                     "Add it to your .env file (or Vercel environment variables)."
        }), 500

    data = request.get_json(silent=True) or {}
    message = (data.get("message") or "").strip()

    # --- Error handling: empty message ---
    if not message:
        return jsonify({"error": "Message cannot be empty."}), 400
    if len(message) > MAX_MESSAGE_LENGTH:
        return jsonify({
            "error": f"Message is too long (max {MAX_MESSAGE_LENGTH} characters)."
        }), 400

    session_id = data.get("session_id") or str(uuid.uuid4())

    # --- Conversation memory ---
    history = conversations.get(session_id)
    if history is None:
        # Restore from client-provided history if server memory was lost
        client_history = data.get("history") or []
        history = [
            {"role": m["role"], "content": str(m["content"])[:MAX_MESSAGE_LENGTH]}
            for m in client_history
            if isinstance(m, dict)
            and m.get("role") in ("user", "assistant")
            and m.get("content")
        ][-MAX_HISTORY:]
    history.append({"role": "user", "content": message})
    history = history[-MAX_HISTORY:]

    messages = [{"role": "system", "content": SYSTEM_PROMPT}] + history

    # --- Error handling: API errors ---
    global GROQ_MODEL
    try:
        try:
            completion = client.chat.completions.create(
                model=GROQ_MODEL, messages=messages, temperature=0.5, max_tokens=700,
            )
        except Exception as first_exc:  # noqa: BLE001
            if getattr(first_exc, "status_code", None) != 404:
                raise
            # Model not available for this account: pick one that is.
            available = [m.id for m in client.models.list().data]
            app.logger.warning("Model %s unavailable. Account models: %s", GROQ_MODEL, available)
            chosen = next((m for m in PREFERRED_MODELS if m in available), None)
            if chosen is None:
                chosen = next((m for m in available if "whisper" not in m
                               and "guard" not in m and "tts" not in m), None)
            if chosen is None:
                raise
            GROQ_MODEL = chosen
            app.logger.warning("Switched to model: %s", GROQ_MODEL)
            completion = client.chat.completions.create(
                model=GROQ_MODEL, messages=messages, temperature=0.5, max_tokens=700,
            )
        reply = (completion.choices[0].message.content or "").strip()
    except Exception as exc:  # noqa: BLE001
        status = getattr(exc, "status_code", None)
        app.logger.error("Groq API error (status=%s, model=%s): %s", status, GROQ_MODEL, exc)
        history.pop()  # drop the unanswered user message
        conversations[session_id] = history

        if status == 401:
            msg = ("Invalid API key. Groq keys start with 'gsk_' - get one free at "
                   "console.groq.com and put it in GROQ_API_KEY.")
        elif status in (400, 404):
            msg = (f"Model '{GROQ_MODEL}' was not found or is not allowed. Use a valid "
                   "Groq model such as 'llama-3.3-70b-versatile' in GROQ_MODEL.")
        elif status == 429:
            msg = "Rate limit reached on the Groq API. Please wait a moment and retry."
        else:
            msg = ("Sorry, the AI service is temporarily unavailable. "
                   "Please try again in a moment.")
        return jsonify({"error": msg}), 502

    history.append({"role": "assistant", "content": reply})
    conversations[session_id] = history[-MAX_HISTORY:]

    return jsonify({"reply": reply, "session_id": session_id})


@app.route("/reset", methods=["POST"])
def reset():
    data = request.get_json(silent=True) or {}
    conversations.pop(data.get("session_id"), None)
    return jsonify({"status": "cleared"})


if __name__ == "__main__":
    app.run(debug=os.getenv("FLASK_DEBUG", "0") == "1", port=int(os.getenv("PORT", 5000)))