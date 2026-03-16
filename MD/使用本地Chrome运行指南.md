# 使用本地 Chrome 浏览器运行 Browser Use

## 快速开始

### 1. 获取 API Key（推荐使用 ChatBrowserUse）

访问 https://cloud.browser-use.com/new-api-key 获取免费的 $10 额度

然后在 `.env` 文件中设置：
```bash
BROWSER_USE_API_KEY=你的API密钥
```

### 2. 运行示例

#### 方式一：使用默认 Chrome 配置
```bash
.venv\Scripts\activate
python test_local_chrome.py
```

#### 方式二：选择特定的 Chrome 配置文件
```bash
.venv\Scripts\activate
python test_chrome_profiles.py
```

## 重要说明

### 使用本地 Chrome 的优势
✅ 保留你的登录状态（已登录的网站）
✅ 使用你的书签和扩展
✅ 使用你的浏览历史和 Cookie
✅ 无需下载额外的 Chromium

### 注意事项
⚠️ **运行前必须完全关闭 Chrome 浏览器**
   - 如果 Chrome 正在运行，程序会报错
   - 确保所有 Chrome 窗口都已关闭

⚠️ **Google 可能会阻止自动化访问**
   - 建议使用 DuckDuckGo 或百度等其他搜索引擎
   - 或者使用 Browser Use Cloud 的远程浏览器

## 其他 LLM 选项

如果你不想使用 ChatBrowserUse，可以使用其他模型：

### Google Gemini（免费）
```python
from browser_use import ChatGoogle

llm = ChatGoogle(model="gemini-flash-latest")
```
在 `.env` 中设置：
```bash
GOOGLE_API_KEY=你的Google API密钥
```
获取地址：https://aistudio.google.com/app/apikey

### OpenAI
```python
from browser_use import ChatOpenAI

llm = ChatOpenAI(model="gpt-4.1-mini")
```
在 `.env` 中设置：
```bash
OPENAI_API_KEY=你的OpenAI API密钥
```

### Anthropic Claude
```python
from browser_use import ChatAnthropic

llm = ChatAnthropic(model='claude-sonnet-4-0')
```
在 `.env` 中设置：
```bash
ANTHROPIC_API_KEY=你的Anthropic API密钥
```

## 浏览器配置选项

### 查看所有 Chrome 配置文件
```python
from browser_use import Browser

profiles = Browser.list_chrome_profiles()
for p in profiles:
    print(f"名称: {p['name']}, 目录: {p['directory']}")
```

### 使用特定配置文件
```python
# 使用默认配置
browser = Browser.from_system_chrome()

# 使用特定配置文件
browser = Browser.from_system_chrome(profile_directory='Profile 1')
```

### 手动指定 Chrome 路径（如果自动检测失败）
```python
browser = Browser(
    executable_path='C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe',
    user_data_dir='C:\\Users\\你的用户名\\AppData\\Local\\Google\\Chrome\\User Data',
    profile_directory='Default'
)
```

## 常见问题

### Q: 如何找到我的 Chrome 配置文件路径？
A: Windows 默认路径：
```
C:\Users\你的用户名\AppData\Local\Google\Chrome\User Data
```

### Q: 程序报错说 Chrome 正在运行？
A: 完全关闭所有 Chrome 窗口，包括后台进程。可以在任务管理器中结束所有 chrome.exe 进程。

### Q: 我想使用无头模式（不显示浏览器窗口）？
A: 
```python
browser = Browser.from_system_chrome(headless=True)
```

### Q: 如何保持浏览器打开以便调试？
A:
```python
browser = Browser.from_system_chrome(keep_alive=True)
```

## 下一步

查看更多示例：
- `examples/getting_started/` - 基础示例
- `examples/features/` - 高级功能
- `examples/use-cases/` - 实际应用场景
