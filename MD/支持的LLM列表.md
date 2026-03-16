# Browser Use 支持的 LLM 列表

## 🌟 推荐选项

### 1. ChatBrowserUse（最推荐）
- ✅ 专为浏览器自动化优化
- ✅ 最快速度 + 最低成本
- ✅ 最高准确率
- 💰 $10 免费额度

```python
from browser_use import ChatBrowserUse

llm = ChatBrowserUse()
```

**配置 .env：**
```bash
BROWSER_USE_API_KEY=你的密钥
```
**获取密钥：** https://cloud.browser-use.com/new-api-key

---

### 2. Google Gemini（免费）
- ✅ 完全免费
- ✅ 性能优秀
- ✅ 支持视觉功能

```python
from browser_use import ChatGoogle

llm = ChatGoogle(model="gemini-flash-latest")
# 或使用其他模型：
# llm = ChatGoogle(model="gemini-2.0-flash-exp")
# llm = ChatGoogle(model="gemini-pro")
```

**配置 .env：**
```bash
GOOGLE_API_KEY=你的密钥
```
**获取密钥：** https://aistudio.google.com/app/apikey

---

## 💰 付费选项

### 3. OpenAI
```python
from browser_use import ChatOpenAI

llm = ChatOpenAI(model="gpt-4.1-mini")
# 或其他模型：
# llm = ChatOpenAI(model="gpt-4o")
# llm = ChatOpenAI(model="gpt-4-turbo")
```

**配置 .env：**
```bash
OPENAI_API_KEY=你的密钥
```

---

### 4. Anthropic Claude
```python
from browser_use import ChatAnthropic

llm = ChatAnthropic(model='claude-sonnet-4-0', temperature=0.0)
# 或其他模型：
# llm = ChatAnthropic(model='claude-3-5-sonnet-20241022')
# llm = ChatAnthropic(model='claude-opus-4-0')
```

**配置 .env：**
```bash
ANTHROPIC_API_KEY=你的密钥
```

---

### 5. DeepSeek（便宜）
- 💰 非常便宜的价格
- 🇨🇳 中国公司

```python
from browser_use import ChatDeepSeek

llm = ChatDeepSeek(
    base_url='https://api.deepseek.com/v1',
    model='deepseek-chat',
    api_key='你的密钥'
)
```

**配置 .env：**
```bash
DEEPSEEK_API_KEY=你的密钥
```
**获取密钥：** https://platform.deepseek.com/

---

### 6. Groq（快速）
- ⚡ 超快推理速度
- 💰 有免费额度

```python
from browser_use import ChatGroq

llm = ChatGroq(model='llama-3.3-70b-versatile')
# 或其他模型：
# llm = ChatGroq(model='llama-3.1-70b-versatile')
# llm = ChatGroq(model='mixtral-8x7b-32768')
```

**配置 .env：**
```bash
GROQ_API_KEY=你的密钥
```
**获取密钥：** https://console.groq.com/

---

## 🆓 本地/开源选项

### 7. Ollama（完全本地）
- ✅ 完全免费
- ✅ 数据隐私
- ⚠️ 需要本地运行

**安装步骤：**
1. 安装 Ollama：https://ollama.com/
2. 运行：`ollama serve`
3. 下载模型：`ollama pull llama3.1:8b`

```python
from browser_use import ChatOllama

llm = ChatOllama(model='llama3.1:8b')
# 或其他模型：
# llm = ChatOllama(model='llama3.2')
# llm = ChatOllama(model='qwen2.5')
# llm = ChatOllama(model='deepseek-r1:8b')
```

**无需配置 .env**

---

## 🌐 其他选项

### 8. OpenRouter（聚合平台）
- 访问多个模型
- 统一 API

```python
from browser_use import ChatOpenAI

llm = ChatOpenAI(
    model='deepcogito/cogito-v2.1-671b',  # 或其他模型
    base_url='https://openrouter.ai/api/v1',
    api_key='你的密钥'
)
```

**配置 .env：**
```bash
OPENROUTER_API_KEY=你的密钥
```
**获取密钥：** https://openrouter.ai/

---

### 9. 阿里云通义千问
```python
from browser_use import ChatOpenAI

llm = ChatOpenAI(
    model='qwen-vl-max',
    api_key='你的密钥',
    base_url='https://dashscope-intl.aliyuncs.com/compatible-mode/v1'
)
```

**配置 .env：**
```bash
ALIBABA_CLOUD=你的密钥
```
**获取密钥：** https://modelstudio.console.alibabacloud.com/

---

### 10. Azure OpenAI
```python
from browser_use import ChatAzureOpenAI

llm = ChatAzureOpenAI(
    model='gpt-4o',
    api_key='你的密钥',
    azure_endpoint='你的端点',
    api_version='2024-02-15-preview'
)
```

**配置 .env：**
```bash
AZURE_OPENAI_API_KEY=你的密钥
AZURE_OPENAI_ENDPOINT=你的端点
```

---

### 11. Moonshot（月之暗面）
```python
from browser_use import ChatOpenAI

llm = ChatOpenAI(
    model='moonshot-v1-8k',
    api_key='你的密钥',
    base_url='https://api.moonshot.cn/v1'
)
```

**配置 .env：**
```bash
MOONSHOT_API_KEY=你的密钥
```

---

### 12. Cerebras（超快）
```python
from browser_use import ChatOpenAI

llm = ChatOpenAI(
    model='llama3.1-8b',
    api_key='你的密钥',
    base_url='https://api.cerebras.ai/v1'
)
```

---

## 📊 选择建议

| 需求 | 推荐 LLM |
|------|---------|
| 最佳性能 | ChatBrowserUse |
| 完全免费 | Google Gemini 或 Ollama |
| 最便宜 | DeepSeek |
| 最快速度 | Groq 或 Cerebras |
| 数据隐私 | Ollama（本地） |
| 企业使用 | Azure OpenAI |
| 中文优化 | 通义千问、DeepSeek、Moonshot |

---

## 🔧 使用示例

创建一个测试文件 `test_llm.py`：

```python
import asyncio
from browser_use import Agent, Browser
from dotenv import load_dotenv

# 选择你的 LLM（取消注释其中一个）
# from browser_use import ChatBrowserUse; llm = ChatBrowserUse()
# from browser_use import ChatGoogle; llm = ChatGoogle(model="gemini-flash-latest")
# from browser_use import ChatOpenAI; llm = ChatOpenAI(model="gpt-4.1-mini")
# from browser_use import ChatAnthropic; llm = ChatAnthropic(model='claude-sonnet-4-0')
# from browser_use import ChatDeepSeek; llm = ChatDeepSeek(model='deepseek-chat')
# from browser_use import ChatOllama; llm = ChatOllama(model='llama3.1:8b')

load_dotenv()

async def main():
    browser = Browser.from_system_chrome()
    agent = Agent(
        task='访问 https://www.baidu.com',
        llm=llm,
        browser=browser,
    )
    await agent.run()

if __name__ == '__main__':
    asyncio.run(main())
```

---

## ❓ 常见问题

**Q: 哪个模型最适合中文任务？**
A: ChatBrowserUse、通义千问、DeepSeek、Moonshot 都对中文支持很好。

**Q: 我想完全离线使用，怎么办？**
A: 使用 Ollama，完全本地运行，无需网络。

**Q: 哪个最便宜？**
A: DeepSeek 价格最低，Gemini 和 Ollama 完全免费。

**Q: 我需要视觉功能吗？**
A: 大多数任务不需要。如果网页结构复杂，可以启用 `use_vision=True`。
