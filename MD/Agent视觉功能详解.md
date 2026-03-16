# Agent 视觉功能详解

## 🎯 核心答案

**Browser-Use 支持视觉功能（给 LLM 发送图片）！**

但是：
- ✅ **支持视觉** - 可以发送截图给 LLM
- ⚙️ **可配置** - 通过 `use_vision` 参数控制
- 🎨 **智能模式** - 默认按需发送（节省成本）

---

## 📊 三种视觉模式

### 1. `use_vision="auto"` - 智能模式（默认）⭐

**行为**: 只在需要时发送截图

```python
agent = Agent(
    task="你的任务",
    llm=ChatBrowserUse(),
    use_vision="auto",  # 默认值
)
```

**何时发送截图**:
- ✅ 当 Agent 主动调用 `screenshot` 工具时
- ✅ 当某些操作需要视觉确认时
- ❌ 其他时候不发送（节省成本）

**优点**:
- 💰 节省 Token 成本
- ⚡ 更快的响应速度
- 🎯 按需使用视觉

**适用场景**:
- 大多数自动化任务
- 成本敏感的应用
- 不需要持续视觉反馈

---

### 2. `use_vision=True` - 始终启用

**行为**: 每一步都发送截图

```python
agent = Agent(
    task="你的任务",
    llm=ChatBrowserUse(),
    use_vision=True,  # 始终发送截图
)
```

**何时发送截图**:
- ✅ 每一步都发送当前页面截图
- ✅ LLM 可以"看到"页面

**优点**:
- 🎨 LLM 可以理解页面布局
- 🔍 可以识别图片、图标、颜色
- 🎯 更准确的元素定位

**缺点**:
- 💰 Token 成本高（每张截图约 1000-2000 tokens）
- ⏱️ 响应速度慢
- 📊 需要支持视觉的模型

**适用场景**:
- 复杂的视觉任务
- 需要识别图片内容
- 页面布局复杂

---

### 3. `use_vision=False` - 完全禁用

**行为**: 从不发送截图

```python
agent = Agent(
    task="你的任务",
    llm=ChatBrowserUse(),
    use_vision=False,  # 禁用视觉
)
```

**何时发送截图**:
- ❌ 从不发送截图
- ❌ `screenshot` 工具被自动排除

**优点**:
- 💰 最低成本
- ⚡ 最快速度
- 🔧 适用于所有模型（包括不支持视觉的）

**适用场景**:
- 纯文本任务
- 使用不支持视觉的模型（如 DeepSeek, vLLM）
- 极度成本敏感

---

## 🔍 实际工作原理

### 数据流程

```
1. 浏览器截图
   ↓
2. 转换为 Base64
   ↓
3. 根据 use_vision 决定是否包含
   ↓
4. 构建消息（文本 + 图片）
   ↓
5. 发送给 LLM
```

### 代码实现

**消息构建逻辑**:
```python
# browser_use/agent/message_manager/service.py

# 决定是否包含截图
include_screenshot = False
if use_vision is True:
    # 始终包含
    include_screenshot = True
elif use_vision == 'auto':
    # 只在请求时包含
    include_screenshot = include_screenshot_requested
# else: use_vision is False, 从不包含

# 添加截图到消息
if include_screenshot and browser_state_summary.screenshot:
    screenshots.append(browser_state_summary.screenshot)
```

**消息格式**:
```python
# 文本 + 图片的多模态消息
message = {
    "role": "user",
    "content": [
        {
            "type": "text",
            "text": "当前页面状态: ..."
        },
        {
            "type": "image",
            "source": {
                "type": "base64",
                "media_type": "image/png",
                "data": "iVBORw0KGgoAAAANS..."
            }
        }
    ]
}
```

---

## 🎨 支持视觉的模型

### ✅ 完全支持

| 模型 | 提供商 | 推荐 |
|------|--------|------|
| ChatBrowserUse | Browser-Use | ⭐⭐⭐ |
| GPT-4o, GPT-4o-mini | OpenAI | ⭐⭐⭐ |
| Claude Sonnet 4, Opus 4 | Anthropic | ⭐⭐⭐ |
| Gemini 2.0 Flash, Pro | Google | ⭐⭐ |
| Grok-2, Grok-4 | xAI | ⭐⭐ |

