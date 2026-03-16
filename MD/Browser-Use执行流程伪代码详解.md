# Browser-Use 执行流程伪代码详解

> 基于实际代码的执行流程说明，用伪代码展示核心逻辑

## 📋 目录

1. [整体执行流程](#整体执行流程)
2. [Agent 主循环](#agent-主循环)
3. [单步执行详解](#单步执行详解)
4. [浏览器状态获取](#浏览器状态获取)
5. [LLM 决策过程](#llm-决策过程)
6. [动作执行](#动作执行)
7. [DOM 处理流程](#dom-处理流程)

---

## 🎯 整体执行流程

### 用户代码

```python
# 用户编写的代码
from browser_use import Agent, Browser, ChatOpenAI

agent = Agent(
    task="访问百度并搜索 Python 教程",
    llm=ChatOpenAI(model="gpt-4"),
    browser=Browser()
)

# 启动执行
history = await agent.run(max_steps=100)
```

### Agent.run() 伪代码

```python
async def run(max_steps=100):
    """
    Agent 的主入口函数
    负责整个任务的生命周期管理
    """
    
    # ============ 1. 初始化阶段 ============
    print("🎯 任务:", self.task)
    print("🤖 使用模型:", self.llm.model)
    
    # 启动浏览器
    await browser.start()
    # 实际调用: browser_use/browser/session.py::start()
    # - 如果是本地浏览器: 启动 Chrome 进程
    # - 如果是 CDP URL: 连接到远程浏览器
    # - 附加所有 Watchdogs (监控器)
    
    # 注册工具
    await register_tools()
    # 实际调用: browser_use/agent/service.py::_register_skills_as_actions()
    # - 注册内置工具 (navigate, click, input, etc.)
    # - 注册自定义工具 (如果有)
    # - 注册 MCP 工具 (如果配置了)
    
    # 执行初始动作 (如果有)
    if initial_actions:
        await execute_initial_actions()
        # 例如: 直接打开某个 URL
    
    # ============ 2. 主循环阶段 ============
    step_number = 0
    while step_number < max_steps:
        
        # 检查暂停/停止标志
        if paused:
            await wait_for_resume()
        if stopped:
            break
        
        # 检查失败次数
        if consecutive_failures >= max_failures:
            print("❌ 连续失败次数过多，停止执行")
            break
        
        # 执行单步
        is_done = await execute_step(step_number)
        
        if is_done:
            print("✅ 任务完成!")
            break
        
        step_number += 1
    
    # ============ 3. 清理阶段 ============
    # 生成 GIF (如果配置了)
    if generate_gif:
        create_gif(history)
    
    # 关闭浏览器
    await browser.close()
    
    # 返回历史记录
    return history
```

---

## 🔄 Agent 主循环

### execute_step() 伪代码

```python
async def execute_step(step_number):
    """
    执行单个步骤
    这是 Agent 的核心循环单元
    """
    
    print(f"🚶 开始执行第 {step_number + 1} 步...")
    
    try:
        # 设置超时 (默认 120 秒)
        await asyncio.wait_for(
            step(step_number),
            timeout=120
        )
    except TimeoutError:
        print(f"⏰ 第 {step_number + 1} 步超时")
        consecutive_failures += 1
        return False
    
    # 检查是否完成
    if history.is_done():
        print("✅ Agent 标记任务为完成")
        return True
    
    return False
```

### step() 详细伪代码

```python
async def step(step_number):
    """
    单步执行的核心逻辑
    包含: 获取状态 → 询问 LLM → 执行动作 → 更新状态
    """
    
    step_start_time = time.now()
    
    # ============ 阶段 1: 准备上下文 ============
    print("📊 获取浏览器当前状态...")
    browser_state = await prepare_context()
    # 返回: BrowserStateSummary
    # - url: 当前 URL
    # - title: 页面标题  
    # - dom_state: DOM 树和可交互元素
    # - screenshot: 截图 (如果启用视觉)
    # - tabs: 所有标签页信息
    
    # ============ 阶段 2: 获取下一个动作 ============
    print("🤔 询问 LLM 下一步应该做什么...")
    await get_next_action(browser_state)
    # 这个函数会:
    # 1. 构建提示词
    # 2. 调用 LLM
    # 3. 解析响应
    # 4. 存储到 self.current_action
    
    # ============ 阶段 3: 执行动作 ============
    print("⚡ 执行 LLM 建议的动作...")
    results = await execute_actions()
    # 执行 self.current_action 中的所有动作
    # 返回: list[ActionResult]
    
    # ============ 阶段 4: 后处理 ============
    print("📝 更新状态和历史记录...")
    await post_process(results)
    # - 更新历史记录
    # - 检查下载文件
    # - 判断是否完成
    # - 重置失败计数 (如果成功)
    
    step_duration = time.now() - step_start_time
    print(f"✅ 第 {step_number + 1} 步完成，耗时 {step_duration}s")
```

---

## 📊 浏览器状态获取

### prepare_context() 伪代码

```python
async def prepare_context():
    """
    获取当前浏览器状态
    这是 Agent 的"眼睛"
    """
    
    # 获取当前页面
    page = await browser.get_current_page()
    
    # 获取基本信息
    url = await page.get_url()
    title = await page.get_title()
    
    # ============ 核心: 获取 DOM 状态 ============
    dom_state = await get_dom_state()
    # 这是最复杂的部分，详见下文
    
    # 获取截图 (如果启用视觉)
    screenshot = None
    if use_vision:
        screenshot = await page.screenshot()
    
    # 获取所有标签页
    tabs = await browser.get_all_tabs()
    
    # 组装状态摘要
    state = BrowserStateSummary(
        url=url,
        title=title,
        dom_state=dom_state,
        screenshot=screenshot,
        tabs=tabs
    )
    
    return state
```

### get_dom_state() 详细伪代码

```python
async def get_dom_state():
    """
    获取 DOM 状态
    实际调用: browser_use/browser/session.py::get_browser_state_summary()
    """
    
    # ============ 1. 获取原始 DOM 树 ============
    print("🌳 获取 DOM 树...")
    raw_dom = await page.evaluate_javascript("""
        // 执行 JavaScript 获取 DOM
        function getDOMTree() {
            // 递归遍历 DOM
            // 收集所有节点信息
            return traverseDOM(document.body);
        }
        getDOMTree();
    """)
    # 实际调用: browser_use/dom/service.py
    
    # ============ 2. 增强 DOM 树 ============
    print("✨ 增强 DOM 树...")
    enhanced_dom = enhance_dom_tree(raw_dom)
    # 实际调用: browser_use/dom/enhanced_snapshot.py
    # - 添加元素坐标
    # - 添加可见性信息
    # - 添加交互性信息
    
    # ============ 3. 序列化 DOM ============
    print("📦 序列化可交互元素...")
    selector_map = serialize_dom(enhanced_dom)
    # 实际调用: browser_use/dom/serializer/serializer.py
    # 返回: {index: EnhancedDOMTreeNode}
    # 例如:
    # {
    #     1: <button id="search">搜索</button>,
    #     2: <input id="query" />,
    #     3: <a href="/about">关于</a>,
    #     ...
    # }
    
    # ============ 4. 过滤和优化 ============
    print("🔍 过滤可交互元素...")
    filtered_map = filter_elements(selector_map)
    # - 移除不可见元素
    # - 移除被遮挡元素 (paint order filtering)
    # - 移除重复元素
    
    # ============ 5. 生成文本表示 ============
    print("📝 生成 LLM 可读的文本...")
    dom_text = generate_dom_text(filtered_map)
    # 转换为 LLM 可以理解的格式
    # 例如:
    # """
    # [1] <button id="search">搜索</button>
    # [2] <input id="query" placeholder="输入关键词" />
    # [3] <a href="/about">关于我们</a>
    # """
    
    return DOMState(
        selector_map=filtered_map,
        dom_text=dom_text,
        element_count=len(filtered_map)
    )
```

---

## 🤖 LLM 决策过程

### get_next_action() 伪代码

```python
async def get_next_action(browser_state):
    """
    询问 LLM 下一步应该做什么
    这是 Agent 的"大脑"
    """
    
    # ============ 1. 构建消息历史 ============
    messages = build_messages(browser_state)
    # 实际调用: browser_use/agent/message_manager/service.py
    
    # ============ 2. 构建系统提示词 ============
    system_prompt = get_system_prompt()
    # 实际文件: browser_use/agent/system_prompts/system_prompt.md
    # 内容包括:
    # - Agent 的角色定义
    # - 可用的动作列表
    # - 输出格式要求
    # - 最佳实践建议
    
    # ============ 3. 构建用户消息 ============
    user_message = f"""
    任务: {self.task}
    
    当前状态:
    - URL: {browser_state.url}
    - 标题: {browser_state.title}
    - 可交互元素:
    {browser_state.dom_state.dom_text}
    
    历史动作:
    {format_history(self.history)}
    
    下一步应该做什么?
    """
    
    # 添加截图 (如果有)
    if browser_state.screenshot:
        user_message.add_image(browser_state.screenshot)
    
    # ============ 4. 调用 LLM ============
    print("🧠 调用 LLM...")
    response = await llm.get_response([
        SystemMessage(system_prompt),
        *messages,  # 历史消息
        UserMessage(user_message)
    ])
    # 实际调用: browser_use/llm/*/chat.py
    # 例如: browser_use/llm/openai/chat.py
    
    # ============ 5. 解析响应 ============
    print("📋 解析 LLM 响应...")
    agent_output = parse_response(response)
    # 实际调用: browser_use/llm/*/serializer.py
    # 返回: AgentOutput
    # {
    #     current_state: {
    #         evaluation: "页面已加载，找到了搜索框",
    #         next_goal: "在搜索框中输入 Python 教程"
    #     },
    #     actions: [
    #         {
    #             input: {
    #                 index: 2,
    #                 text: "Python 教程"
    #             }
    #         }
    #     ],
    #     done: false
    # }
    
    # ============ 6. 存储动作 ============
    self.current_action = agent_output.actions
    self.current_state = agent_output.current_state
    
    print(f"💭 LLM 思考: {agent_output.current_state.evaluation}")
    print(f"🎯 下一步目标: {agent_output.current_state.next_goal}")
    print(f"📋 计划执行 {len(agent_output.actions)} 个动作")
```


### build_messages() 详细伪代码

```python
def build_messages(browser_state):
    """
    构建发送给 LLM 的消息历史
    实际调用: browser_use/agent/message_manager/service.py
    """
    
    messages = []
    
    # 遍历历史记录
    for history_item in self.history:
        
        # 添加用户消息 (浏览器状态)
        messages.append(UserMessage(
            content=f"""
            状态:
            URL: {history_item.state.url}
            可交互元素: {history_item.state.dom_text}
            """
        ))
        
        # 添加助手消息 (Agent 的决策)
        if history_item.model_output:
            messages.append(AssistantMessage(
                content=format_agent_output(history_item.model_output)
            ))
        
        # 添加工具调用结果
        if history_item.result:
            messages.append(ToolMessage(
                content=format_results(history_item.result)
            ))
    
    # ============ 消息压缩 ============
    # 如果消息太多，压缩旧消息
    if count_tokens(messages) > max_tokens:
        messages = compress_messages(messages)
        # 策略:
        # 1. 保留最近的 N 条消息
        # 2. 压缩中间的消息为摘要
        # 3. 始终保留系统消息
    
    return messages
```

---

## ⚡ 动作执行

### execute_actions() 伪代码

```python
async def execute_actions():
    """
    执行 LLM 建议的动作列表
    实际调用: browser_use/agent/service.py::_execute_actions()
    """
    
    results = []
    
    # 遍历所有动作
    for action in self.current_action:
        
        # 解析动作类型
        action_type = get_action_type(action)
        # 例如: "navigate", "click", "input", "extract"
        
        print(f"⚡ 执行动作: {action_type}")
        
        # ============ 根据动作类型执行 ============
        if action_type == "navigate":
            result = await execute_navigate(action)
        
        elif action_type == "click":
            result = await execute_click(action)
        
        elif action_type == "input":
            result = await execute_input(action)
        
        elif action_type == "extract":
            result = await execute_extract(action)
        
        elif action_type == "done":
            result = await execute_done(action)
        
        else:
            # 自定义工具
            result = await execute_custom_tool(action)
        
        results.append(result)
        
        # 如果动作失败，可能需要停止
        if result.error and not skip_on_error:
            break
    
    return results
```

### execute_click() 详细伪代码

```python
async def execute_click(action):
    """
    执行点击动作
    实际调用: browser_use/tools/service.py::click()
    """
    
    # 获取元素索引
    index = action.click.index
    print(f"🖱️ 点击元素 [{index}]")
    
    # ============ 1. 获取元素 ============
    element = await browser.get_element_by_index(index)
    # 实际调用: browser_use/browser/session.py::get_element_by_index()
    # 从 selector_map 中查找
    
    if not element:
        return ActionResult(
            error=f"找不到索引为 {index} 的元素"
        )
    
    # ============ 2. 验证元素 ============
    # 检查元素是否可见
    if not element.is_visible:
        return ActionResult(
            error=f"元素 [{index}] 不可见"
        )
    
    # 检查元素是否可点击
    if not element.is_clickable:
        return ActionResult(
            error=f"元素 [{index}] 不可点击"
        )
    
    # ============ 3. 高亮元素 (如果启用) ============
    if highlight_elements:
        await browser.highlight_element(element)
    
    # ============ 4. 执行点击 ============
    try:
        await browser.click_element(element)
        # 实际调用: browser_use/actor/element.py::click_element()
        # 底层使用 CDP 协议:
        # await cdp.send('Input.dispatchMouseEvent', {
        #     'type': 'mousePressed',
        #     'x': element.x,
        #     'y': element.y,
        #     'button': 'left',
        #     'clickCount': 1
        # })
        
        # 等待页面稳定
        await wait_for_page_load()
        
        return ActionResult(
            extracted_content=f"成功点击元素 [{index}]: {element.text}",
            success=True
        )
        
    except Exception as e:
        return ActionResult(
            error=f"点击失败: {str(e)}"
        )
```

### execute_input() 详细伪代码

```python
async def execute_input(action):
    """
    执行输入动作
    实际调用: browser_use/tools/service.py::input_text()
    """
    
    index = action.input.index
    text = action.input.text
    print(f"⌨️ 在元素 [{index}] 中输入: {text}")
    
    # ============ 1. 获取元素 ============
    element = await browser.get_element_by_index(index)
    
    if not element:
        return ActionResult(error=f"找不到元素 [{index}]")
    
    # ============ 2. 验证是输入框 ============
    if element.node_name not in ['input', 'textarea']:
        return ActionResult(
            error=f"元素 [{index}] 不是输入框"
        )
    
    # ============ 3. 聚焦元素 ============
    await browser.focus_element(element)
    
    # ============ 4. 清空现有内容 ============
    await browser.clear_element(element)
    
    # ============ 5. 输入文本 ============
    try:
        await browser.type_text(element, text)
        # 实际调用: browser_use/actor/element.py::type_text()
        # 底层使用 CDP 协议:
        # for char in text:
        #     await cdp.send('Input.dispatchKeyEvent', {
        #         'type': 'keyDown',
        #         'text': char
        #     })
        #     await cdp.send('Input.dispatchKeyEvent', {
        #         'type': 'keyUp',
        #         'text': char
        #     })
        
        return ActionResult(
            extracted_content=f"成功输入文本到元素 [{index}]",
            success=True
        )
        
    except Exception as e:
        return ActionResult(error=f"输入失败: {str(e)}")
```

### execute_extract() 详细伪代码

```python
async def execute_extract(action):
    """
    执行数据提取动作
    实际调用: browser_use/tools/service.py::extract()
    """
    
    query = action.extract.query
    print(f"📤 提取数据: {query}")
    
    # ============ 1. 获取页面内容 ============
    # 方式 1: 使用 Markdown 提取
    markdown = await extract_markdown()
    # 实际调用: browser_use/dom/markdown_extractor.py
    # - 将 HTML 转换为 Markdown
    # - 过滤噪音内容
    # - 保留主要内容
    
    # 方式 2: 使用 DOM 文本
    dom_text = browser_state.dom_state.dom_text
    
    # ============ 2. 构建提取提示词 ============
    extract_prompt = f"""
    从以下内容中提取: {query}
    
    页面内容:
    {markdown}
    
    请提取相关信息并以结构化格式返回。
    """
    
    # ============ 3. 调用 LLM 提取 ============
    response = await llm.get_response([
        SystemMessage("你是一个数据提取助手"),
        UserMessage(extract_prompt)
    ])
    
    extracted_data = response.completion
    
    # ============ 4. 保存提取的数据 ============
    # 如果数据太长，保存到文件
    if len(extracted_data) > 1000:
        filename = await file_system.save(extracted_data)
        memory = f"数据已保存到 {filename}"
    else:
        memory = extracted_data
    
    return ActionResult(
        extracted_content=extracted_data,
        long_term_memory=memory,
        success=True
    )
```

---

## 🌳 DOM 处理流程

### serialize_dom() 详细伪代码

```python
def serialize_dom(enhanced_dom):
    """
    将 DOM 树序列化为索引映射
    实际调用: browser_use/dom/serializer/serializer.py
    """
    
    selector_map = {}
    index = 1
    
    # ============ 1. 遍历 DOM 树 ============
    def traverse(node):
        nonlocal index
        
        # 跳过不需要的元素
        if node.tag in ['script', 'style', 'head']:
            return
        
        # ============ 2. 检测可交互性 ============
        is_interactive = detect_interactive(node)
        # 实际调用: browser_use/dom/serializer/clickable_elements.py
        # 检查:
        # - 是否是按钮/链接/输入框
        # - 是否有点击事件监听器
        # - 是否有 role="button" 等属性
        
        if is_interactive:
            # ============ 3. 检查可见性 ============
            is_visible = check_visibility(node)
            # 检查:
            # - display != 'none'
            # - visibility != 'hidden'
            # - opacity > 0
            # - 在视口内
            
            if is_visible:
                # ============ 4. 检查绘制顺序 ============
                is_on_top = check_paint_order(node)
                # 实际调用: browser_use/dom/serializer/paint_order.py
                # 检查元素是否被其他元素遮挡
                
                if is_on_top:
                    # ============ 5. 添加到映射 ============
                    selector_map[index] = node
                    index += 1
        
        # 递归处理子节点
        for child in node.children:
            traverse(child)
    
    traverse(enhanced_dom.root)
    
    return selector_map
```

### detect_interactive() 详细伪代码

```python
def detect_interactive(node):
    """
    检测元素是否可交互
    实际调用: browser_use/dom/serializer/clickable_elements.py
    """
    
    # ============ 1. 检查标签名 ============
    if node.tag in ['a', 'button', 'input', 'select', 'textarea']:
        return True
    
    # ============ 2. 检查 role 属性 ============
    if node.attributes.get('role') in ['button', 'link', 'checkbox', 'radio']:
        return True
    
    # ============ 3. 检查事件监听器 ============
    if has_event_listener(node, ['click', 'mousedown', 'mouseup']):
        return True
    
    # ============ 4. 检查 cursor 样式 ============
    if node.computed_style.get('cursor') == 'pointer':
        return True
    
    # ============ 5. 检查 tabindex ============
    if node.attributes.get('tabindex') is not None:
        return True
    
    return False
```

### check_paint_order() 详细伪代码

```python
def check_paint_order(node):
    """
    检查元素是否被遮挡
    实际调用: browser_use/dom/serializer/paint_order.py
    """
    
    # 获取元素的边界框
    rect = node.bounding_box
    # {x: 100, y: 200, width: 150, height: 50}
    
    # 计算中心点
    center_x = rect.x + rect.width / 2
    center_y = rect.y + rect.height / 2
    
    # ============ 使用 CDP 获取该坐标的元素 ============
    element_at_point = await cdp.send('DOM.getNodeForLocation', {
        'x': center_x,
        'y': center_y
    })
    
    # ============ 检查是否是当前元素或其子元素 ============
    if element_at_point == node or is_descendant(element_at_point, node):
        return True  # 元素在最上层
    else:
        return False  # 元素被遮挡
```

---

## 🔄 完整示例流程

### 示例任务: "访问百度并搜索 Python 教程"

```python
# ============ 步骤 0: 初始化 ============
agent = Agent(
    task="访问百度并搜索 Python 教程",
    llm=ChatOpenAI(),
    browser=Browser()
)

await agent.run()

# ============ 步骤 1: 第一次循环 ============

# 1.1 获取浏览器状态
browser_state = await prepare_context()
# 结果:
# - url: "about:blank"
# - title: ""
# - dom_state: 空页面，没有可交互元素

# 1.2 询问 LLM
messages = [
    SystemMessage("你是浏览器自动化助手..."),
    UserMessage("""
        任务: 访问百度并搜索 Python 教程
        当前状态: 空白页面
        下一步应该做什么?
    """)
]
response = await llm.get_response(messages)
# LLM 响应:
# {
#     current_state: {
#         evaluation: "当前是空白页面",
#         next_goal: "导航到百度首页"
#     },
#     actions: [
#         {navigate: {url: "https://www.baidu.com"}}
#     ],
#     done: false
# }

# 1.3 执行动作
await execute_navigate("https://www.baidu.com")
# 浏览器导航到百度

# ============ 步骤 2: 第二次循环 ============

# 2.1 获取浏览器状态
browser_state = await prepare_context()
# 结果:
# - url: "https://www.baidu.com"
# - title: "百度一下，你就知道"
# - dom_state: 
#   [1] <input id="kw" placeholder="请输入关键词" />
#   [2] <button id="su">百度一下</button>
#   [3] <a href="/more">更多产品</a>
#   ...

# 2.2 询问 LLM
messages = [
    SystemMessage("你是浏览器自动化助手..."),
    # ... 历史消息 ...
    UserMessage("""
        任务: 访问百度并搜索 Python 教程
        当前状态: 百度首页
        可交互元素:
        [1] <input id="kw" placeholder="请输入关键词" />
        [2] <button id="su">百度一下</button>
        下一步应该做什么?
    """)
]
response = await llm.get_response(messages)
# LLM 响应:
# {
#     current_state: {
#         evaluation: "已到达百度首页，找到了搜索框",
#         next_goal: "在搜索框中输入 Python 教程"
#     },
#     actions: [
#         {input: {index: 1, text: "Python 教程"}}
#     ],
#     done: false
# }

# 2.3 执行动作
await execute_input(index=1, text="Python 教程")
# 在搜索框中输入文本

# ============ 步骤 3: 第三次循环 ============

# 3.1 获取浏览器状态
browser_state = await prepare_context()
# 结果:
# - url: "https://www.baidu.com"
# - title: "百度一下，你就知道"
# - dom_state:
#   [1] <input id="kw" value="Python 教程" />
#   [2] <button id="su">百度一下</button>
#   ...

# 3.2 询问 LLM
response = await llm.get_response(messages)
# LLM 响应:
# {
#     current_state: {
#         evaluation: "已输入搜索关键词",
#         next_goal: "点击搜索按钮"
#     },
#     actions: [
#         {click: {index: 2}}
#     ],
#     done: false
# }

# 3.3 执行动作
await execute_click(index=2)
# 点击搜索按钮
# 页面跳转到搜索结果页

# ============ 步骤 4: 第四次循环 ============

# 4.1 获取浏览器状态
browser_state = await prepare_context()
# 结果:
# - url: "https://www.baidu.com/s?wd=Python教程"
# - title: "Python教程_百度搜索"
# - dom_state: 搜索结果列表

# 4.2 询问 LLM
response = await llm.get_response(messages)
# LLM 响应:
# {
#     current_state: {
#         evaluation: "已成功搜索，显示了搜索结果",
#         next_goal: "任务完成"
#     },
#     actions: [
#         {done: {text: "已成功在百度搜索 Python 教程"}}
#     ],
#     done: true
# }

# 4.3 执行动作
await execute_done("已成功在百度搜索 Python 教程")

# ============ 任务完成 ============
print("✅ 任务完成!")
return history
```

---

## 📝 关键数据结构

### BrowserStateSummary

```python
class BrowserStateSummary:
    """浏览器状态摘要"""
    url: str                    # 当前 URL
    title: str                  # 页面标题
    dom_state: DOMState         # DOM 状态
    screenshot: bytes | None    # 截图
    tabs: list[TabInfo]         # 所有标签页
```

### DOMState

```python
class DOMState:
    """DOM 状态"""
    selector_map: dict[int, EnhancedDOMTreeNode]  # 索引 -> 元素
    dom_text: str                                  # 文本表示
    element_count: int                             # 元素数量
```

### AgentOutput

```python
class AgentOutput:
    """LLM 输出"""
    current_state: AgentBrain   # 当前思考
    actions: list[ActionModel]  # 动作列表
    done: bool                  # 是否完成
```

### AgentBrain

```python
class AgentBrain:
    """Agent 的思考过程"""
    evaluation: str    # 对当前状态的评估
    next_goal: str     # 下一步目标
    memory: str        # 需要记住的信息
```

### ActionResult

```python
class ActionResult:
    """动作执行结果"""
    extracted_content: str | None   # 提取的内容
    error: str | None               # 错误信息
    success: bool                   # 是否成功
    long_term_memory: str | None    # 长期记忆
```

---

## 🎯 总结

### 核心流程

```
1. 用户创建 Agent
   ↓
2. Agent.run() 启动
   ↓
3. 初始化浏览器
   ↓
4. 主循环开始
   ├─ 获取浏览器状态 (DOM + 截图)
   ├─ 询问 LLM 下一步做什么
   ├─ 执行 LLM 建议的动作
   ├─ 更新历史记录
   └─ 检查是否完成
   ↓
5. 任务完成或达到最大步数
   ↓
6. 清理资源，返回历史记录
```

### 关键组件交互

```
Agent (大脑)
  ├─→ Browser (执行器)
  │    ├─→ CDP Client (协议)
  │    └─→ Actor (操作)
  │
  ├─→ DOM Service (信息收集)
  │    ├─→ Serializer (序列化)
  │    └─→ Markdown Extractor (提取)
  │
  ├─→ LLM (决策)
  │    ├─→ Message Manager (消息)
  │    └─→ Prompt Builder (提示词)
  │
  └─→ Tools (工具箱)
       ├─→ 内置工具
       └─→ MCP 工具
```

### 性能关键点

1. **DOM 序列化**: 最耗时的操作，需要遍历整个 DOM 树
2. **LLM 调用**: 通常需要 2-10 秒
3. **页面等待**: 等待页面加载和渲染
4. **元素定位**: 查找和验证元素

### 优化建议

1. **减少 DOM 大小**: 使用 paint order filtering
2. **使用更快的 LLM**: ChatBrowserUse 或 Gemini Flash
3. **启用 flash_mode**: 跳过思考过程
4. **禁用视觉**: 如果不需要截图
