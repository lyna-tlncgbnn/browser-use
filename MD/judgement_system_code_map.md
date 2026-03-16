# Browser-Use Judgement 系统代码分布图

## 📁 核心文件分布

### 1. **数据结构定义** - `browser_use/agent/views.py`

```python
# 行号: 287-305
class JudgementResult(BaseModel):
    """LLM judgement of agent trace"""
    reasoning: str | None          # 评判推理过程
    verdict: bool                  # 成功/失败判定
    failure_reason: str | None     # 失败原因
    impossible_task: bool          # 任务是否不可能完成
    reached_captcha: bool          # 是否遇到验证码

# 行号: 307-315
class ActionResult(BaseModel):
    """Result of executing an action"""
    is_done: bool | None = False
    success: bool | None = None
    judgement: JudgementResult | None = None  # 👈 评判结果附加在这里

# 行号: 73-75 (AgentSettings)
class AgentSettings(BaseModel):
    use_judge: bool = True                    # 是否启用评判
    ground_truth: str | None = None           # 标准答案

# 行号: 753-775 (AgentHistoryList 方法)
class AgentHistoryList(BaseModel):
    def judgement(self) -> dict | None:       # 获取评判结果
    def is_judged(self) -> bool:              # 是否已评判
    def is_successful(self) -> bool | None:   # 根据评判判断是否成功
```

---

### 2. **评判消息构建** - `browser_use/agent/judge.py`

```python
# 行号: 20-31
def _encode_image(image_path: str) -> str | None:
    """将截图编码为 base64"""

# 行号: 33-40
def _truncate_text(text: str, max_length: int, from_beginning: bool = False) -> str:
    """截断文本到最大长度（40000字符）"""

# 行号: 43-217 ⭐ 核心函数
def construct_judge_messages(
    task: str,                      # 原始任务
    final_result: str,              # 最终结果
    agent_steps: list[str],         # 执行步骤
    screenshot_paths: list[str],    # 截图路径
    max_images: int = 10,           # 最多包含10张截图
    ground_truth: str | None = None,# 标准答案
    use_vision: bool | Literal['auto'] = True,
) -> list[BaseMessage]:
    """
    构建评判消息，包含：
    1. 系统提示词（详细的评判标准）
    2. 用户消息（任务、轨迹、结果、截图）
    """
```

**关键评判标准（在系统提示词中）：**
- Ground Truth 验证（最高优先级）
- 任务完成度（最重要）
- 输出质量
- 工具使用效果
- Agent 推理质量
- 浏览器处理能力

---

### 3. **评判执行逻辑** - `browser_use/agent/service.py`

#### 3.1 Agent 初始化（行号: 181-420）

```python
class Agent:
    def __init__(
        self,
        task: str,
        llm: BaseChatModel,
        use_judge: bool = True,           # 👈 是否启用评判
        ground_truth: str | None = None,  # 👈 标准答案
        judge_llm: BaseChatModel | None = None,  # 👈 评判用的 LLM
        ...
    ):
        # 行号: 249-250
        if judge_llm is None:
            judge_llm = llm  # 默认使用相同的 LLM
        
        # 行号: 367-368
        self.llm = llm
        self.judge_llm = judge_llm
        
        # 行号: 404-406
        self.settings = AgentSettings(
            use_judge=use_judge,
            ground_truth=ground_truth,
            ...
        )
        
        # 行号: 418-420
        self.token_cost_service.register_llm(llm)
        self.token_cost_service.register_llm(page_extraction_llm)
        self.token_cost_service.register_llm(judge_llm)  # 注册评判 LLM
```

#### 3.2 评判执行（行号: 1569-1602）⭐ 核心方法

```python
@observe(ignore_input=True, ignore_output=False)
async def _judge_trace(self) -> JudgementResult | None:
    """执行评判"""
    # 1. 收集数据
    task = self.task
    final_result = self.history.final_result() or ''
    agent_steps = self.history.agent_steps()
    screenshot_paths = [p for p in self.history.screenshot_paths() if p is not None]
    
    # 2. 构建评判消息
    input_messages = construct_judge_messages(
        task=task,
        final_result=final_result,
        agent_steps=agent_steps,
        screenshot_paths=screenshot_paths,
        max_images=10,
        ground_truth=self.settings.ground_truth,
        use_vision=self.settings.use_vision,
    )
    
    # 3. 调用 LLM 进行评判
    kwargs: dict = {'output_format': JudgementResult}
    
    # 特殊处理：ChatBrowserUse 支持 request_type
    if self.judge_llm.provider == 'browser-use':
        kwargs['request_type'] = 'judge'
    
    try:
        response = await self.judge_llm.ainvoke(input_messages, **kwargs)
        judgement: JudgementResult = response.completion
        return judgement
    except Exception as e:
        self.logger.error(f'Judge trace failed: {e}')
        return None
```

