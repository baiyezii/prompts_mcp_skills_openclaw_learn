"""
02_mcp_protocol_demo.py —— LLM + MCP 工具调用
LLM 自动决定调用哪个工具，执行后流式输出最终回答。
"""
import os, json
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"), base_url=os.getenv("OPENAI_BASE_URL"))
MODEL = os.getenv("MODEL_NAME")

# ── 工具定义（MCP tools/list 返回格式）──────────

TOOLS = [
    {"type": "function", "function": {
        "name": "execute_sql",
        "description": "查询员工数据库（薪资/部门/职级统计）",
        "parameters": {"type": "object", "properties": {"query": {"type": "string"}}, "required": ["query"]},
    }},
    {"type": "function", "function": {
        "name": "read_file",
        "description": "读取本地报告文件（季报/KPI）",
        "parameters": {"type": "object", "properties": {"path": {"type": "string"}}, "required": ["path"]},
    }},
    {"type": "function", "function": {
        "name": "search_web",
        "description": "搜索互联网实时信息（行业薪资/政策）",
        "parameters": {"type": "object", "properties": {"query": {"type": "string"}}, "required": ["query"]},
    }},
]

# ── 工具实现（模拟 MCP Server）─────────────────

_DB = [
    {"name": "张伟", "dept": "研发", "salary": 28000, "level": "P7"},
    {"name": "李娜", "dept": "市场", "salary": 22000, "level": "P5"},
    {"name": "王磊", "dept": "研发", "salary": 35000, "level": "P8"},
    {"name": "赵敏", "dept": "运营", "salary": 18000, "level": "P4"},
]

def execute_sql(query: str) -> str:
    from collections import defaultdict
    q = query.lower()
    if "avg" in q:
        d = defaultdict(list)
        for e in _DB: d[e["dept"]].append(e["salary"])
        return json.dumps({k: f"{sum(v)/len(v):.0f}" for k, v in d.items()}, ensure_ascii=False)
    return json.dumps(_DB, ensure_ascii=False)

def read_file(path: str) -> str:
    return {"Q4": "Q4研发交付率95%，市场ROI=1.8，运营成本超预算10%"}.get("Q4", f"[不存在] {path}")

def search_web(query: str) -> str:
    if "薪资" in query: return "2024年互联网P7平均薪资约35K/月（职友集）"
    return f"未找到「{query}」的实时数据"

HANDLERS = {"execute_sql": execute_sql, "read_file": read_file, "search_web": search_web}


# ── 工具调用（模拟 MCP Client）─────────

def run(question: str):
    messages = [
        {"role": "system", "content": "你是企业数据助手。调用工具获取真实数据后，用中文简洁回答。"},
        {"role": "user", "content": question},
    ]
    # Step1: LLM 决定调用哪个工具
    resp = client.chat.completions.create(model=MODEL, messages=messages, tools=TOOLS, tool_choice="auto")
    msg = resp.choices[0].message
    messages.append(msg)

    if msg.tool_calls:
        for tc in msg.tool_calls:
            fn, args = tc.function.name, json.loads(tc.function.arguments)
            print(f"  🔧 {fn}({args})")
            result = HANDLERS[fn](**args)
            print(f"  📦 {result[:80]}")
            messages.append({"role": "tool", "tool_call_id": tc.id, "content": result})
        # Step2: 流式输出最终回答
        print("🤖 ", end="", flush=True)
        for chunk in client.chat.completions.create(model=MODEL, messages=messages, stream=True):
            c = chunk.choices[0].delta.content
            if c: print(c, end="", flush=True)
        print("\n")
    else:
        print(f"🤖 {msg.content}\n")


def main():
    print("=" * 50)
    print("  02 · MCP 工具调用（LLM 自动决策，流式输出）")
    print("=" * 50)
    print("  可用工具：execute_sql | read_file | search_web")
    print("  示例：各部门平均薪资 / Q4报告怎么样 / 研发薪资行情\n")
    while True:
        q = input("用户: ").strip()
        if q.lower() == "q": break
        if q: run(q)


if __name__ == "__main__":
    main()
