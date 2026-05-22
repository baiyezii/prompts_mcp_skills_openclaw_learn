"""
04_openclaw_agent_demo.py —— OpenClaw 心跳 Agent（简化演示版）
演示一个 24h 主动型 Agent 的核心逻辑：
  - 心跳苏醒 → LLM 推理当前任务 → 记录结果
  - [Enter] 触发下次心跳，[t] 添加任务，[q] 退出

本次演示为使代码精简，方便大家理解，无后台线程的实现代码，而是顺序执行。
"""
import os, json
from datetime import datetime
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"), base_url=os.getenv("OPENAI_BASE_URL"))
MODEL = os.getenv("MODEL_NAME")

# ── 任务队列（简单列表）─────────────────────────
tasks = [
    {"title": "检查今日待办事项并给出优先级建议", "done": False},
    {"title": "分析团队本周工作进展，指出需要关注的风险", "done": False},
    {"title": "生成一份简短的工作日报摘要", "done": False},
]


def heartbeat(task: dict, beat_num: int):
    """一次心跳：调用 LLM 处理当前任务"""
    now = datetime.now().strftime("%H:%M:%S")
    print(f"\n{'─' * 45}")
    print(f"  💓 心跳 #{beat_num}  {now}")
    print(f"  📌 任务：{task['title']}")
    print(f"{'─' * 45}")
    print("🤖 ", end="", flush=True)

    for chunk in client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": (
                "你是一个主动型企业 AI Agent（OpenClaw），每次心跳苏醒后自主完成任务。\n"
                "要求：简洁专业，重点突出，中文输出，不超过150字。"
            )},
            {"role": "user", "content": task["title"]},
        ],
        stream=True,
    ):
        c = chunk.choices[0].delta.content
        if c: print(c, end="", flush=True)

    print()
    task["done"] = True


def main():
    print("=" * 50)
    print("  04 · OpenClaw 心跳 Agent 演示")
    print("=" * 50)
    print("  概念：Agent 定期苏醒 → 推理任务 → 主动执行")
    print("  操作：[Enter] 下次心跳  [t] 添加任务  [q] 退出\n")

    pending = [t for t in tasks if not t["done"]]
    print(f"  📋 待执行任务 {len(pending)} 个：")
    for t in tasks:
        print(f"    • {t['title']}")

    beat = 0
    idx = 0  # 当前任务指针

    while True:
        cmd = input("\n[Enter]开始心跳 / [t]添加任务 / [q]退出: ").strip().lower()

        if cmd == "q":
            break
        elif cmd == "t":
            title = input("  输入新任务描述: ").strip()
            if title:
                tasks.append({"title": title, "done": False})
                print(f"  ✅ 已添加：{title}")
        elif cmd == "":
            # 找下一个未完成任务
            pending = [t for t in tasks if not t["done"]]
            if not pending:
                print("  ✅ 所有任务已完成！Agent 进入待机。")
                continue
            beat += 1
            heartbeat(pending[0], beat)

            remaining = len([t for t in tasks if not t["done"]])
            print(f"\n  📊 进度：{len(tasks) - remaining}/{len(tasks)} 完成，剩余 {remaining} 个")

    # 退出时展示摘要
    done = [t for t in tasks if t["done"]]
    print(f"\n{'=' * 45}")
    print(f"  🏁 Agent 关闭 | 完成 {len(done)}/{len(tasks)} 个任务")
    print(f"  📝 这就是 OpenClaw 的心跳机制：定时苏醒→执行→记录")
    print(f"  （真实部署时，心跳间隔可以设为 30min，24h 后台运行）")


if __name__ == "__main__":
    main()