#### 3.3 评判日志输出（行号: 1603-1643）

```python
async def _judge_and_log(self) -> None:
    """执行评判并记录日志"""
    # 1. 执行评判
    judgement = await self._judge_trace()
    
    # 2. 将评判结果附加到最后一个 ActionResult
    if self.history.history[-1].result[-1].is_done:
        last_result = self.history.history[-1].result[-1]
        last_result.judgement = judgement  # 👈 附加评判结果
        
        # 3. 获取 Agent 自报的成功状态
        self_reported_success = last_result.success
        
        # 4. 记录日志
        if judgement:
            # 如果都成功，不记录日志
            if self_reported_success is True and judgement.verdict is True:
                return
            
            judge_log = '\n'
            # 如果 Agent 说成功但评判失败，显示警告
            if self_reported_success is True and judgement.verdict is False:
                judge_log += '⚠️  Agent reported success but judge thinks task failed\n'
            
            # 显示评判结果
            verdict_text = '✅ PASS' if judgement.verdict else '❌ FAIL'
            judge_log += f'⚖️  Judge Verdict: {verdict_text}\n'
            
            if judgement.failure_reason:
                judge_log += f'   Failure Reason: {judgement.failure_reason}\n'
            
            if judgement.reached_captcha:
                judge_log += '   🤖 Captcha Detected: ...\n'
                judge_log += '   👉 Use Browser Use Cloud for stealth...\n'
            
            judge_log += f'   {judgement.reasoning}\n'
            self.logger.info(judge_log)
```

#### 3.4 调用时机（两个位置）

**位置 1：take_step 方法（行号: 2248-2254）**
```python
async def take_step(self, step_info: AgentStepInfo | None = None) -> tuple[bool, bool]:
    ...
    if self.history.is_done():
        await self.log_completion()
        
        # 👈 任务完成后执行评判
        if self.settings.use_judge:
            await self._judge_and_log()
        
        if self.register_done_callback:
            await self.register_done_callback(self.history)
        return True, True
```

**位置 2：step 方法（行号: 2449-2455）**
```python
async def step(self, step_info: AgentStepInfo | None = None) -> bool:
    ...
    if self.history.is_done():
        await self.log_completion()
        
        # 👈 任务完成后执行评判
        if self.settings.use_judge:
            await self._judge_and_log()
        
        if self.register_done_callback:
            await self.register_done_callback(self.history)
        return True
```

#### 3.5 Telemetry 集成（行号: 2170-2230）

```python
async def _send_telemetry(self, max_steps: int, agent_run_error: str | None = None) -> None:
    """发送遥测数据"""
    ...
    # 1. 提取评判数据
    judgement_data = self.history.judgement()  # 👈 从 history 获取
    judge_verdict = judgement_data.get('verdict') if judgement_data else None
    judge_reasoning = judgement_data.get('reasoning') if judgement_data else None
    judge_failure_reason = judgement_data.get('failure_reason') if judgement_data else None
    judge_reached_captcha = judgement_data.get('reached_captcha') if judgement_data else None
    judge_impossible_task = judgement_data.get('impossible_task') if judgement_data else None
    
    # 2. 发送遥测事件
    self.telemetry.capture(
        AgentTelemetryEvent(
            task=self.task,
            model=self.llm.model,
            ...
            success=self.history.is_successful(),  # Agent 自报成功
            # 👇 评判相关字段
            judge_verdict=judge_verdict,
            judge_reasoning=judge_reasoning,
            judge_failure_reason=judge_failure_reason,
            judge_reached_captcha=judge_reached_captcha,
            judge_impossible_task=judge_impossible_task,
        )
    )
```

---

### 4. **Telemetry 数据结构** - `browser_use/telemetry/views.py`

```python
# 行号: 25-57
@dataclass
class AgentTelemetryEvent(BaseTelemetryEvent):
    # ... 其他字段 ...
    success: bool | None                    # Agent 自报成功
    
    # 👇 评判相关字段（行号: 52-56）
    judge_verdict: bool | None = None       # 评判结果
    judge_reasoning: str | None = None      # 评判推理
    judge_failure_reason: str | None = None # 失败原因
    judge_reached_captcha: bool | None = None  # 是否遇到验证码
    judge_impossible_task: bool | None = None  # 是否不可能完成
```

