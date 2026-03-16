# Agent 模块详解

这是 **Agent 核心引擎** 的所在地，负责整个自动化任务的规划、执行和管理。

---

## 📁 目录结构

```
browser_use/agent/
├── service.py              # Agent 主服务（核心引擎）
├── views.py                # 数据模型定义
├── prompts.py              # 系统提示词管理
├── judge.py                # 任务评判系统
├── gif.py                  # GIF 生成器
├── variable_detector.py    # 变量检测器
├── cloud_events.py         # 云端事件定义
├── message_manager/        # 消息管理器（上下文管理）
│   ├── service.py          # MessageManager 核心实现
│   ├── views.py            # 消息相关数据模型
│   └── utils.py            # 工具函数
└── system_prompts/         # 系统提示词模板
    ├── system_prompt.md                        # 标准提示词
    ├── system_prompt_flash.md                  # 快速模式
    ├── system_prompt_no_thinking.md            # 无思考模式
    ├── system_prompt_browser_use.md            # Browser-Use 专用
    ├── system_prompt_browser_use_flash.md      # Browser-Use 快速模式
    ├── system_prompt_anthropic_flash.md        # Anthropic 4.5 专用
    └── system_prompt_flash_anthropic.md        # Anthropic 快速模式
```

---

## 📄 核心文件详解

### 1. `service.py` - Agent 主服务（大脑）

**作用**：Agent 的核心实现，整个项目最重要的文件之一

**职责**：
- 任务执行的主循环（`run()` 方法）
- 调度 LLM 获取下一步动作
- 执行动作（点击、输入、导航等）
- 错误处理和重试逻辑
- 状态管理和历史记录
- 与 Browser、MessageManager、Tools 协调

**关键方法**：
```python
async def run(max_steps=100):  # 主执行循环
async def step():              # 执行单步
async def _get_next_action():  # 调用 LLM 获取动作
```

**类比**：就像人的大脑，负责思考、决策和协调各个器官

---

### 2. `views.py` - 数据模型定义

**作用**：定义 Agent 使用的所有数据结构（Pydantic 模型）

**包含的核心模型**：

| 模型名称 | 作用 |
|---------|------|
| `AgentSettings` | Agent 配置选项（视觉模式、超时、重试次数等） |
| `AgentState` | Agent 运行时状态（当前步数、失败次数、是否完成等） |
| `AgentOutput` | LLM 返回的输出格式（思考、动作、评估等） |
| `AgentHistory` | 单步历史记录（包含状态、动作、结果） |
| `AgentHistoryList` | 完整历史记录列表（提供分析方法） |
| `ActionResult` | 动作执行结果（成功/失败、提取的内容等） |
| `MessageCompactionSettings` | 消息压缩配置（避免超出 token 限制） |
| `PlanItem` | 计划项（任务分解） |
| `JudgementResult` | 评判结果（任务是否成功完成） |

**类比**：就像数据库的表结构定义，规范了数据的格式

---

### 3. `prompts.py` - 系统提示词管理

**作用**：管理发送给 LLM 的系统提示词（System Prompt）

**职责**：
- 加载不同模型的提示词模板
- 根据配置选择合适的提示词
- 格式化提示词（插入参数）

**支持的模式**：
- **标准模式**：完整的思考和评估流程
- **快速模式**（flash_mode）：跳过评估和思考，提高速度
- **无思考模式**：不输出思考过程
- **Browser-Use 专用**：针对 ChatBrowserUse 模型优化
- **Anthropic 专用**：针对 Claude 模型优化

**示例**：
```python
system_prompt = SystemPrompt(
    max_actions_per_step=3,
    use_thinking=True,
    flash_mode=False,
    is_anthropic=False,
)
```

**类比**：就像给员工的工作手册，告诉 LLM 如何工作

---

### 4. `judge.py` - 任务评判系统

**作用**：评估 Agent 是否成功完成任务