### ❌ 不支持

| 模型 | 提供商 | 说明 |
|------|--------|------|
| DeepSeek | DeepSeek | 自动设置 `use_vision=False` |
| Grok-3, Grok-Code | xAI | 自动设置 `use_vision=False` |
| vLLM 本地模型 | 本地 | 大多数不支持视觉 |
| Ollama 本地模型 | 本地 | 部分支持（如 LLaVA） |

---

## 💡 使用建议

### 1. 默认使用 `auto` 模式

```python
# 推荐：让 Agent 自己决定何时需要视觉
agent = Agent(
    task="搜索天气并保存",
    llm=ChatBrowserUse(),
    use_vision="auto",  # 默认值，可以省略
)
```

**为什么**:
- 💰 节省成本（只在需要时使用）
- ⚡ 更快速度
- 🎯 智能决策

---

### 2. 复杂视觉任务使用 `True`

```python
# 需要识别图片、颜色、布局时
agent = Agent(
    task="找出页面中所有红色按钮并点击",
    llm=ChatBrowserUse(),
    use_vision=True,  # 始终发送截图
)
```

**适用场景**:
- 识别图片内容
- 判断颜色、样式
- 复杂的页面布局
- 验证码识别

---

### 3. 不支持视觉的模型使用 `False`

```python
# DeepSeek, vLLM 等不支持视觉的模型
agent = Agent(
    task="搜索天气并保存",
    llm=ChatOpenAI(
        model="deepseek-chat",
        base_url="https://api.deepseek.com"
    ),
    use_vision=False,  # 必须禁用
)
```

**自动处理**:
- DeepSeek 会自动设置 `use_vision=False`
- Grok-3 会自动设置 `use_vision=False`

---

## 📊 成本对比

### Token 消耗

| 模式 | 每步 Token | 10 步任务 | 成本（GPT-4o） |
|------|-----------|----------|---------------|
| `use_vision=False` | ~1,000 | ~10,000 | $0.025 |
| `use_vision="auto"` | ~1,500 | ~15,000 | $0.038 |
| `use_vision=True` | ~3,000 | ~30,000 | $0.075 |

**说明**:
- 每张截图约增加 1000-2000 tokens
- 实际成本取决于页面复杂度
- 使用 ChatBrowserUse 成本更低

---

## 🎯 实际案例

### 案例 1: 搜索天气（不需要视觉）

```python
agent = Agent(
    task="搜索最近15天的天气，并保存为excel",
    llm=ChatBrowserUse(),
    use_vision="auto",  # 或 False
)
```

**为什么不需要视觉**:
- ✅ 文本数据足够
- ✅ 不需要识别图片
- ✅ 节省成本

**Agent 的工作流程**:
1. 搜索天气网站（文本）
2. 提取天气数据（文本）
3. 保存为 CSV（文本）

---

### 案例 2: 识别验证码（需要视觉）

```python
agent = Agent(
    task="识别验证码并输入",
    llm=ChatBrowserUse(),
    use_vision=True,  # 必须启用
)
```

**为什么需要视觉**:
- ✅ 需要"看到"验证码图片
- ✅ 识别图片中的文字
- ✅ 判断验证码类型

**Agent 的工作流程**:
1. 截图页面（包含验证码）
2. LLM 识别验证码内容
3. 输入验证码

---

### 案例 3: 点击特定颜色的按钮（需要视觉）

```python
agent = Agent(
    task="点击页面中的红色按钮",
    llm=ChatBrowserUse(),
    use_vision=True,  # 必须启用
)
```

**为什么需要视觉**:
- ✅ 需要识别颜色
- ✅ 文本无法描述颜色
- ✅ 需要视觉定位

---

## 🔧 高级配置

### 1. 调整截图质量

```python
agent = Agent(
    task="你的任务",
    llm=ChatBrowserUse(),
    use_vision=True,
    vision_detail_level="high",  # 'auto', 'low', 'high'
)
```

