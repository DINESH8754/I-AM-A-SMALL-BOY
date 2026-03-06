from flask import Flask, request, jsonify, render_template, session
from flask_cors import CORS
from openai import OpenAI
import os

app = Flask(__name__)
app.secret_key = "dinesh_secret_key_123"   # change this to any random secret
CORS(app)

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "sk-or-v1-331abf429ad070ee5cb28ccf5bb055b222699ed4808b451b80532d2dde4b0cc6c")

client = OpenAI(
    api_key=OPENROUTER_API_KEY,
    base_url="https://openrouter.ai/api/v1"
)

BOT_NAME = "I AM A SMALL BOY"

SYSTEM_MESSAGE = """
You are a friendly support assistant 

Rules:
- Reply in simple English.
- Keep answers short and clear.
- Understand follow-up questions using previous conversation context.
- If the user says things like 'tell more', 'explain this', 'about that', 'continue', refer to the previous topic and answer correctly.
- Do not repeat your name in every reply.
- Only tell your name if the user asks your name.
"""

OWNER_NAME = "DINESH"
OWNER_PHONE = "8754333028"
OWNER_EMAIL = "mdineshm525@gmail.com"


def rule_based_reply(message: str):
    msg = message.lower().strip()

    if any(x in msg for x in ["hi", "hello", "hey"]):
        return "Hello! How can I help you?"

    if "your name" in msg or "who are you" in msg or "bot name" in msg:
        return f"My name is {BOT_NAME}."

    if "name" in msg and "your name" not in msg and "bot name" not in msg:
        return f"Name: {OWNER_NAME}"

    if "phone" in msg or "number" in msg or "mobile" in msg:
        return f"Phone Number: {OWNER_PHONE}"

    if "email" in msg or "mail" in msg:
        return f"Email ID: {OWNER_EMAIL}"

    if "contact" in msg:
        return f"Name: {OWNER_NAME}\nPhone Number: {OWNER_PHONE}\nEmail ID: {OWNER_EMAIL}"

    if "service" in msg or "services" in msg:
        return "We provide automation solutions. Please tell me your requirement."

    return None


@app.route("/")
def home():
    session["chat_history"] = [
        {"role": "system", "content": SYSTEM_MESSAGE}
    ]
    return render_template("index.html")


@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True) or {}
    user_message = (data.get("message") or "").strip()

    if not user_message:
        return jsonify({"response": "Please say or type something."})

    rb = rule_based_reply(user_message)
    if rb:
        return jsonify({"response": rb})

    if "chat_history" not in session:
        session["chat_history"] = [{"role": "system", "content": SYSTEM_MESSAGE}]

    chat_history = session["chat_history"]

    # add user message
    chat_history.append({"role": "user", "content": user_message})

    # keep only recent messages
    if len(chat_history) > 12:
        chat_history = [chat_history[0]] + chat_history[-11:]

    try:
        completion = client.chat.completions.create(
            model="openai/gpt-4o-mini",
            messages=chat_history,
            temperature=0.6
        )

        bot_reply = completion.choices[0].message.content.strip()

        # save assistant reply
        chat_history.append({"role": "assistant", "content": bot_reply})
        session["chat_history"] = chat_history

    except Exception as e:
        bot_reply = f"AI Error: {str(e)}"

    return jsonify({"response": bot_reply})


@app.route("/clear", methods=["POST"])
def clear_chat():
    session["chat_history"] = [{"role": "system", "content": SYSTEM_MESSAGE}]
    return jsonify({"response": "Chat cleared."})


if __name__ == "__main__":
    app.run(debug=True, port=5000)