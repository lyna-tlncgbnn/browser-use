# Agent 工具完整列表

## 🎯 概述

Browser-Use 的 Agent 不仅仅是一个浏览器自动化工具，它是一个**功能完整的 AI 助手**，具备：

- 🌐 **浏览器操作** - 导航、点击、输入、滚动
- 📄 **内容提取** - 智能提取网页数据
- 💾 **文件操作** - 读写文件、生成 PDF/Excel
- 🔍 **页面搜索** - 零成本快速搜索
- 🎨 **JavaScript 执行** - 自定义脚本
- 📊 **数据处理** - 结构化输出

---

## 📚 工具分类

### 1️⃣ 浏览器导航工具

#### `search` - 搜索引擎
**功能**: 使用搜索引擎搜索内容

**参数**:
- `query` (str): 搜索关键词
- `engine` (str): 搜索引擎 (duckduckgo, google, bing)

**示例**:
```python
# Agent 会自动调用
task = "搜索 Python 教程"
# 内部调用: search(query="Python 教程", engine="duckduckgo")
```

**特点**:
- ✅ 支持 3 种搜索引擎
- ✅ 自动 URL 编码
- ✅ 可选择新标签页打开

---

#### `navigate` - 导航到 URL
**功能**: 访问指定网址

**参数**:
- `url` (str): 目标网址
- `new_tab` (bool): 是否在新标签页打开

**示例**:
```python
task = "访问 https://www.example.com"
# 内部调用: navigate(url="https://www.example.com", new_tab=False)
```

**特点**:
- ✅ 自动处理网络错误
- ✅ 支持新标签页
- ✅ 错误提示友好

---

#### `go_back` - 返回上一页
**功能**: 浏览器后退

**示例**:
```python
task = "返回上一页"
# 内部调用: go_back()
```

---

#### `wait` - 等待
**功能**: 等待指定秒数

**参数**:
- `seconds` (int): 等待秒数 (最大 30 秒)

**示例**:
```python
task = "等待 5 秒"
# 内部调用: wait(seconds=5)
```

---

### 2️⃣ 元素交互工具

#### `click` - 点击元素
**功能**: 点击页面元素

**参数**:
- `index` (int): 元素索引
- `coordinate_x` (int, 可选): X 坐标
- `coordinate_y` (int, 可选): Y 坐标

**示例**:
```python
task = "点击搜索按钮"
# 内部调用: click(index=5)
```

**特点**:
- ✅ 支持索引点击
- ✅ 支持坐标点击
- ✅ 自动高亮元素
- ✅ 检测新标签页

---

#### `input` - 输入文本
**功能**: 在输入框中输入文本

**参数**:
- `index` (int): 元素索引
- `text` (str): 输入内容

**示例**:
```python
task = "在搜索框输入 Python"
# 内部调用: input(index=3, text="Python")
```

**特点**:
- ✅ 自动清空输入框
- ✅ 支持自动完成字段
- ✅ 自动高亮元素

---

#### `upload_file` - 上传文件
**功能**: 上传文件到文件输入框

**参数**:
- `index` (int): 元素索引
- `file_path` (str): 文件路径

**示例**:
```python
task = "上传图片 photo.jpg"
# 内部调用: upload_file(index=2, file_path="photo.jpg")
```

---

#### `scroll` - 滚动页面
**功能**: 滚动页面或元素

**参数**:
- `down` (bool): 向下滚动 (True) 或向上 (False)
- `pages` (float): 滚动页数 (0.5-10.0)
- `index` (int, 可选): 元素索引

**示例**:
```python
task = "向下滚动 2 页"
# 内部调用: scroll(down=True, pages=2.0)
```

**特点**:
- ✅ 支持页面滚动
- ✅ 支持元素滚动（下拉菜单）
- ✅ 自动计算滚动距离

---

#### `send_keys` - 发送按键
**功能**: 发送特殊按键

**参数**:
- `keys` (str): 按键序列 (Enter, Tab, Escape, ArrowDown 等)

**示例**:
```python
task = "按 Enter 键"
# 内部调用: send_keys(keys="Enter")
```

**支持的按键**:
- Enter, Tab, Escape
- ArrowUp, ArrowDown, ArrowLeft, ArrowRight
- Backspace, Delete
- Home, End, PageUp, PageDown

---

#### `find_text` - 滚动到文本
**功能**: 滚动到包含指定文本的位置

**参数**:
- `text` (str): 要查找的文本