**职责**：
- 构建评判消息（包含任务、结果、截图）
- 调用 LLM 作为"裁判"评估任务完成度
- 支持 ground truth 验证

**使用场景**：
- 自动化测试
- 任务质量评估
- 性能基准测试

**工作流程**：
```
任务描述 + 执行历史 + 截图
    ↓
Judge LLM（裁判模型）
    ↓
JudgementResult（成功/失败 + 原因 + 置信度）
```

**示例**：
```python
messages = construct_judge_messages(
    task="搜索 Python 教程",
    final_result="找到了 5 个教程链接",
    agent_steps=["步骤1: 打开 Google", "步骤2: 搜索..."],
    screenshot_paths=["step1.png", "step2.png"],
    ground_truth="必须找到至少 3 个教程",
)
```

**类比**：就像考试的阅卷老师，评判任务是否完成

---

### 5. `gif.py` - GIF 生成器

**作用**：将 Agent 执行过程生成 GIF 动画

**职责**：
- 从历史记录提取截图
- 在截图上叠加任务和目标文字
- 生成动画 GIF
- 支持多语言文字渲染（中文、阿拉伯文等）

**使用场景**：
- 可视化 Agent 执行过程
- 调试和演示
- 文档和教程
- 分享执行结果

**示例**：
```python
agent = Agent(
    task='搜索天气',
    llm=llm,
    generate_gif=True,  # 或指定路径 'output.gif'
)
await agent.run()
# 自动生成 agent_history.gif
```

**配置选项**：
- `duration`: 每帧持续时间（毫秒）
- `show_goals`: 是否显示目标文字
- `show_task`: 是否显示任务描述
- `font_size`: 字体大小

**类比**：就像录像机，记录整个执行过程

---

### 6. `variable_detector.py` - 变量检测器

**作用**：从执行历史中检测可复用的变量

**职责**：
- 分析历史记录中的输入值
- 识别变量类型（邮箱、电话、日期等）
- 提取可复用的变量
- 基于元素属性推断变量用途

**检测策略**：
1. **元素属性分析**（最可靠）：
   - 检查 `id`、`name`、`type`、`placeholder`、`aria-label`
   - 例如：`<input name="email">` → 检测为邮箱变量

2. **值模式匹配**（备用）：
   - 邮箱格式：`user@example.com`
   - 电话格式：`+86 138-1234-5678`
   - 日期格式：`2024-01-01`
   - URL 格式：`https://example.com`

**使用场景**：
- 自动化测试中的数据提取
- 表单填写的智能识别
- 变量复用和参数化

**示例**：
```python
variables = detect_variables_in_history(agent.history)
# 返回：
# {
#     'email': DetectedVariable(name='email', original_value='user@example.com', type='string', format='email'),
#     'phone': DetectedVariable(name='phone', original_value='+86 138-1234-5678', type='string', format='phone'),
# }
```

**类比**：就像数据提取器，自动识别有用的信息

---

### 7. `cloud_events.py` - 云端事件定义

**作用**：定义与 Browser-Use 云端服务通信的事件

**包含的事件**：

| 事件名称 | 作用 |
|---------|------|
| `CreateAgentSessionEvent` | 创建 Agent 会话 |
| `CreateAgentTaskEvent` | 创建任务 |
| `UpdateAgentTaskEvent` | 更新任务状态（完成、暂停、停止） |
| `CreateAgentStepEvent` | 记录执行步骤 |
| `CreateAgentOutputFileEvent` | 上传输出文件（GIF、截图等） |

**使用场景**：
- 云端任务管理
- 远程监控和调试
- 数据同步和备份
- 团队协作

**示例**：
```python
# 更新任务状态
event = UpdateAgentTaskEvent.from_agent(agent)
await event_bus.dispatch(event)
```

**类比**：就像云端通信协议，让本地和云端保持同步

---

## 📁 子文件夹详解

### 8. `message_manager/` - 消息管理器（记忆系统）

**作用**：管理与 LLM 的对话上下文

