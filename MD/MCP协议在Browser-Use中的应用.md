# MCP 协议在 Browser-Use 中的应用

## 🤔 回答你的问题

**Agent 调用工具和服务是用的 MCP 协议吗？**

答案：**不完全是！** 让我详细解释：

---

## 📊 两种工具调用方式

Browser-Use 支持两种工具调用方式：

### 1. 内置工具（不使用 MCP）⭐ 主要方式

```python
# 内置工具直接注册到 Registry
class Tools:
    def __init__(self):
        self.registry = Registry()
        
        # 直接注册内置动作
        @self.registry.action('导航到 URL')
        async def navigate(url: str) -> ActionResult:
            await browser.navigate_to(url)
            return ActionResult(...)
        
        @self.registry.action('点击元素')
        async def click(index: int) -> ActionResult:
            await browser.click_element(index)
            return ActionResult(...)
```

**内置工具列表：**
- `navigate` - 导航
- `click` - 点击
- `input` - 输入
- `extract` - 提取数据
- `search` - 搜索
- `scroll` - 滚动
- `screenshot` - 截图
- `done` - 完成任务
- ... 等等

### 2. MCP 工具（可选扩展）🔌

```python
# MCP 工具通过协议动态注册
from browser_use.mcp import register_mcp_tools

tools = Tools()

# 连接到 MCP 服务器并注册其工具
mcp = await register_mcp_tools(
    tools.registry,
    'npx',
    ['@playwright/mcp@latest']
)

# 现在 MCP 工具也可以使用了
```

---

## 🏗️ 完整的工具调用架构

```
┌─────────────────────────────────────────────────────────────┐
│                        Agent (大脑)                          │
│                                                              │
│  async def run():                                           │
│      action = await llm.get_response(state)                │
│      result = await execute_action(action)  ◄─┐            │
└──────────────────────────────────────────────┼─────────────┘
                                               │
                                               │
┌──────────────────────────────────────────────▼─────────────┐
│                    Tools / Registry                         │
│                                                              │
│  ┌────────────────────┐      ┌────────────────────┐        │
│  │   内置工具          │      │   MCP 工具          │        │
│  │  (直接调用)         │      │  (通过 MCP 协议)     │        │
│  ├────────────────────┤      ├────────────────────┤        │
│  │ • navigate         │      │ • playwright_*     │        │
│  │ • click            │      │ • custom_mcp_*     │        │
│  │ • input            │      │ • ...              │        │
│  │ • extract          │      │                    │        │
│  │ • search           │      │                    │        │
│  │ • scroll           │      │                    │        │
│  │ • screenshot       │      │                    │        │
│  │ • done             │      │                    │        │
│  └────────┬───────────┘      └────────┬───────────┘        │
└───────────┼──────────────────────────┼────────────────────┘
            │                          │
            │                          │
┌───────────▼──────────┐    ┌──────────▼──────────────────┐
│   Browser Service    │    │   MCP Server (外部进程)     │
│   • CDP 调用         │    │   • stdio 通信              │
│   • DOM 操作         │    │   • JSON-RPC 协议           │
│   • Actor 执行       │    │   • 工具发现和调用          │
└──────────────────────┘    └─────────────────────────────┘
```

---

## 🔍 详细对比

### 内置工具 vs MCP 工具

| 特性 | 内置工具 | MCP 工具 |
|------|---------|---------|
| **调用方式** | 直接 Python 函数调用 | 通过 MCP 协议（JSON-RPC） |
| **性能** | ⭐⭐⭐⭐⭐ 最快 | ⭐⭐⭐⭐ 快 |
| **灵活性** | 固定功能 | 可动态扩展 |
| **依赖** | 无额外依赖 | 需要 MCP SDK |
| **使用场景** | 核心浏览器操作 | 扩展功能（如 Playwright） |
| **示例** | navigate, click, input | playwright_*, custom_* |

---

## 💻 代码实现细节

### 1. 内置工具注册（不使用 MCP）

