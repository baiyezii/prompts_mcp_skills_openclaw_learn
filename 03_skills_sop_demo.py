"""
03_skills_sop_demo.py —— Skills 渐进式披露
启动只加载技能元数据；问题命中触发词时才展开 SOP 注入 LLM。
"""
import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"), base_url=os.getenv("OPENAI_BASE_URL"))
MODEL = os.getenv("MODEL_NAME")

# ── Skills 目录（仅元数据 + SOP）─────────────────

SKILLS = [
    {
        "name": "员工薪资分析",
        "triggers": ["员工", "薪资", "职级", "话语权"],
        "sop": (
            "你是HR数据分析专家，按以下步骤回答：\n"
            "1. 拆解分析维度（薪资区间/部门差异/职级分布）\n"
            "2. 说明推荐的SQL思路（CTE + 窗口函数）\n"
            "3. 给出1条可执行的优化建议\n"
            "请用中文简洁输出，不要编造具体数字。"
        ),
    },
    {
        "name": "代码审查",
        "triggers": ["代码", "review", "bug", "审查"],
        "sop": (
            "你是资深Python工程师，审查代码时：\n"
            "1. 按 [Critical]>[High]>[Medium]>[Low] 优先级标注问题\n"
            "2. 每个问题给出简短修改建议\n"
            "3. 最后一句话总体评价\n"
            "请直接输出，不要废话。"
        ),
    },
    {
        "name": "竞品分析",
        "triggers": ["竞品", "对比", "市场分析", "行业"],
        "sop": (
            "你是市场分析师，分析竞品时：\n"
            "1. 用SWOT或4P选一个框架（根据问题选）\n"
            "2. 从产品/价格/渠道/用户四个维度对比\n"
            "3. 给出最重要的1条策略建议\n"
            "简洁输出，重点突出。"
        ),
    },
]


def match_skill(question: str) -> dict | None:
    for s in SKILLS:
        if any(kw in question for kw in s["triggers"]):
            return s
    return None


def main():
    print("=" * 50)
    print("  03 · Skills 渐进式披露（按需加载 SOP）")
    print("=" * 50)
    # 启动时只显示元数据（技能名 + 触发词），不展开 SOP
    print("  已注册 Skills（启动只加载元数据）：")
    for s in SKILLS:
        print(f"    • {s['name']}  触发词: {s['triggers']}")
    print("  示例：员工薪资怎么分析 / 帮我做代码审查 / 竞品怎么对比\n")

    loaded = set()

    while True:
        q = input("用户: ").strip()
        if q.lower() == "q": break
        if not q: continue

        skill = match_skill(q)
        if skill:
            if skill["name"] not in loaded:
                print(f"  🔓 命中「{skill['name']}」→ 加载 SOP")
                loaded.add(skill["name"])
            else:
                print(f"  ⚡ 缓存命中「{skill['name']}」")
            system = skill["sop"]
        else:
            print("  💬 无 Skill 匹配，通用回答")
            system = "你是知识渊博的AI助手，请简洁回答，中文输出。"

        print("🤖 ", end="", flush=True)
        for chunk in client.chat.completions.create(
            model=MODEL,
            messages=[{"role": "system", "content": system}, {"role": "user", "content": q}],
            stream=True,
        ):
            c = chunk.choices[0].delta.content
            if c: print(c, end="", flush=True)
        print("\n")

    print(f"📊 本次加载了 {len(loaded)}/{len(SKILLS)} 个 SOP"
          f"，节省约 {sum(len(s['sop'].split()) for s in SKILLS if s['name'] not in loaded) * 1.3:.0f} tokens")


if __name__ == "__main__":
    main()