**文件结构**：
```
message_manager/
├── service.py    # MessageManager 核心实现
├── views.py      # 消息相关的数据模型
└── utils.py      # 工具函数（保存对话等）
```

**核心职责**：
- **管理对话历史**：保存所有与 LLM 的交互
- **格式化消息**：将状态转换为 LLM 可理解的格式
- **上下文窗口管理**：控制发送给 LLM 的消息数量
- **消息压缩**：避免超出 token 限制
- **敏感数据过滤**：自动替换密码、API key 等敏感信息
- **视觉内容处理**：管理截图的发送

**关键方法**：
```python
get_messages()           # 获取发送给 LLM 的消息列表
create_state_messages()  # 创建状态消息（浏览器状态、DOM 等）
add_to_history()         # 添加到历史记录
_filter_sensitive_data() # 过滤敏感数据
```

**消息类型**：
- `SystemMessage`：系统提示词
- `UserMessage`：用户消息（任务、状态、指令）
- `AssistantMessage`：LLM 的回复

**消息压缩机制**：
当历史记录过长时，自动压缩旧消息：
```python
message_compaction = MessageCompactionSettings(
    enabled=True,
    compact_every_n_steps=15,      # 每 15 步压缩一次
    trigger_token_count=10000,     # 超过 10k tokens 触发
    keep_last_items=6,             # 保留最近 6 条消息
)
```

**类比**：就像人的记忆系统，记住重要的事情，忘记不重要的细节

---

### 9. `system_prompts/` - 系统提示词模板库

**作用**：存储不同场景的系统提示词 Markdown 文件

**文件列表**：

| 文件名 | 适用场景 | 特点 |
|-------|---------|------|
| `system_prompt.md` | 标准模式（默认） | 完整的思考、评估、规划流程 |
| `system_prompt_flash.md` | 快速模式 | 跳过评估和思考，提高速度 |
| `system_prompt_no_thinking.md` | 无思考模式 | 不输出思考过程，减少 tokens |
| `system_prompt_browser_use.md` | ChatBrowserUse 模型 | 针对专用模型优化的简化提示词 |
| `system_prompt_browser_use_flash.md` | ChatBrowserUse 快速模式 | 专用模型的快速版本 |
| `system_prompt_anthropic_flash.md` | Anthropic 4.5 模型 | Claude Opus/Haiku 4.5 专用（需要 4096+ tokens） |
| `system_prompt_flash_anthropic.md` | Anthropic 快速模式 | Claude 的快速版本 |

**为什么有这么多版本？**

1. **不同模型有不同优化**：
   - ChatBrowserUse 是专门训练的，可以用更简单的提示词
   - Claude 模型需要特定格式才能启用缓存功能
   - Anthropic 4.5 模型需要更长的提示词（4096+ tokens）

2. **性能权衡**：
   - 标准模式：最准确，但速度较慢
   - 快速模式：速度快 3-5 倍，准确度略降
   - 无思考模式：节省 tokens，适合简单任务

3. **成本优化**：
   - 更短的提示词 = 更少的 tokens = 更低的成本

**选择逻辑**：
```python
# prompts.py 中的自动选择逻辑
if is_browser_use_model:
    if flash_mode:
        template = 'system_prompt_browser_use_flash.md'
    else:
        template = 'system_prompt_browser_use.md'
elif is_anthropic_4_5:
    template = 'system_prompt_anthropic_flash.md'
elif flash_mode:
    template = 'system_prompt_flash.md'
else:
    template = 'system_prompt.md'
```

**类比**：就像不同场景的工作手册，给不同员工不同的指导

---

## 🔄 模块之间的协作关系