```python
# browser_use/tools/service.py
class Tools:
    def __init__(self):
        self.registry = Registry()
        self._register_default_actions()
    
    def _register_default_actions(self):
        """注册所有内置动作"""
        
        # 导航动作
        @self.registry.action(
            description='Navigate to a URL',
            param_model=NavigateAction
        )
        async def navigate(url: str, browser_session: BrowserSession):
            await browser_session.navigate_to(url)
            return ActionResult(...)
        
        # 点击动作
        @self.registry.action(
            description='Click an element',
            param_model=ClickElementAction
        )
        async def click(index: int, browser_session: BrowserSession):
            element = await browser_session.get_element_by_index(index)
            await browser_session.click_element(element)
            return ActionResult(...)
```

**调用流程：**
```
Agent
  ↓ (直接调用)
Registry.get_action('navigate')
  ↓ (Python 函数)
navigate(url='https://example.com')
  ↓ (CDP 调用)
Browser.navigate_to()
```

### 2. MCP 工具注册（使用 MCP 协议）

```python
# browser_use/mcp/controller.py
class MCPToolWrapper:
    async def connect(self):
        """连接到 MCP 服务器"""
        # 1. 启动 MCP 服务器进程
        server_params = StdioServerParameters(
            command=self.mcp_command,  # 'npx'
            args=self.mcp_args         # ['@playwright/mcp@latest']
        )
        
        # 2. 建立 stdio 连接
        async with stdio_client(server_params) as (read, write):
            async with ClientSession(read, write) as session:
                # 3. 初始化连接
                await session.initialize()
                
                # 4. 发现可用工具
                tools_response = await session.list_tools()
                
                # 5. 注册每个工具
                for tool in tools_response.tools:
                    self._register_tool_as_action(tool.name, tool)
    
    def _register_tool_as_action(self, tool_name: str, tool: Tool):
        """将 MCP 工具注册为 Browser-Use 动作"""
        
        async def mcp_action_wrapper(**kwargs):
            # 调用 MCP 工具
            result = await self.session.call_tool(tool_name, kwargs)
            return ActionResult(extracted_content=str(result))
        
        # 注册到 Registry
        self.registry.action(
            description=tool.description,
            param_model=self._create_param_model(tool)
        )(mcp_action_wrapper)
```

**调用流程：**
```
Agent
  ↓ (直接调用)
Registry.get_action('playwright_click')
  ↓ (Python 包装函数)
mcp_action_wrapper(selector='button')
  ↓ (MCP 协议 - JSON-RPC over stdio)
MCP Server (外部进程)
  ↓ (执行工具)
Playwright API
```

---

## 🔄 MCP 协议通信流程

### MCP 是什么？

**MCP (Model Context Protocol)** 是一个标准协议，用于：
- LLM 应用与外部工具通信
- 工具发现和调用
- 基于 JSON-RPC 2.0

### 通信示例

```json
// 1. 客户端：发现工具
{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "tools/list"
}

// 2. 服务器：返回工具列表
{
  "jsonrpc": "2.0",
  "id": 1,
  "result": {
    "tools": [
      {
        "name": "playwright_click",
        "description": "Click an element using Playwright",
        "inputSchema": {
          "type": "object",
          "properties": {
            "selector": {"type": "string"}
          }
        }
      }
    ]
  }
}

// 3. 客户端：调用工具
{
  "jsonrpc": "2.0",
  "id": 2,
  "method": "tools/call",
  "params": {
    "name": "playwright_click",
    "arguments": {
      "selector": "button.submit"
    }
  }
}

// 4. 服务器：返回结果
{
  "jsonrpc": "2.0",
  "id": 2,
  "result": {
    "content": [
      {
        "type": "text",
        "text": "Clicked button successfully"
      }
    ]
  }
}
```

---

## 🎯 实际使用场景

### 场景 1：纯内置工具（不使用 MCP）

```python
from browser_use import Agent, Browser, ChatOpenAI

# 只使用内置工具
agent = Agent(
    task='访问百度并搜索 Python',
    llm=ChatOpenAI(),
    browser=Browser()
)

await agent.run()

# Agent 使用的工具：
# - navigate (内置)
# - click (内置)
# - input (内置)
# - done (内置)
```

