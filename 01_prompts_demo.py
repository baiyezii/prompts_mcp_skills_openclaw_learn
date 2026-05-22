"""
01_prompts_demo.py —— 自定义 Prompt 体验
自行设计 System Prompt 和 User Prompt，直接与 LLM 对话。
输入 /exit 退出，输入 /reset 重新设置 System Prompt。
"""
import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"), base_url=os.getenv("OPENAI_BASE_URL"))
MODEL = os.getenv("MODEL_NAME")

def stream_reply(system: str, history: list):
    """流式输出 LLM 回复，返回完整回复文本"""
    messages = [{"role": "system", "content": system}] + history
    result = ""
    print("🤖 ", end="", flush=True)
    for chunk in client.chat.completions.create(model=MODEL, messages=messages, stream=True):
        c = chunk.choices[0].delta.content
        if c:
            print(c, end="", flush=True)
            result += c
    print("\n")
    return result


def set_system_prompt() -> str:
    print("\n── 设置 System Prompt ──────────────────────────")
    print("示例（直接复制使用）：")
    print("  假设你是一个AI领域专家，请你给我解答相关问题")
    print("  你是一个高中全科老师，数学，英语，物理，化学，地理，生物知识你都会，遇到不会的问题请你给我详细讲解")
    print("  扮演苏格拉底哲学家，为我解答人生的困惑")
    print("─────────────────────────────────────────────────")
    prompt = input("System Prompt > ").strip()
    if not prompt:
        prompt = "你是一个简洁的AI助手，用中文回答。"
        print(f"  （使用默认：{prompt}）")
    return prompt


def main():
    print("=" * 50)
    print("  01 · 使用 Prompt 对话")
    print("=" * 50)
    print("  /reset  重新设置 System Prompt")
    print("  /exit   退出\n")

    system = set_system_prompt()
    history = []  # 支持多轮对话

    print(f"\n✅ System Prompt 已设置，开始对话！\n")

    while True:
        user_input = input("用户: ").strip()
        if not user_input:
            continue
        if user_input == "/exit":
            print("再见！")
            break
        if user_input == "/reset":
            history = []
            system = set_system_prompt()
            print(f"\n✅ System Prompt 已更新，对话历史已清空\n")
            continue

        history.append({"role": "user", "content": user_input})
        reply = stream_reply(system, history)
        history.append({"role": "assistant", "content": reply})


if __name__ == "__main__":
    main()
