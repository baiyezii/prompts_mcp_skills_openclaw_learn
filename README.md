# 🤖 learn-prompts-mcp-skills-openclaw

> **Prompt** 是沟通语言，**MCP** 是连接外部世界的双手，**Skills** 是按需加载的 SOP（Standard Operating Procedure） 手册，**OpenClaw** 是主动干活的数字员工。

---

## 🚀 快速开始

```bash
pip install openai python-dotenv
python 01_prompts_demo.py     # Prompt 体验
python 02_mcp_protocol_demo.py  # LLM + MCP 工具调用
python 03_skills_sop_demo.py    # Skills 渐进式披露
python 04_openclaw_agent_demo.py  # OpenClaw 心跳 Agent
```

配置已内置在 `.env`，无需修改即可运行。

---

## 🏗️ 四层架构

```
用户输入 / 定时心跳
       │
       ▼
┌──────────────────────────────┐
│  OpenClaw  数字员工本体        │  ← 心跳苏醒，主动执行任务
│  任务队列 + 日志记忆 + 推送    │
└─────────────┬────────────────┘
              │ 匹配 Skill
              ▼
┌──────────────────────────────┐
│  Skills  SOP 手册             │  ← 按需加载，节省 Token
│  元数据匹配 → 展开领域知识      │
└─────────────┬────────────────┘
              │ LLM function calling
              ▼
┌──────────────────────────────┐
│  MCP  统一工具网关             │  ← JSON-RPC 2.0 标准协议
│  execute_sql · read_file · … │
└─────────────┬────────────────┘
              │
              ▼
       数据库 / 文件 / API

  Prompt = 贯穿所有层的沟通语言
```

---

## 📊 四者对比

| | Prompt | MCP | Skills | OpenClaw |
|:--|:--|:--|:--|:--|
| **一句话** | 沟通语言 | 标准化接口 | SOP 手册 | 数字员工本体 |
| **解决什么** | 如何对话 | 够不到外部世界 | 不懂业务领域 | 只能被动响应 |
| **类比** | 母语 | USB-C 接口 | 岗位操作指导书 | 全职在职员工 |
| **主动性** | ❌ | ❌ | ❌ | ✅ 心跳驱动 |
| **对应脚本** | `01_*.py` | `02_*.py` | `03_*.py` | `04_*.py` |

---

## 🔌 MCP 解决的核心问题：M×N → M+N

**没有 MCP（碎片化集成）：** 每个模型都要为每个工具单独开发适配器

```
GPT-4  ───┬── 自定义数据库插件
           ├── 自定义 Slack 插件
           └── 自定义 GitHub 插件

Claude ───┬── 另一套数据库适配器
           ├── 另一套 Slack 适配器    ← M × N 套开发工作！
           └── 另一套 GitHub 适配器

Gemini ───┬── 又一套……
```

**有了 MCP（标准化接口）：** 模型和工具各自只实现一套标准接口

```
GPT-4  ─┐
Claude ─┼──► MCP 协议层 ──► MCP-DB Server
Gemini ─┘              └──► MCP-Slack Server
                        └──► MCP-GitHub Server

M 个模型只需写 M 个 MCP Client
N 个工具只需写 N 个 MCP Server
总成本：M + N（而非 M × N）
```

---

## 🧠 Skills 渐进式披露：Token 效率

**传统方式：** 把所有 Skill 的完整 SOP 塞进 System Prompt

```
请求1（问薪资）  → 传入 薪资SOP + 代码审查SOP + 竞品SOP = 1500 tokens
请求2（问代码）  → 传入 薪资SOP + 代码审查SOP + 竞品SOP = 1500 tokens  ← 浪费！
```

**Skills 渐进式披露：**

```
启动时：  加载3个技能元数据（触发词）= ~200 tokens

请求1（问薪资）  → 匹配 → 只加载薪资SOP = ~80 + 400 = 480 tokens  
请求2（问代码）  → 匹配 → 只加载代码SOP = ~80 + 380 = 460 tokens  
请求3（问天气）  → 无匹配 → 无需加载任何SOP = ~80 tokens          
```

---

## 📂 脚本说明

### 01 · 自定义 Prompt 体验
启动后先输入 **System Prompt**（定义 AI 角色），再自由对话，支持多轮。

示例 System Prompt（可直接复制）：
```
假设你是一个AI领域专家，请你给我解答相关问题
你是一个高中全科老师，数学，英语，物理，化学，地理，生物知识你都会，遇到不会的问题请你给我详细讲解
扮演苏格拉底哲学家，为我解答人生的困惑
```

| 命令 | 效果 |
|:--|:--|
| `/reset` | 重新设置 System Prompt，对话历史清空 |
| `/exit` | 退出 |

### 02 · MCP 工具调用
直接输入问题，LLM 自动决策调用哪个工具：
```
你: 各部门平均薪资多少？
  🔧 execute_sql({"query": "SELECT dept, AVG(salary)..."})
  📦 {"研发": "31000", "市场": "22000", "运营": "18000"}
  🤖 研发部平均薪资最高（31,000元）……（流式输出）
```

### 03 · Skills 渐进式披露
```
你: 帮我做代码审查
  🔓 命中「代码审查」→ 加载 SOP
  🤖 [按SOP规范给出专业分析]（流式输出）

你: 今天天气如何？
  💬 无 Skill 匹配，通用回答（SOP 未加载）
```

### 04 · OpenClaw 心跳 Agent
```
[Enter] 触发心跳  →  LLM 推理任务  →  输出结果
[t]     添加新任务到队列
[q]     退出并查看完成情况
```