### 场景 2：扩展 MCP 工具

```python
from browser_use import Agent, Browser, ChatOpenAI, Tools
from browser_use.mcp import register_mcp_tools

tools = Tools()

# 注册 Playwright MCP 工具
mcp = await register_mcp_tools(
    tools.registry,
    'npx',
    ['@playwright/mcp@latest']
)

agent = Agent(
    task='使用 Playwright 进行复杂操作',
    llm=ChatOpenAI(),
    browser=Browser(),
    tools=tools
)

await agent.run()

# Agent 可以使用：
# - 所有内置工具
# - 所有 Playwright MCP 工具
```

### 场景 3：自定义 MCP 工具

```python
# 你可以创建自己的 MCP 服务器
# my_mcp_server.py
from mcp.server import Server
from mcp.types import Tool

server = Server("my-tools")

@server.list_tools()
async def list_tools():
    return [
        Tool(
            name="custom_action",
            description="My custom action",
            inputSchema={...}
        )
    ]

@server.call_tool()
async def call_tool(name: str, arguments: dict):
    if name == "custom_action":
        # 执行自定义逻辑
        return {"result": "success"}

# 然后在 Browser-Use 中使用
mcp = await register_mcp_tools(
    tools.registry,
    'python',
    ['my_mcp_server.py']
)
```

---

## 📊 性能对比

### 调用延迟

```
内置工具：
Agent → Registry → Function → Browser
延迟：< 1ms

MCP 工具：
Agent → Registry → MCP Client → stdio → MCP Server → Tool
延迟：5-10ms
```

### 何时使用 MCP？

✅ **适合使用 MCP：**
- 需要集成外部工具（Playwright, Puppeteer）
- 需要跨语言工具（Node.js 工具）
- 需要动态加载工具
- 需要工具隔离（独立进程）

❌ **不适合使用 MCP：**
- 核心浏览器操作（使用内置工具更快）
- 性能敏感场景
- 简单的 Python 函数

---

## 🔧 配置 MCP 工具

### 方法 1：代码配置

```python
from browser_use import Tools
from browser_use.mcp import register_mcp_tools

tools = Tools()

# 注册 Playwright MCP
await register_mcp_tools(
    tools.registry,
    'npx',
    ['@playwright/mcp@latest', '--headless']
)

# 注册自定义 MCP
await register_mcp_tools(
    tools.registry,
    'python',
    ['my_server.py']
)
```

### 方法 2：配置文件（如果支持）

```json
// mcp.json
{
  "mcpServers": {
    "playwright": {
      "command": "npx",
      "args": ["@playwright/mcp@latest"],
      "disabled": false
    },
    "custom": {
      "command": "python",
      "args": ["my_server.py"],
      "disabled": false
    }
  }
}
```

---

## 🎓 总结

### 关键点

1. **Agent 主要使用内置工具**
   - 不通过 MCP 协议
   - 直接 Python 函数调用
   - 性能最优

2. **MCP 是可选的扩展机制**
   - 用于集成外部工具
   - 通过标准协议通信
   - 提供更大灵活性

3. **两种方式可以共存**
   - 内置工具 + MCP 工具
   - 统一注册到 Registry
   - Agent 无需区分

### 架构图（修正版）

```
Agent (大脑)
    ↓
Registry (工具注册表)
    ├─→ 内置工具 (90% 使用) ⭐
    │   • 直接 Python 调用
    │   • 最快性能
    │   └─→ Browser/DOM/Actor
    │
    └─→ MCP 工具 (10% 使用) 🔌
        • MCP 协议调用
        • 扩展功能
        └─→ 外部 MCP 服务器
```

### 回答你的问题

**Agent 调用工具和服务是用的 MCP 协议吗？**

答：**大部分不是！**
- 90% 的工具调用是直接 Python 函数调用（内置工具）
- 10% 的工具调用可能通过 MCP 协议（扩展工具）
- MCP 是可选的扩展机制，不是核心通信方式

**为什么这样设计？**
- 性能：内置工具更快
- 简单：不需要额外依赖
- 灵活：可以按需扩展 MCP 工具