**示例**:
```python
task = "滚动到 '联系我们'"
# 内部调用: find_text(text="联系我们")
```

---

### 3️⃣ 内容提取工具

#### `extract` - 提取数据 ⭐
**功能**: 使用 LLM 从页面提取结构化数据

**参数**:
- `query` (str): 提取目标描述
- `extract_links` (bool): 是否提取链接
- `start_from_char` (int): 从哪个字符开始

**示例**:
```python
task = "提取前 5 个产品的名称和价格"
# 内部调用: extract(query="前 5 个产品的名称和价格", extract_links=False)
```

**特点**:
- ✅ 智能理解提取目标
- ✅ 支持结构化输出
- ✅ 可提取链接
- ✅ 支持分段提取（大页面）

**这就是为什么 Agent 能提取天气数据！**

---

#### `search_page` - 搜索页面文本 🚀
**功能**: 在页面中搜索文本（零 LLM 成本）

**参数**:
- `pattern` (str): 搜索模式
- `regex` (bool): 是否使用正则表达式
- `css_scope` (str, 可选): CSS 选择器范围

**示例**:
```python
task = "在页面中搜索 'Python'"
# 内部调用: search_page(pattern="Python", regex=False)
```

**特点**:
- ✅ 零 LLM 成本
- ✅ 即时返回结果
- ✅ 支持正则表达式
- ✅ 显示上下文

---

#### `find_elements` - 查找元素 🚀
**功能**: 使用 CSS 选择器查找元素（零 LLM 成本）

**参数**:
- `selector` (str): CSS 选择器
- `attributes` (list, 可选): 要提取的属性

**示例**:
```python
task = "查找所有链接"
# 内部调用: find_elements(selector="a", attributes=["href"])
```

**特点**:
- ✅ 零 LLM 成本
- ✅ 即时返回结果
- ✅ 支持复杂选择器
- ✅ 可提取属性

---

#### `read_long_content` - 智能读取长内容 ⭐
**功能**: 智能读取长文章或文件，自动定位相关内容

**参数**:
- `goal` (str): 阅读目标
- `context` (str): 上下文信息
- `source` (str): 来源 ("page" 或文件路径)

**示例**:
```python
task = "从当前页面找出作者的联系方式"
# 内部调用: read_long_content(
#     goal="找出作者的联系方式",
#     context="",
#     source="page"
# )
```

**特点**:
- ✅ 自动提取搜索关键词
- ✅ 智能定位相关段落
- ✅ 支持超长内容
- ✅ 支持 PDF 文件

---

### 4️⃣ 文件操作工具 💾

#### `write_file` - 写入文件 ⭐⭐⭐
**功能**: 写入内容到文件

**参数**:
- `file_name` (str): 文件名
- `content` (str): 文件内容
- `append` (bool): 是否追加模式
- `trailing_newline` (bool): 是否添加结尾换行
- `leading_newline` (bool): 是否添加开头换行

**支持的格式**:
- `.txt` - 文本文件
- `.md` - Markdown 文件
- `.json` - JSON 文件
- `.jsonl` - JSON Lines 文件
- `.csv` - CSV 文件 ⭐
- `.html` - HTML 文件
- `.xml` - XML 文件
- `.pdf` - PDF 文件（自动转换）
- `.docx` - Word 文档

**示例**:
```python
task = "将天气数据保存为 weather.csv"
# 内部调用: write_file(
#     file_name="weather.csv",
#     content="日期,温度,天气\n2024-01-01,15,晴\n..."
# )
```

**特点**:
- ✅ 支持多种格式
- ✅ 自动创建目录
- ✅ 文件名自动规范化
- ✅ Markdown 自动转 PDF

**这就是为什么 Agent 能保存 Excel！**

---

#### `read_file` - 读取文件
**功能**: 读取文件内容

**参数**:
- `file_name` (str): 文件名

**支持的格式**:
- 文本文件: txt, md, json, csv, jsonl
- 文档: pdf, docx
- 图片: jpg, png

**示例**:
```python
task = "读取 data.csv 文件"
# 内部调用: read_file(file_name="data.csv")
```

**特点**:
- ✅ 自动识别格式
- ✅ 支持图片读取
- ✅ 支持 PDF 解析

---

#### `replace_file` - 替换文件内容
**功能**: 替换文件中的特定文本

**参数**:
- `file_name` (str): 文件名
- `old_str` (str): 要替换的文本
- `new_str` (str): 新文本

