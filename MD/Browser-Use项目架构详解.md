# Browser-Use 项目架构详解

## 📋 目录

1. [项目概述](#项目概述)
2. [核心架构](#核心架构)
3. [目录结构](#目录结构)
4. [核心模块详解](#核心模块详解)
5. [工作流程](#工作流程)
6. [扩展开发](#扩展开发)

---

## 项目概述

Browser-Use 是一个基于 AI 的浏览器自动化框架，通过 LLM 驱动浏览器执行复杂的网页交互任务。

### 核心特性
- 🤖 AI 驱动的浏览器自动化
- 🌐 支持多种 LLM（OpenAI、Anthropic、Google、本地模型等）
- 🎯 智能 DOM 解析和元素定位
- 🔄 自动重试和错误恢复
- 📸 视觉理解能力（可选）
- 🛠️ 可扩展的工具系统

---

## 核心架构

```
┌─────────────────────────────────────────────────────────────────┐
│                        用户接口层                                │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐       │
│  │ Python   │  │   CLI    │  │   API    │  │   UI     │       │
│  │   API    │  │  命令行   │  │  接口    │  │  界面    │       │
│  └────┬─────┘  └────┬─────┘  └────┬─────┘  └────┬─────┘       │
└───────┼─────────────┼─────────────┼─────────────┼──────────────┘
        │             │             │             │
        └─────────────┴─────────────┴─────────────┘
                      │
┌─────────────────────▼─────────────────────────────────────────┐
│                   核心引擎层 (大脑)                            │
│  ┌──────────────────────────────────────────────────────────┐ │
│  │              Agent Service (agent/)                       │ │
│  │           🧠 系统的中枢神经和指挥中心                      │ │
│  │                                                            │ │
│  │  核心职责：                                                │ │
│  │  • 任务理解和分解                                          │ │
│  │  • 决策和规划                                              │ │
│  │  • 执行流程控制                                            │ │
│  │  • 状态管理                                                │ │
│  │  • 错误处理和重试                                          │ │
│  │                                                            │ │
│  │  子模块：                                                  │ │
│  │  ├─ message_manager/    消息历史管理                      │ │
│  │  ├─ system_prompts/     系统提示词                        │ │
│  │  └─ variable_detector   变量检测                          │ │
│  └──────────────────────────────────────────────────────────┘ │
│                                                                │
│  Agent 调用的工具和服务：                                      │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐     │
│  │ Browser  │  │   DOM    │  │  Actor   │  │   LLM    │     │
│  │  控制器   │  │  解析器   │  │  执行器   │  │  适配器   │     │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘     │
└────────────────────────────────────────────────────────────────┘
        │             │             │             │
┌───────▼─────────────▼─────────────▼─────────────▼──────────────┐
│                      服务层                                      │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │           Browser Session (browser/)                      │  │
│  │  • CDP 连接管理                                            │  │
│  │  • 页面生命周期                                            │  │
│  │  • 事件监听                                                │  │
│  │  • Watchdogs 监控                                         │  │
│  └──────────────────────────────────────────────────────────┘  │
│                                                                 │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │              DOM Service (dom/)                           │  │
│  │  • DOM 树解析                                              │  │
│  │  • 元素序列化                                              │  │
│  │  • Markdown 提取                                          │  │
│  └──────────────────────────────────────────────────────────┘  │
│                                                                 │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │              Actor System (actor/)                        │  │
│  │  • 元素交互 (点击、输入)                                    │  │
│  │  • 鼠标操作                                                │  │
│  │  • 页面操作 (导航、滚动)                                    │  │
│  └──────────────────────────────────────────────────────────┘  │
│                                                                 │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │              LLM Adapters (llm/)                          │  │
│  │  • OpenAI / Anthropic / Google                           │  │
│  │  • Groq / Ollama / DeepSeek                              │  │
│  │  • 统一接口封装                                            │  │
│  └──────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
        │             │             │             │
┌───────▼─────────────▼─────────────▼─────────────▼──────────────┐
│                      基础设施层                                  │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐      │
│  │   CDP    │  │  HTTP    │  │  文件    │  │  系统    │      │
│  │  协议    │  │  客户端   │  │  系统    │  │  工具    │      │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘      │
└─────────────────────────────────────────────────────────────────┘
```

---

## 目录结构

```
browser_use/
├── agent/                      # Agent 核心逻辑
│   ├── service.py             # Agent 主服务类
│   ├── prompts.py             # 提示词模板
│   ├── views.py               # 数据模型（AgentHistory, AgentOutput）
│   ├── message_manager/       # 消息管理
│   │   ├── service.py         # 消息历史管理
│   │   ├── views.py           # 消息数据模型
│   │   └── utils.py           # 消息工具函数
│   └── system_prompts/        # 系统提示词
│       ├── system_prompt.md   # 默认系统提示词
│       └── ...                # 其他变体
│
├── browser/                    # 浏览器管理
│   ├── session.py             # BrowserSession 主类
│   ├── events.py              # 浏览器事件定义
│   ├── profile.py             # 浏览器配置文件
│   ├── video_recorder.py      # 视频录制
│   ├── watchdogs/             # 监控守护进程
│   │   ├── captcha_watchdog.py      # 验证码检测
│   │   ├── crash_watchdog.py        # 崩溃检测
│   │   ├── downloads_watchdog.py    # 下载监控
│   │   ├── screenshot_watchdog.py   # 截图监控
│   │   └── ...                      # 其他守护进程
│   └── cloud/                 # 云浏览器支持
│       ├── cloud.py           # 云浏览器客户端
│       └── views.py           # 云浏览器数据模型
│
├── dom/                        # DOM 处理
│   ├── service.py             # DOM 服务主类
│   ├── views.py               # DOM 数据模型
│   ├── enhanced_snapshot.py   # 增强的 DOM 快照
│   ├── markdown_extractor.py  # Markdown 提取
│   └── serializer/            # DOM 序列化
│       ├── serializer.py      # 主序列化器
│       ├── clickable_elements.py  # 可点击元素检测
│       ├── paint_order.py     # 绘制顺序分析
│       └── ...
│
├── actor/                      # 浏览器操作执行
│   ├── element.py             # 元素交互（点击、输入等）
│   ├── mouse.py               # 鼠标操作
│   ├── page.py                # 页面操作（导航、滚动等）
│   └── utils.py               # 工具函数
│
├── llm/                        # LLM 适配器
│   ├── base.py                # LLM 基类
│   ├── anthropic/             # Anthropic Claude
│   ├── aws/                   # AWS Bedrock
│   ├── azure/                 # Azure OpenAI
│   ├── browser_use/           # Browser Use 官方 LLM
│   ├── cerebras/              # Cerebras
│   ├── deepseek/              # DeepSeek
│   ├── google/                # Google Gemini
│   └── ...                    # 其他 LLM 提供商
│
├── tools/                      # 工具系统（已弃用，使用 controller）
│   └── service.py             # 工具注册和管理
│
├── controller/                 # 新的工具系统
│   └── __init__.py            # 工具控制器
│
├── code_use/                   # 代码执行能力
│   ├── service.py             # 代码执行服务
│   ├── namespace.py           # 命名空间管理
│   └── ...
│
├── filesystem/                 # 文件系统操作
│   └── file_system.py         # 文件读写
│
├── integrations/               # 第三方集成
│   └── gmail/                 # Gmail 集成
│
└── config.py                   # 全局配置
```

---

## 核心模块详解

### 1. Agent 模块 (`agent/`)

**核心类：`Agent`**

Agent 是整个系统的大脑，负责：
- 任务理解和规划
- 与 LLM 交互
- 决策下一步行动
- 执行动作并处理结果

**关键方法：**

```python
class Agent:
    async def run(self, max_steps: int = 100) -> AgentHistoryList:
        """运行 Agent 直到任务完成"""
        
    async def step(self, step_info: AgentStepInfo | None = None) -> None:
        """执行单个步骤"""
        
    async def _get_next_action(self, browser_state_summary: BrowserStateSummary) -> None:
        """从 LLM 获取下一个动作"""
        
    async def _execute_actions(self) -> None:
        """执行动作列表"""
```

**消息管理 (`message_manager/`)**

负责管理与 LLM 的对话历史：
- 消息压缩和优化
- 上下文窗口管理
- 历史记录持久化

```python
class MessageManager:
    def add_message(self, message: BaseMessage) -> None:
        """添加消息到历史"""
        
    async def compact_messages(self) -> None:
        """压缩消息历史以节省 token"""
```

---

### 2. Browser 模块 (`browser/`)

**核心类：`BrowserSession`**

管理浏览器的生命周期和状态：

```python
class BrowserSession:
    async def start(self) -> None:
        """启动浏览器"""
        
    async def connect(self, cdp_url: str | None = None) -> Self:
        """连接到浏览器（CDP）"""
        
    async def get_current_page(self) -> Page | None:
        """获取当前页面"""
        
    async def navigate_to(self, url: str, new_tab: bool = False) -> None:
        """导航到 URL"""
```

**Watchdogs 系统 (`watchdogs/`)**

监控浏览器状态并自动处理特殊情况：

| Watchdog | 功能 |
|----------|------|
| `captcha_watchdog.py` | 检测验证码并通知 |
| `crash_watchdog.py` | 检测浏览器崩溃 |
| `downloads_watchdog.py` | 监控文件下载 |
| `screenshot_watchdog.py` | 自动截图 |
| `popups_watchdog.py` | 处理弹窗 |
| `permissions_watchdog.py` | 自动授予权限 |

---

### 3. DOM 模块 (`dom/`)

**核心功能：**
- 解析 HTML DOM 树
- 提取可交互元素
- 生成元素索引
- 转换为 LLM 可理解的格式

**DOM 序列化器 (`serializer/`)**

```python
class DOMSerializer:
    async def serialize(self, page: Page) -> dict[int, EnhancedDOMTreeNode]:
        """将 DOM 树序列化为索引映射"""
        
    def filter_clickable_elements(self, nodes: list) -> list:
        """过滤出可点击元素"""
```

**关键概念：**

- **Element Index**: 每个可交互元素都有唯一索引
- **Paint Order**: 考虑元素的视觉层级（z-index）
- **Clickable Detection**: 智能检测可点击元素

---

### 4. Actor 模块 (`actor/`)

**执行具体的浏览器操作：**

```python
# element.py - 元素交互
async def click_element(element: EnhancedDOMTreeNode) -> ActionResult:
    """点击元素"""

async def input_text(element: EnhancedDOMTreeNode, text: str) -> ActionResult:
    """输入文本"""

# mouse.py - 鼠标操作
async def move_mouse(x: int, y: int) -> None:
    """移动鼠标"""

# page.py - 页面操作
async def scroll_page(direction: str, amount: int) -> ActionResult:
    """滚动页面"""

async def go_back() -> ActionResult:
    """返回上一页"""
```

---

### 5. LLM 模块 (`llm/`)

**适配不同的 LLM 提供商：**

```python
# 基类
class BaseChatModel:
    async def get_response(self, messages: list[BaseMessage]) -> AgentOutput:
        """获取 LLM 响应"""

# 具体实现
class ChatOpenAI(BaseChatModel):
    """OpenAI GPT 适配器"""

class ChatAnthropic(BaseChatModel):
    """Anthropic Claude 适配器"""

class ChatGoogle(BaseChatModel):
    """Google Gemini 适配器"""
```

**序列化器 (`serializer.py`)**

将 Browser-Use 的内部格式转换为各 LLM 的 API 格式。

---

### 6. Tools/Controller 系统

**工具注册和执行：**

```python
from browser_use import Tools

tools = Tools()

@tools.action('描述工具的功能')
async def my_custom_tool(param: str) -> ActionResult:
    """自定义工具"""
    # 执行操作
    return ActionResult(extracted_content="结果")
```

**内置工具：**
- `navigate` - 导航到 URL
- `click` - 点击元素
- `input` - 输入文本
- `extract` - 提取数据
- `search` - 搜索
- `scroll` - 滚动
- `screenshot` - 截图
- `done` - 完成任务

---

## 工作流程

### 完整执行流程

```
1. 用户创建 Agent
   ↓
2. Agent.run() 启动
   ↓
3. 初始化浏览器
   ├─ 启动/连接浏览器
   ├─ 附加 Watchdogs
   └─ 执行初始动作（如果有）
   ↓
4. 主循环 (每个 step)
   ├─ 获取浏览器状态
   │  ├─ 获取 DOM 快照
   │  ├─ 序列化可交互元素
   │  └─ 生成状态摘要
   │
   ├─ 构建 LLM 提示
   │  ├─ 系统提示词
   │  ├─ 任务描述
   │  ├─ 浏览器状态
   │  └─ 历史记录
   │
   ├─ 调用 LLM
   │  ├─ 发送消息
   │  ├─ 解析响应
   │  └─ 提取动作
   │
   ├─ 执行动作
   │  ├─ 验证动作
   │  ├─ 调用 Actor
   │  └─ 收集结果
   │
   ├─ 更新状态
   │  ├─ 记录历史
   │  ├─ 更新消息
   │  └─ 检查完成条件
   │
   └─ 错误处理
      ├─ 重试逻辑
      └─ 降级策略
   ↓
5. 任务完成
   ├─ 生成最终报告
   ├─ 保存历史记录
   └─ 清理资源
```

### 单步执行详解

```python
async def step(self):
    # 1. 准备上下文
    browser_state = await self._prepare_context()
    # - 获取当前页面 URL、标题
    # - 获取 DOM 树和可交互元素
    # - 生成浏览器状态摘要
    
    # 2. 获取下一个动作
    await self._get_next_action(browser_state)
    # - 构建提示词
    # - 调用 LLM
    # - 解析 AgentOutput
    
    # 3. 执行动作
    await self._execute_actions()
    # - 遍历动作列表
    # - 调用对应的 Actor 方法
    # - 收集 ActionResult
    
    # 4. 后处理
    await self._post_process()
    # - 更新历史记录
    # - 检查下载文件
    # - 判断是否完成
```

---

## 扩展开发

### 1. 添加自定义工具

```python
from browser_use import Tools, ActionResult, BrowserSession

tools = Tools()

@tools.action('查询数据库中的用户信息')
async def query_database(
    user_id: str,
    browser_session: BrowserSession  # 可选：访问浏览器
) -> ActionResult:
    """
    自定义工具示例
    
    参数会自动从 LLM 输出中提取
    """
    # 执行数据库查询
    result = await db.query(user_id)
    
    return ActionResult(
        extracted_content=f"用户信息: {result}",
        success=True
    )

# 使用
agent = Agent(task='...', llm=llm, tools=tools)
```

### 2. 自定义 Watchdog

```python
from browser_use.browser.watchdog_base import WatchdogBase

class CustomWatchdog(WatchdogBase):
    """自定义监控守护进程"""
    
    async def on_page_load(self, page: Page) -> None:
        """页面加载时触发"""
        # 自定义逻辑
        pass
    
    async def on_navigation(self, url: str) -> None:
        """导航时触发"""
        # 自定义逻辑
        pass

# 注册
browser = Browser()
browser.watchdogs.append(CustomWatchdog())
```

### 3. 自定义 LLM 适配器

```python
from browser_use.llm.base import BaseChatModel
from browser_use.agent.views import AgentOutput

class MyCustomLLM(BaseChatModel):
    """自定义 LLM 适配器"""
    
    async def get_response(
        self,
        messages: list[BaseMessage]
    ) -> AgentOutput:
        """实现 LLM 调用逻辑"""
        # 1. 转换消息格式
        formatted_messages = self._format_messages(messages)
        
        # 2. 调用你的 LLM API
        response = await my_llm_api.chat(formatted_messages)
        
        # 3. 解析响应为 AgentOutput
        return self._parse_response(response)

# 使用
llm = MyCustomLLM(api_key='...')
agent = Agent(task='...', llm=llm)
```

### 4. 自定义系统提示词

```python
custom_prompt = """
你是一个专业的网页自动化助手。
特殊规则：
1. 总是先检查页面是否加载完成
2. 遇到验证码时等待用户输入
3. ...
"""

agent = Agent(
    task='...',
    llm=llm,
    extend_system_message=custom_prompt  # 扩展系统提示词
    # 或
    override_system_message=custom_prompt  # 完全替换
)
```

---

## 数据流图

### Agent 决策流程

```
┌─────────────────────────────────────────────────────────┐
│                    Browser State                         │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐             │
│  │   URL    │  │   DOM    │  │ Elements │             │
│  └────┬─────┘  └────┬─────┘  └────┬─────┘             │
└───────┼─────────────┼─────────────┼────────────────────┘
        │             │             │
        └─────────────┴─────────────┘
                      │
                      ▼
        ┌─────────────────────────┐
        │   Message Manager       │
        │  • 构建提示词            │
        │  • 添加历史记录          │
        │  • 压缩上下文            │
        └────────────┬────────────┘
                     │
                     ▼
        ┌─────────────────────────┐
        │         LLM             │
        │  • 理解任务             │
        │  • 规划动作             │
        │  • 生成响应             │
        └────────────┬────────────┘
                     │
                     ▼
        ┌─────────────────────────┐
        │     AgentOutput         │
        │  • current_state        │
        │  • actions[]            │
        │  • done                 │
        └────────────┬────────────┘
                     │
                     ▼
        ┌─────────────────────────┐
        │    Action Executor      │
        │  • 验证动作             │
        │  • 调用 Actor           │
        │  • 收集结果             │
        └────────────┬────────────┘
                     │
                     ▼
        ┌─────────────────────────┐
        │    ActionResult[]       │
        │  • success              │
        │  • extracted_content    │
        │  • error                │
        └─────────────────────────┘
```

---

## 配置系统

### 全局配置 (`config.py`)

```python
from browser_use.config import CONFIG

# 日志级别
CONFIG.BROWSER_USE_LOGGING_LEVEL = 'info'

# CDP 日志级别
CONFIG.CDP_LOGGING_LEVEL = 'WARNING'

# 遥测
CONFIG.ANONYMIZED_TELEMETRY = True

# 版本检查
CONFIG.BROWSER_USE_VERSION_CHECK = True
```

### Agent 配置

```python
agent = Agent(
    task='任务描述',
    llm=llm,
    browser=browser,
    
    # 视觉配置
    use_vision=True,  # 启用视觉理解
    vision_detail_level='auto',  # 'low', 'high', 'auto'
    
    # 行为配置
    max_actions_per_step=3,  # 每步最多执行的动作数
    max_failures=3,  # 最大失败重试次数
    flash_mode=False,  # 快速模式（跳过思考）
    
    # 工具配置
    tools=tools,  # 自定义工具
    
    # 输出配置
    output_model_schema=MyOutputModel,  # 结构化输出
    generate_gif=True,  # 生成 GIF
    
    # 文件配置
    available_file_paths=['./data'],  # 可访问的文件路径
    save_conversation_path='./history.json',  # 保存对话
)
```

---

## 性能优化

### 1. DOM 优化

```python
browser = Browser(
    paint_order_filtering=True,  # 启用绘制顺序过滤
    highlight_elements=False,  # 禁用元素高亮（提升性能）
)
```

### 2. 消息压缩

```python
agent = Agent(
    max_history_items=10,  # 限制历史记录数量
    # MessageManager 会自动压缩旧消息
)
```

### 3. 视觉模式

```python
agent = Agent(
    use_vision='auto',  # 仅在需要时使用视觉
    # use_vision=False,  # 完全禁用（更快）
    # use_vision=True,   # 总是使用（更准确）
)
```

---

## 调试技巧

### 1. 启用详细日志

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

### 2. 保存对话历史

```python
agent = Agent(
    save_conversation_path='./debug_history.json'
)
```

### 3. 生成 GIF

```python
agent = Agent(
    generate_gif='./debug.gif'  # 或 True 使用默认路径
)
```

### 4. 保持浏览器打开

```python
browser = Browser(
    keep_alive=True,  # 任务完成后不关闭浏览器
    headless=False,   # 显示浏览器窗口
)
```

---

## 最佳实践

### 1. 任务描述

✅ **好的任务描述：**
```python
task = """
1. 访问 https://example.com
2. 使用 extract 动作提取前 5 个产品的名称和价格
3. 使用 write_file 动作保存到 products.csv
"""
```

❌ **不好的任务描述：**
```python
task = "帮我找点东西"  # 太模糊
```

### 2. 工具使用

```python
# 为工具提供清晰的描述
@tools.action('从数据库查询用户信息，需要提供用户ID')
async def query_user(user_id: str) -> ActionResult:
    pass
```

### 3. 错误处理

```python
try:
    result = await agent.run()
except Exception as e:
    logger.error(f"Agent 执行失败: {e}")
    # 保存状态以便调试
    agent.save_history('./error_history.json')
```

---

## 常见问题

### Q: 如何提高准确率？
A: 
1. 使用更强大的 LLM（如 ChatBrowserUse、GPT-4）
2. 启用视觉模式 `use_vision=True`
3. 提供详细的任务描述
4. 使用自定义系统提示词

### Q: 如何加快执行速度？
A: 
1. 使用 `flash_mode=True`
2. 禁用视觉 `use_vision=False`
3. 减少 `max_actions_per_step`
4. 使用更快的 LLM（如 Gemini Flash）

### Q: 如何处理验证码？
A: 
1. 使用云浏览器 `Browser(use_cloud=True)`
2. 使用真实浏览器配置文件保持登录状态
3. 添加自定义工具处理验证码

### Q: 如何调试失败的任务？
A: 
1. 启用详细日志
2. 保存对话历史
3. 生成 GIF 查看执行过程
4. 使用 `keep_alive=True` 保持浏览器打开

---

## 相关资源

- 官方文档: https://docs.browser-use.com/
- GitHub: https://github.com/browser-use/browser-use
- Discord 社区: https://link.browser-use.com/discord
- 示例代码: `examples/` 目录

---

## 总结

Browser-Use 的架构设计遵循以下原则：

1. **模块化**: 每个模块职责清晰，易于扩展
2. **异步优先**: 充分利用 Python 异步特性
3. **可观测性**: 完善的日志和调试工具
4. **容错性**: 自动重试和错误恢复
5. **灵活性**: 支持多种 LLM 和自定义扩展

通过理解这些核心概念，你可以：
- 有效使用 Browser-Use
- 开发自定义功能
- 优化性能
- 调试问题
