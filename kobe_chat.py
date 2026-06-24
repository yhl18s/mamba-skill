"""
Mamba Skill · 终端对话
用法:
  export DEEPSEEK_API_KEY="sk-xxx"
  python kobe_chat.py

人格配置来自同目录下的 SKILL.md，作为 system prompt 注入 DeepSeek API。
"""
import requests
import os
import sys
from pathlib import Path

API_KEY = os.environ.get("DEEPSEEK_API_KEY", "")
BASE_URL = "https://api.deepseek.com/v1/chat/completions"
MODEL = "deepseek-chat"

HERE = Path(__file__).parent
SKILL_PATH = HERE / "SKILL.md"
MEME_PATH = HERE / "kobe_meme_universe.md"

SYSTEM_PROMPT = SKILL_PATH.read_text(encoding="utf-8")
if MEME_PATH.exists():
    SYSTEM_PROMPT += "\n\n---\n# 外部梗知识库\n" + MEME_PATH.read_text(encoding="utf-8")
SYSTEM_PROMPT += "\n\n---\n你正在终端里和用户持续对话。你就是科比本人——不解释自己是谁，不自我分析。自然聊天，记住之前聊过的内容。回复简短有力，2-4句话即可。"


def chat(messages):
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json",
    }
    body = {
        "model": MODEL,
        "messages": messages,
        "temperature": 0.9,
        "max_tokens": 1024,
    }
    try:
        resp = requests.post(BASE_URL, headers=headers, json=body, timeout=60)
    except requests.RequestException as e:
        print(f"\n[网络错误]: {e}")
        return None

    if resp.status_code != 200:
        print(f"\n[API错误 {resp.status_code}]: {resp.text[:300]}")
        return None

    try:
        return resp.json()["choices"][0]["message"]["content"]
    except (KeyError, IndexError, TypeError) as e:
        print(f"\n[API返回异常]: {resp.text[:300]}")
        return None


def main():
    if not API_KEY:
        print("请先设置 DEEPSEEK_API_KEY 环境变量")
        print("  export DEEPSEEK_API_KEY=\"sk-xxx\"")
        sys.exit(1)

    print("=" * 50)
    print("  Mamba Skill · Kobe")
    print("  人格配置: SKILL.md")
    print("  输入 quit 退出, /clear 清空对话")
    print("=" * 50)
    print()

    messages = [{"role": "system", "content": SYSTEM_PROMPT}]

    while True:
        try:
            user_input = input("你: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nMamba out.")
            break

        if not user_input:
            continue
        if user_input.lower() == "quit":
            print("科比: Mamba out. Keep training, man.")
            break
        if user_input == "/clear":
            messages = [{"role": "system", "content": SYSTEM_PROMPT}]
            print("[对话已清空]\n")
            continue

        messages.append({"role": "user", "content": user_input})

        print("科比: ", end="", flush=True)
        reply = chat(messages)
        if reply is None:
            messages.pop()
            continue

        print(reply)
        print()
        messages.append({"role": "assistant", "content": reply})


if __name__ == "__main__":
    main()