**示例**:
```python
task = "将 todo.txt 中的 [ ] 改为 [x]"
# 内部调用: replace_file(
#     file_name="todo.txt",
#     old_str="[ ]",
#     new_str="[x]"
# )
```

---

### 5️⃣ 标签页管理工具

#### `switch` - 切换标签页
**功能**: 切换到指定标签页

**参数**:
- `tab_id` (str): 标签页 ID（最后 4 位）

**示例**:
```python
task = "切换到标签页 a1b2"
# 内部调用: switch(tab_id="a1b2")
```

---

#### `close` - 关闭标签页
**功能**: 关闭指定标签页

**参数**:
- `tab_id` (str): 标签页 ID（最后 4 位）

**示例**:
```python
task = "关闭标签页 a1b2"
# 内部调用: close(tab_id="a1b2")
```

---

### 6️⃣ 下拉菜单工具

#### `dropdown_options` - 获取下拉选项
**功能**: 获取下拉菜单的所有选项

**参数**:
- `index` (int): 元素索引

**示例**:
```python
task = "查看下拉菜单的选项"
# 内部调用: dropdown_options(index=5)
```

---

#### `select_dropdown` - 选择下拉选项
**功能**: 选择下拉菜单的选项

**参数**:
- `index` (int): 元素索引
- `text` (str): 选项文本

**示例**:
```python
task = "选择 '北京' 选项"
# 内部调用: select_dropdown(index=5, text="北京")
```

---

### 7️⃣ 截图和 PDF 工具

#### `screenshot` - 截图
**功能**: 截取当前页面

**参数**:
- `file_name` (str, 可选): 保存文件名

**示例**:
```python
task = "截图并保存为 page.png"
# 内部调用: screenshot(file_name="page.png")
```

**特点**:
- ✅ 可保存到文件
- ✅ 可包含在下一次观察中

---

#### `save_pdf` - 保存为 PDF
**功能**: 将当前页面保存为 PDF

**参数**:
- `file_name` (str, 可选): 保存文件名

**示例**:
```python
task = "将页面保存为 PDF"
# 内部调用: save_pdf(file_name="page.pdf")
```

**特点**:
- ✅ 包含完整页面内容
- ✅ 包含滚动外的内容

---

### 8️⃣ JavaScript 执行工具

#### `evaluate` - 执行 JavaScript ⚡
**功能**: 在页面中执行自定义 JavaScript

**参数**:
- `code` (str): JavaScript 代码

**示例**:
```python
task = "获取页面标题"
# 内部调用: evaluate(code="document.title")
```

**最佳实践**:
```javascript
// 使用 IIFE 和 try-catch
(function(){
    try {
        const el = document.querySelector('#id');
        return el ? el.value : 'not found';
    } catch(e) {
        return 'Error: ' + e.message;
    }
})()
```

**用途**:
- 🎨 自定义交互（hover, drag, zoom）
- 🔍 复杂选择器
- 📊 提取/过滤链接
- 🌳 分析页面结构
- 🎭 Shadow DOM 操作

**限制**:
- ✅ 只能使用浏览器 API (document, window, DOM)
- ❌ 不能使用 Node.js API (fs, require, process)

---

### 9️⃣ 任务完成工具

#### `done` - 完成任务 ✅
**功能**: 标记任务完成并返回结果

**参数**:
- `text` (str): 任务结果描述
- `success` (bool): 是否成功

**示例**:
```python
task = "搜索天气并保存"
# 任务完成后自动调用: done(
#     text="已将天气数据保存到 weather.csv",
#     success=True
# )
```

**特点**:
- ✅ 自动列出生成的文件
- ✅ 支持结构化输出
- ✅ 标记任务状态

---

## 🎯 实际案例分析

### 案例：搜索最近 15 天天气并保存为 Excel

你的任务：
```python
task = "搜索最近15天的天气，并保存为excel"
```

**Agent 的执行流程**:

1. **搜索天气**
   ```python
   search(query="最近15天天气", engine="google")
   ```

2. **点击天气网站**
   ```python
   click(index=3)  # 点击搜索结果
   ```

3. **提取天气数据** ⭐
   ```python
   extract(
       query="提取最近15天的日期、温度、天气状况",
       extract_links=False
   )
   ```
   
   返回结构化数据：
   ```
   日期: 2024-01-01, 温度: 15°C, 天气: 晴
   日期: 2024-01-02, 温度: 12°C, 天气: 多云
   ...
   ```

4. **保存为 CSV（Excel 格式）** ⭐
   ```python
   write_file(
       file_name="weather.csv",
       content="日期,温度,天气\n2024-01-01,15,晴\n2024-01-02,12,多云\n..."
   )
   ```