**选项**:
- `"auto"` - 自动选择（默认）
- `"low"` - 低质量（更少 tokens）
- `"high"` - 高质量（更多 tokens）

---

### 2. 调整截图尺寸

```python
agent = Agent(
    task="你的任务",
    llm=ChatBrowserUse(),
    use_vision=True,
    llm_screenshot_size=(1400, 850),  # (宽, 高)
)
```

**说明**:
- Claude Sonnet 自动设置为 (1400, 850)
- 更小的尺寸 = 更少 tokens
- 更大的尺寸 = 更清晰但更贵

---

### 3. 手动请求截图

```python
# 在 auto 模式下，Agent 可以主动请求截图
agent = Agent(
    task="截图并保存",
    llm=ChatBrowserUse(),
    use_vision="auto",
)

# Agent 会调用 screenshot 工具
# 此时会自动包含截图在下一次消息中
```

---

## 📚 相关代码

### 消息管理器

```python
# browser_use/agent/message_manager/service.py

class MessageManager:
    def __init__(
        self,
        vision_detail_level: Literal['auto', 'low', 'high'] = 'auto',
        llm_screenshot_size: tuple[int, int] | None = None,
        sample_images: list[ContentPartImageParam] | None = None,
        ...
    ):
        self.vision_detail_level = vision_detail_level
        self.llm_screenshot_size = llm_screenshot_size
        self.sample_images = sample_images
```

### Agent 初始化

```python
# browser_use/agent/service.py

class Agent:
    def __init__(
        self,
        use_vision: bool | Literal['auto'] = True,
        vision_detail_level: Literal['auto', 'low', 'high'] = 'auto',
        llm_screenshot_size: tuple[int, int] | None = None,
        ...
    ):
        # 自动排除 screenshot 工具（如果 use_vision != 'auto'）
        if use_vision != 'auto':
            self.tools.exclude_action('screenshot')
```

---

## 🎓 最佳实践

### 1. 优先使用 `auto` 模式

```python
# ✅ 推荐
agent = Agent(task="...", llm=llm, use_vision="auto")

# ❌ 不推荐（除非确实需要）
agent = Agent(task="...", llm=llm, use_vision=True)
```

### 2. 根据任务选择模式

```python
# 文本任务 → False 或 auto
agent = Agent(task="提取数据", use_vision=False)

# 视觉任务 → True
agent = Agent(task="识别验证码", use_vision=True)

# 混合任务 → auto
agent = Agent(task="浏览网页", use_vision="auto")
```

### 3. 考虑成本和性能

```python
# 成本敏感 → False
agent = Agent(task="...", use_vision=False)

# 性能优先 → True
agent = Agent(task="...", use_vision=True)

# 平衡 → auto
agent = Agent(task="...", use_vision="auto")
```

---

## 🎉 总结

### 核心要点

1. **Browser-Use 支持视觉功能** ✅
   - 可以发送截图给 LLM
   - 支持多模态消息

2. **三种模式**
   - `"auto"` - 智能按需（默认，推荐）
   - `True` - 始终启用（视觉任务）
   - `False` - 完全禁用（文本任务）

3. **成本考虑**
   - 每张截图约 1000-2000 tokens
   - `auto` 模式最经济
   - `True` 模式成本最高

4. **模型支持**
   - ChatBrowserUse, GPT-4o, Claude Sonnet 4 - 完全支持
   - DeepSeek, vLLM - 不支持（自动禁用）

### 你的案例

**"搜索天气并保存 Excel"**:
- ❌ 不需要视觉
- ✅ 文本数据足够
- 💰 使用 `use_vision=False` 或 `"auto"` 节省成本

**如果需要识别天气图标**:
- ✅ 需要视觉
- 🎨 使用 `use_vision=True`
- 💰 成本更高但更准确

---

## 📝 相关文档

- [Agent工具完整列表.md](./Agent工具完整列表.md) - 所有可用工具
- [快速运行指南.md](./快速运行指南.md) - 如何运行项目
- [支持的LLM列表.md](./支持的LLM列表.md) - 支持的模型

---

**Browser-Use 既支持纯文本模式，也支持视觉模式，你可以根据任务需求灵活选择！** 🚀