---

### 5. **使用示例** - `examples/features/judge_trace.py`

```python
# 完整示例
from browser_use import Agent
from browser_use.llm.browser_use.chat import ChatBrowserUse

task = "计算 Eliud Kipchoge 以马拉松配速跑到月球需要多少小时..."

async def main():
    llm = ChatBrowserUse(model='bu-2-0')
    agent = Agent(
        task=task,
        llm=llm,
        use_judge=True,           # 👈 启用评判
        judge_llm=llm,            # 👈 评判用的 LLM
        ground_truth='16',        # 👈 标准答案（实际是17，故意错误以演示）
    )
    history = await agent.run()
    
    # 获取评判结果
    if history.is_judged():
        judgement = history.judgement()
        print(f'Agent history judgement: {judgement}')
```

---

### 6. **测试代码** - `tests/ci/evaluate_tasks.py`

```python
# 行号: 82-84
judge_llm = ChatGoogle(model='gemini-flash-lite-latest')

# 行号: 173
response = await judge_llm.ainvoke(
    [UserMessage(content=judge_prompt)], 
    output_format=JudgeResponse
)
```

---

## 🔄 完整调用链路

```
1. 用户创建 Agent
   ├─ 设置 use_judge=True
   ├─ 设置 ground_truth（可选）
   └─ 设置 judge_llm（可选，默认使用主 LLM）

2. Agent.run() 执行任务
   └─ 循环执行 step() 或 take_step()

3. 任务完成（is_done=True）
   ├─ log_completion()
   └─ _judge_and_log()  👈 评判入口
       ├─ _judge_trace()  👈 执行评判
       │   ├─ 收集数据（task, final_result, agent_steps, screenshots）
       │   ├─ construct_judge_messages()  👈 构建评判消息
       │   │   ├─ _encode_image() - 编码截图
       │   │   ├─ _truncate_text() - 截断文本
       │   │   └─ 构建系统提示词 + 用户消息
       │   └─ judge_llm.ainvoke() - LLM 评判
       │       └─ 返回 JudgementResult
       │
       └─ 记录日志
           ├─ 附加 judgement 到 last_result
           ├─ 比较 self_reported_success vs judge_verdict
           └─ 输出彩色日志

4. 发送遥测数据
   └─ _send_telemetry()
       ├─ history.judgement() - 提取评判数据
       └─ telemetry.capture(AgentTelemetryEvent)
           └─ 包含 judge_verdict, judge_reasoning 等字段

5. 用户获取结果
   ├─ history.is_judged() - 检查是否已评判
   ├─ history.judgement() - 获取评判结果
   └─ history.is_successful() - 根据评判判断成功
```

---

## 📊 数据流向图

```
Task + Ground Truth
        ↓
    Agent.run()
        ↓
   执行步骤 (steps)
        ↓
   收集数据:
   - task
   - final_result
   - agent_steps
   - screenshots
        ↓
construct_judge_messages()
   - 编码截图
   - 截断文本
   - 构建提示词
        ↓
   judge_llm.ainvoke()
        ↓
  JudgementResult
   - reasoning
   - verdict
   - failure_reason
   - impossible_task
   - reached_captcha
        ↓
   附加到 ActionResult.judgement
        ↓
   ┌─────────┬─────────┐
   ↓         ↓         ↓
日志输出  Telemetry  用户访问
           数据      (history API)
```

---

## 🎯 关键要点

1. **评判时机**：任务完成（`is_done=True`）后立即执行
2. **数据存储**：评判结果存储在最后一个 `ActionResult.judgement` 中
3. **双重判断**：
   - `ActionResult.success` - Agent 自报成功
   - `JudgementResult.verdict` - LLM 评判结果
4. **Ground Truth 优先级最高**：如果提供了标准答案，必须满足才能通过
5. **视觉评判**：自动包含最后 10 张截图供 LLM 分析
6. **遥测集成**：评判结果会被发送到遥测系统用于分析

---

## 📝 学习建议

按以下顺序阅读代码：

1. ✅ `browser_use/agent/views.py` - 理解数据结构
2. ✅ `browser_use/agent/judge.py` - 理解评判消息构建
3. ✅ `browser_use/agent/service.py` (行号 1569-1643) - 理解评判执行
4. ✅ `browser_use/agent/service.py` (行号 2248-2254, 2449-2455) - 理解调用时机
5. ✅ `examples/features/judge_trace.py` - 实践使用
6. ✅ `browser_use/agent/service.py` (行号 2170-2230) - 理解遥测集成
