# app.py
import os
from flask import Flask, request, jsonify, render_template
from models.chat_models import get_chatgpt_response, get_claude_response
app = Flask(__name__, template_folder="templates")

@app.route("/", methods=["GET"])
def index():
    return render_template("index.html")

@app.route("/prompt")
def prompt_ui():
    return render_template("prompt.html")

from models.chat_models import get_chatgpt_response, get_claude_response
@app.route("/chat", methods=["POST"])
def chat():
    data = request.json
    model = data.get("model")
    message = data.get("message")

    if model == "claude":
        response = get_claude_response(message)
    else:
        # デフォルトはGPT扱い
        response = get_chatgpt_response(message)

    return jsonify({"response": response})

#app.register_blueprint(prompt_api)  


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)

