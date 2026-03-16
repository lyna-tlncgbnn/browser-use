# Browser-Use 界面使用指南

## 🎨 项目有哪些界面？

Browser-Use 提供了**三种使用方式**：

1. **TUI 终端界面** (Terminal User Interface) - 推荐 ⭐
2. **Web 界面** (Gradio) - 可选
3. **纯代码** (Python API) - 最灵活

---

## 1️⃣ TUI 终端界面（推荐）

### 什么是 TUI？

TUI 是一个在终端中运行的交互式界面，使用 [Textual](https://textual.textualize.io/) 框架构建。它提供了：

- 📝 任务输入框
- 📊 实时执行日志
- 🖼️ 浏览器状态显示
- ⌨️ 键盘快捷键
- 🎨 美观的终端 UI

### 启动 TUI

```bash
# 方法 1: 直接运行（推荐）
browser-use

# 方法 2: 使用 uvx（无需安装）
uvx browser-use

# 方法 3: 使用 Python 模块
python -m browser_use.cli
```

### TUI 界面预览

```
┌─────────────────────────────────────────────────────────────┐
│                    Browser Use - TUI                        │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  Task Input:                                                │
│  ┌───────────────────────────────────────────────────────┐ │
│  │ 访问 https://www.baidu.com 并搜索 "Python 教程"      │ │
│  └───────────────────────────────────────────────────────┘ │
│                                                             │
│  [Enter] Run Task  [Ctrl+C] Exit                           │
│                                                             │
├─────────────────────────────────────────────────────────────┤
│  Execution Log:                                             │
│  ┌───────────────────────────────────────────────────────┐ │
│  │ 🚀 Starting task...                                   │ │
│  │ 🌐 Navigating to https://www.baidu.com               │ │
│  │ ⚡ Executing action: input_text                       │ │
│  │ ✅ Task completed!                                    │ │
│  └───────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
```

### TUI 快捷键

| 快捷键 | 功能 |
|--------|------|
| `Enter` | 运行任务 |
| `Ctrl+C` | 退出 TUI |
| `↑` / `↓` | 浏览历史任务 |
| `Ctrl+L` | 清空日志 |

### TUI 配置选项

```bash
# 使用特定模型
browser-use --model gpt-4.1-mini

# 使用 headless 模式（不显示浏览器窗口）
browser-use --headless

# 使用远程浏览器
browser-use --cdp-url http://localhost:9222

# 使用代理
browser-use --proxy-server http://proxy:8080

# 单次任务模式（不启动 TUI）
browser-use --prompt "访问百度并搜索 Python"
```

### TUI 源代码位置

```
browser_use/cli.py
├── BrowserUseApp (Textual App 类)
├── textual_interface() (TUI 主函数)
└── main() (CLI 入口点)
```

---

## 2️⃣ Web 界面（Gradio）

### 什么是 Gradio？

Gradio 是一个 Python 库，可以快速创建 Web 界面。Browser-Use 提供了一个示例 Gradio 界面。

### 启动 Web 界面

```bash
# 1. 激活虚拟环境
.venv\Scripts\activate

# 2. 安装 Gradio（如果还没安装）
pip install gradio

# 3. 运行 Gradio 示例
python examples/ui/gradio_demo.py
```

### Web 界面预览

启动后会自动打开浏览器，显示类似这样的界面：

```
┌─────────────────────────────────────────────────────────┐
│         Browser Use Task Automation                     │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  OpenAI API Key: [sk-...                            ]  │
│                                                         │
│  Task Description:                                      │
│  ┌─────────────────────────────────────────────────┐  │
│  │ Find flights from New York to London           │  │
│  │ for next week                                   │  │
│  └─────────────────────────────────────────────────┘  │
│                                                         │
│  Model: [gpt-4.1-mini ▼]                               │
│                                                         │
│  ☐ Run Headless                                        │
│                                                         │
│  [Run Task]                                             │
│                                                         │
├─────────────────────────────────────────────────────────┤
│  Output:                                                │
│  ┌─────────────────────────────────────────────────┐  │
│  │ Task completed successfully!                    │  │
│  │ Found 5 flights...                              │  │
│  └─────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────┘
```

### 访问地址

```
本地: http://localhost:7860
公网: http://xxx.xxx.xxx.xxx:7860 (如果启用了 share=True)
```

### 自定义 Gradio 界面

你可以修改 `examples/ui/gradio_demo.py` 来自定义界面：

```python
import gradio as gr
from browser_use import Agent, ChatBrowserUse

async def run_task(task: str, api_key: str):
    # 你的自定义逻辑
    agent = Agent(task=task, llm=ChatBrowserUse())
    result = await agent.run()
    return str(result)

# 创建自定义界面
with gr.Blocks() as demo:
    gr.Markdown("# 我的自定义界面")
    
    task_input = gr.Textbox(label="任务描述")
    api_key_input = gr.Textbox(label="API Key", type="password")
    submit_btn = gr.Button("运行")
    output = gr.Textbox(label="结果")
    
    submit_btn.click(
        fn=lambda t, k: asyncio.run(run_task(t, k)),
        inputs=[task_input, api_key_input],
        outputs=output
    )

demo.launch()
```

### Gradio 高级功能

```python
# 1. 启用公网访问
demo.launch(share=True)

# 2. 自定义端口
demo.launch(server_port=8080)

# 3. 添加身份验证
demo.launch(auth=("username", "password"))

# 4. 添加文件上传
file_input = gr.File(label="上传文件")

# 5. 添加图片显示
image_output = gr.Image(label="截图")
```

---

## 3️⃣ 纯代码方式（Python API）

### 最灵活的方式

直接使用 Python API，完全自定义：

```python
import asyncio
from browser_use import Agent, Browser, ChatBrowserUse

async def main():
    # 创建浏览器
    browser = Browser(
        headless=False,
        window_size={'width': 1920, 'height': 1080}
    )
    
    # 创建 Agent
    agent = Agent(
        task='你的任务',
        llm=ChatBrowserUse(),
        browser=browser,
    )
    
    # 运行任务
    result = await agent.run()
    
    # 处理结果
    print(f"访问的网址: {result.urls()}")
    print(f"提取的内容: {result.final_result()}")
    print(f"执行步数: {result.number_of_steps()}")

if __name__ == '__main__':
    asyncio.run(main())
```

### 集成到你的项目

```python
# 1. Flask 集成
from flask import Flask, request, jsonify
from browser_use import Agent, ChatBrowserUse

app = Flask(__name__)

@app.route('/run-task', methods=['POST'])
async def run_task():
    task = request.json['task']
    agent = Agent(task=task, llm=ChatBrowserUse())
    result = await agent.run()
    return jsonify({'result': result.final_result()})

# 2. FastAPI 集成
from fastapi import FastAPI
from browser_use import Agent, ChatBrowserUse

app = FastAPI()

@app.post('/run-task')
async def run_task(task: str):
    agent = Agent(task=task, llm=ChatBrowserUse())
    result = await agent.run()
    return {'result': result.final_result()}

# 3. Django 集成
from django.http import JsonResponse
from browser_use import Agent, ChatBrowserUse
import asyncio

def run_task(request):
    task = request.POST.get('task')
    agent = Agent(task=task, llm=ChatBrowserUse())
    result = asyncio.run(agent.run())
    return JsonResponse({'result': result.final_result()})
```

---

## 📊 三种方式对比

| 特性 | TUI 终端界面 | Web 界面 (Gradio) | 纯代码 (API) |
|------|-------------|------------------|--------------|
| 易用性 | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐ |
| 美观度 | ⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐ |
| 灵活性 | ⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ |
| 远程访问 | ❌ | ✅ | ✅ |
| 多用户 | ❌ | ✅ | ✅ |
| 自定义 | ⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ |
| 学习成本 | 低 | 中 | 高 |
| 适用场景 | 个人使用 | 团队协作 | 系统集成 |

---

## 🎯 推荐使用场景

### 使用 TUI（终端界面）

✅ 适合：
- 个人开发和测试
- 快速验证任务
- 本地调试
- 命令行爱好者

❌ 不适合：
- 需要远程访问
- 多人协作
- 需要美观的界面

### 使用 Web 界面（Gradio）

✅ 适合：
- 团队协作
- 演示和展示
- 非技术人员使用
- 需要远程访问

❌ 不适合：
- 需要高度自定义
- 系统集成
- 自动化流程

### 使用纯代码（API）

✅ 适合：
- 系统集成
- 自动化流程
- 自定义界面
- 复杂业务逻辑

❌ 不适合：
- 快速原型
- 非程序员使用
- 简单任务

---

## 🚀 快速开始

### 1. 最简单：使用 TUI

```bash
# 一行命令启动
uvx browser-use
```

### 2. 想要 Web 界面：使用 Gradio

```bash
# 安装 Gradio
pip install gradio

# 运行示例
python examples/ui/gradio_demo.py
```

### 3. 需要集成：使用 API

```python
# 创建你的脚本
from browser_use import Agent, ChatBrowserUse
import asyncio

async def main():
    agent = Agent(task='你的任务', llm=ChatBrowserUse())
    result = await agent.run()
    print(result.final_result())

asyncio.run(main())
```

---

## 🎨 创建自己的界面

### 使用 Streamlit（推荐）

```python
import streamlit as st
from browser_use import Agent, ChatBrowserUse
import asyncio

st.title("Browser-Use Web 界面")

# 输入
task = st.text_area("任务描述", "访问百度并搜索 Python")
api_key = st.text_input("API Key", type="password")

# 运行按钮
if st.button("运行任务"):
    with st.spinner("执行中..."):
        agent = Agent(task=task, llm=ChatBrowserUse())
        result = asyncio.run(agent.run())
        
        # 显示结果
        st.success("任务完成！")
        st.write("访问的网址:", result.urls())
        st.write("提取的内容:", result.final_result())
```

运行：
```bash
pip install streamlit
streamlit run app.py
```

### 使用 Flask + HTML

```python
# app.py
from flask import Flask, render_template, request, jsonify
from browser_use import Agent, ChatBrowserUse
import asyncio

app = Flask(__name__)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/run', methods=['POST'])
def run_task():
    task = request.json['task']
    agent = Agent(task=task, llm=ChatBrowserUse())
    result = asyncio.run(agent.run())
    return jsonify({
        'urls': result.urls(),
        'content': result.final_result()
    })

if __name__ == '__main__':
    app.run(debug=True)
```

```html
<!-- templates/index.html -->
<!DOCTYPE html>
<html>
<head>
    <title>Browser-Use Web UI</title>
</head>
<body>
    <h1>Browser-Use 任务执行</h1>
    <textarea id="task" placeholder="输入任务描述"></textarea>
    <button onclick="runTask()">运行</button>
    <div id="result"></div>
    
    <script>
        async function runTask() {
            const task = document.getElementById('task').value;
            const response = await fetch('/run', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({task: task})
            });
            const result = await response.json();
            document.getElementById('result').innerHTML = 
                `<p>访问的网址: ${result.urls}</p>
                 <p>提取的内容: ${result.content}</p>`;
        }
    </script>
</body>
</html>
```

---

## 📚 相关资源

### TUI 相关
- [Textual 官方文档](https://textual.textualize.io/)
- [Rich 库文档](https://rich.readthedocs.io/)
- TUI 源代码: `browser_use/cli.py`

### Web 界面相关
- [Gradio 官方文档](https://www.gradio.app/)
- [Streamlit 官方文档](https://streamlit.io/)
- Gradio 示例: `examples/ui/gradio_demo.py`

### API 相关
- [Browser-Use 文档](https://docs.browser-use.com/)
- [快速运行指南](./快速运行指南.md)
- [项目架构详解](./Browser-Use项目架构详解.md)

---

## 💡 最佳实践

### 1. 开发阶段

使用 TUI 进行快速测试：
```bash
browser-use --prompt "测试任务"
```

### 2. 演示阶段

使用 Gradio 创建 Web 界面：
```python
demo.launch(share=True)  # 生成公网链接
```

### 3. 生产阶段

使用 API 集成到系统：
```python
# 集成到你的后端服务
from browser_use import Agent, ChatBrowserUse

async def process_task(task: str):
    agent = Agent(task=task, llm=ChatBrowserUse())
    return await agent.run()
```

---

## 🎉 总结

Browser-Use 提供了三种使用方式：

1. **TUI 终端界面** - 快速、简单、适合个人使用
2. **Web 界面** - 美观、易用、适合团队协作
3. **纯代码 API** - 灵活、强大、适合系统集成

选择最适合你的方式，开始自动化你的浏览器任务吧！🚀