5. **完成任务**
   ```python
   done(
       text="已将最近15天的天气数据保存到 weather.csv",
       success=True
   )
   ```

**关键工具**:
- `extract` - 智能提取网页数据
- `write_file` - 保存为 CSV（Excel 可打开）

---

## 📊 工具能力总结

### 浏览器操作
| 工具 | 功能 | 成本 |
|------|------|------|
| search | 搜索引擎搜索 | 低 |
| navigate | 访问网址 | 低 |
| click | 点击元素 | 低 |
| input | 输入文本 | 低 |
| scroll | 滚动页面 | 低 |
| send_keys | 发送按键 | 低 |

### 数据提取
| 工具 | 功能 | 成本 |
|------|------|------|
| extract | LLM 智能提取 | 高 ⭐ |
| search_page | 文本搜索 | 零 🚀 |
| find_elements | CSS 选择器 | 零 🚀 |
| read_long_content | 智能读取长内容 | 中 |

### 文件操作
| 工具 | 功能 | 支持格式 |
|------|------|---------|
| write_file | 写入文件 | txt, md, json, csv, pdf, docx ⭐ |
| read_file | 读取文件 | txt, md, json, csv, pdf, docx, jpg, png |
| replace_file | 替换内容 | 所有文本格式 |

### 高级功能
| 工具 | 功能 | 用途 |
|------|------|------|
| evaluate | 执行 JavaScript | 自定义交互 ⚡ |
| screenshot | 截图 | 保存页面 |
| save_pdf | 保存 PDF | 完整页面 |

---

## 💡 为什么 Agent 这么强大？

### 1. 智能组合工具

Agent 不是简单地执行单个工具，而是**智能组合多个工具**：

```
任务: "搜索天气并保存"
↓
工具链: search → click → extract → write_file → done
```

### 2. 上下文理解

Agent 理解任务的**完整上下文**：

- "保存为 Excel" → 使用 CSV 格式（Excel 可打开）
- "最近 15 天" → 提取 15 条数据
- "天气" → 搜索天气网站

### 3. 自动错误处理

遇到问题时自动重试或调整策略：

- 页面加载失败 → 刷新重试
- 元素找不到 → 滚动页面
- 数据不完整 → 切换网站

### 4. 结构化输出

自动将非结构化数据转换为结构化格式：

```
网页文本 → extract → 结构化数据 → write_file → CSV/Excel
```

---

## 🎓 使用建议

### 1. 充分利用 `extract` 工具

这是最强大的工具，可以提取任何网页数据：

```python
task = "提取前 10 个产品的名称、价格、评分"
# Agent 会自动使用 extract 工具
```

### 2. 使用 `write_file` 保存数据

支持多种格式，CSV 可以用 Excel 打开：

```python
task = "将数据保存为 data.csv"
# Agent 会自动格式化为 CSV
```

### 3. 组合使用工具

让 Agent 自动组合工具完成复杂任务：

```python
task = "搜索 Python 教程，提取前 5 个链接，保存为 links.txt"
# Agent 会自动: search → extract → write_file
```

### 4. 使用 `search_page` 和 `find_elements` 节省成本

这两个工具零 LLM 成本，适合简单搜索：

```python
task = "在页面中搜索 'Python'"
# Agent 会使用 search_page（零成本）而不是 extract（高成本）
```

---

## 📚 相关文档

- [快速运行指南.md](./快速运行指南.md) - 如何运行项目
- [Browser-Use项目架构详解.md](./Browser-Use项目架构详解.md) - 项目架构
- [Browser-Use执行流程伪代码详解.md](./Browser-Use执行流程伪代码详解.md) - 执行流程

---

## 🎉 总结

Browser-Use 的 Agent 拥有 **20+ 个工具**，涵盖：

1. **浏览器操作** - 完整的浏览器控制
2. **数据提取** - 智能提取网页数据 ⭐
3. **文件操作** - 读写多种格式文件 ⭐
4. **高级功能** - JavaScript 执行、截图、PDF

**关键能力**:
- ✅ 智能组合工具
- ✅ 上下文理解
- ✅ 自动错误处理
- ✅ 结构化输出

这就是为什么 Agent 能够：
- 搜索天气并保存为 Excel
- 提取产品信息并生成报告
- 自动填写表单并提交
- 批量下载文件并整理

**Agent 不仅仅是浏览器自动化，它是一个完整的 AI 助手！** 🚀
