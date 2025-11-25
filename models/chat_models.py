# backend.py
import os
import openai
from anthropic import Anthropic
from dotenv import load_dotenv
import pandas as pd
import json
from models.prompt import load_prompt, save_prompt

openai.api_key = os.getenv("OPENAI_API_KEY")
anthropic_client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))


def save_chat_history(history):
    df = pd.DataFrame(history)
    df.to_json("chat_history.json", orient="records", force_ascii=False, indent=2)

def get_chatgpt_response(user_message):
    prompts= load_prompt("prompts.json")
    system_prompt = "\n".join([p["content"] for p in prompts]) if prompts else ""
    system_prompt += "\nあなたの回答はすべて日本語で書いてください。"
    messages = [{"role": "system", "content": system_prompt}]
    messages.append({"role": "user", "content": user_message})
    response = openai.chat.completions.create(
        model="gpt-4.1-mini",
        messages=messages
    )
    reply = response.choices[0].message.content.strip()
    save_chat_history(messages + [{"role": "assistant", "content": reply}])
    return reply

def get_claude_response(user_message):
    # GPTと同じようにプロンプトを読み込む
    prompts = load_prompt("prompts.json")
    system_prompt = "\n".join([p["content"] for p in prompts]) if prompts else ""
    system_prompt += "\nあなたの回答はすべて日本語で書いてください。"

    # Anthropicのmessages APIを利用
    response = anthropic_client.messages.create(
        model="claude-3-opus-20240229",  # 好きなモデル名に変更OK
        max_tokens=1024,
        system=system_prompt,
        messages=[
            {
                "role": "user",
                "content": user_message,
            }
        ],
    )

    # Claudeの返答テキスト部分だけを抽出
    reply = "".join(
        block.text for block in response.content
        if block.type == "text"
    ).strip()

    # 簡易履歴保存（形式はGPTと揃えておく）
    history = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_message},
        {"role": "assistant", "content": reply},
    ]
    save_chat_history(history)

    return reply