```
┌─────────────────────────────────────────────────────────────┐
│                     service.py (Agent 主引擎)                │
│                                                               │
│  ┌─────────────┐  ┌──────────────┐  ┌──────────────┐       │
│  │  run()      │→ │  step()      │→ │ _get_next_   │       │
│  │  主循环     │  │  执行单步    │  │  action()    │       │
│  └─────────────┘  └──────────────┘  └──────────────┘       │
└───────────────────────────┬─────────────────────────────────┘
                            ↓
        ┌───────────────────┴───────────────────┐
        ↓                                       ↓
┌───────────────────┐                  ┌────────────────────┐
│ message_manager/  │                  │   prompts.py       │
│   service.py      │                  │  (提示词管理)      │
│  (上下文管理)     │                  └─────────┬──────────┘
└─────────┬─────────┘                            ↓
          ↓                              ┌────────────────────┐
  get_messages()                         │ system_prompts/    │
          ↓                              │   *.md             │
  ┌───────────────┐                      │  (提示词模板)      │
  │ 完整消息列表  │                      └────────────────────┘
  └───────┬───────┘
          ↓
  ┌───────────────────────────────────┐
  │  LLM (ChatBrowserUse, ChatOpenAI) │
  └───────────────┬───────────────────┘
                  ↓
          ┌───────────────┐
          │  AgentOutput  │  (views.py 中定义)
          │  - thinking   │
          │  - action     │
          │  - evaluation │
          └───────┬───────┘
                  ↓
  ┌───────────────────────────────────┐
  │  执行动作 (Browser + Tools)       │
  └───────────────┬───────────────────┘
                  ↓
          ┌───────────────┐
          │ ActionResult  │  (views.py 中定义)
          └───────┬───────┘
                  ↓
  ┌───────────────────────────────────┐
  │  记录历史 (AgentHistory)          │
  └───────────────┬───────────────────┘
                  ↓
        ┌─────────┴─────────┐
        ↓                   ↓
┌───────────────┐   ┌───────────────┐
│   judge.py    │   │    gif.py     │
│  (任务评判)   │   │  (生成 GIF)   │
└───────────────┘   └───────────────┘
```

---

## 📊 核心数据流

### 1. 任务执行流程

```python
# 1. 初始化 Agent
agent = Agent(
    task="搜索 Python 教程",
    llm=ChatBrowserUse(),
    browser=Browser(),
)

# 2. 开始执行
await agent.run(max_steps=100)

# 内部流程：
# Step 1: MessageManager 准备消息
messages = message_manager.get_messages()
# → [SystemMessage, UserMessage(task), UserMessage(browser_state)]

# Step 2: 调用 LLM
response = await llm.ainvoke(messages, output_format=AgentOutput)
# → AgentOutput(thinking="...", action=[...], evaluation="...")

# Step 3: 执行动作
for action in response.action:
    result = await tools.execute(action)
    # → ActionResult(success=True, extracted_content="...")

# Step 4: 记录历史
history.add(AgentHistory(
    model_output=response,
    result=result,
    state=browser_state,
))

# Step 5: 重复直到任务完成或达到最大步数
```

### 2. 消息管理流程

```python
# MessageManager 的工作流程

# 1. 初始化时设置系统提示词
system_prompt = SystemPrompt(...)
message_manager = MessageManager(
    task="搜索 Python 教程",
    system_message=system_prompt.get_system_message(),
)

# 2. 每一步创建状态消息
message_manager.create_state_messages(
    browser_state_summary=browser_state,
    model_output=previous_output,
    step_info=AgentStepInfo(step_number=1, max_steps=100),
)

# 3. 获取完整消息列表
messages = message_manager.get_messages()
# → [
#     SystemMessage("你是浏览器自动化助手..."),
#     UserMessage("任务：搜索 Python 教程"),
#     UserMessage("当前页面：Google 首页\n可点击元素：..."),
#     AssistantMessage("上一步的输出"),
#     UserMessage("上一步结果：成功"),
# ]

# 4. 消息压缩（如果需要）
if len(messages) > threshold:
    message_manager.compact_history()
    # 将旧消息压缩为摘要
```

---

## 🎯 使用示例

### 基础使用

```python
from browser_use import Agent, Browser, ChatBrowserUse

agent = Agent(
    task="搜索重庆天气并保存为 Excel",
    llm=ChatBrowserUse(),
    browser=Browser(),
)

history = await agent.run()
print(history.final_result())
```

### 高级配置

```python
from browser_use import Agent, Browser, ChatBrowserUse
from browser_use.agent.views import MessageCompactionSettings

agent = Agent(
    task="复杂的多步骤任务",
    llm=ChatBrowserUse(),
    browser=Browser(),
    
    # 视觉配置
    use_vision=True,
    vision_detail_level='high',
    
    # 性能配置
    flash_mode=True,              # 快速模式
    max_actions_per_step=5,       # 每步最多 5 个动作
    
    # 错误处理
    max_failures=3,               # 最多失败 3 次
    
    # 消息压缩
    message_compaction=MessageCompactionSettings(
        enabled=True,
        compact_every_n_steps=10,
        trigger_token_count=8000,
    ),
    
    # 输出配置
    generate_gif=True,            # 生成 GIF
    save_conversation_path='conversation.json',
)

history = await agent.run(max_steps=50)
```

### 使用评判系统

```python
from browser_use import Agent, ChatBrowserUse

agent = Agent(
    task="搜索 Python 教程并找到至少 3 个",
    llm=ChatBrowserUse(),
    use_judge=True,
    ground_truth="必须找到至少 3 个 Python 教程链接",
)

history = await agent.run()

# 检查评判结果
if history.is_successful():
    print("✅ 任务成功完成")
else:
    print("❌ 任务失败")
```

### 变量检测

```python
from browser_use.agent.variable_detector import detect_variables_in_history

# 执行任务
history = await agent.run()

# 检测变量
variables = detect_variables_in_history(history)

for var_name, var_info in variables.items():
    print(f"{var_name}: {var_info.original_value} ({var_info.format})")
# 输出：
# email: user@example.com (email)
# phone: +86 138-1234-5678 (phone)
```

---

## 🔧 调试技巧

### 1. 查看详细日志

```python
import logging

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger('browser_use')
logger.setLevel(logging.DEBUG)
```

### 2. 保存对话历史

```python
agent = Agent(
    task="...",
    llm=llm,
    save_conversation_path='debug_conversation.json',
)
```

### 3. 生成 GIF 调试

```python
agent = Agent(
    task="...",
    llm=llm,
    generate_gif='debug.gif',
)
```

### 4. 查看消息内容

```python
# 在 service.py 中添加断点
messages = message_manager.get_messages()
for msg in messages:
    print(f"{msg.role}: {msg.content[:100]}...")
```

---

## 📚 相关文档

- [Agent 基础使用](../../docs/agent-basics.md)
- [Agent 所有参数](../../docs/agent-all-parameters.md)
- [Agent 输出格式](../../docs/agent-output-format.md)
- [Agent 提示词指南](../../docs/agent-prompting-guide.md)
- [支持的模型列表](../../docs/supported-models.md)

---

## 🤝 贡献指南

如果你想为 Agent 模块贡献代码：

1. **添加新功能**：在 `service.py` 中添加新方法
2. **添加新数据模型**：在 `views.py` 中定义
3. **优化提示词**：修改 `system_prompts/*.md`
4. **改进消息管理**：修改 `message_manager/service.py`

---

## ⚠️ 注意事项

1. **不要直接修改 `service.py`**：除非你非常了解整个流程
2. **提示词修改需谨慎**：可能影响所有任务的表现
3. **消息压缩要测试**：确保不会丢失重要信息
4. **视觉模式消耗大**：每张截图约 1000-2000 tokens

---

## 📞 获取帮助

- GitHub Issues: https://github.com/browser-use/browser-use/issues
- Discord 社区: https://link.browser-use.com/discord
- 文档: https://docs.browser-use.com

---

**最后更新**: 2024-02-27
**维护者**: Browser-Use Team
