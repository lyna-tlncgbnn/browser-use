import asyncio
from browser_use import Agent, Browser, ChatOpenAI, Tools
from browser_use.tools.element_ui_tools import register_element_ui_tools
from browser_use.tools.excel_export_tools import register_excel_export_tools
from browser_use.tools.element_ui_select_tools import register_element_ui_select_tools
from browser_use.tools.batch_download_images_tools import register_batch_download_images_tools
from dotenv import load_dotenv
from pathlib import Path

load_dotenv()

async def main():
    print("🚀 开始执行任务...")
    print()
    
    # vLLM 使用 OpenAI 兼容接口，简化参数避免兼容性问题
    llm = ChatOpenAI( 
        model='qwen3.5-plus',  #Qwen/Qwen3-VL-32B-Instruct   qwen3.5-plus/
        # model='Qwen/Qwen3-VL-8B-Instruct',  
        base_url='https://coding.dashscope.aliyuncs.com/v1',
        # base_url='http://10.180.34.4:8000/v1',
        api_key='sk-sp-834112fb5d6b4e3cac74cc3c66bdb713',
        temperature=0.3,  # 降低温度提高稳定性
        max_retries=2,
    )
    
    # 使用系统安装的 Chrome，但移除可能有问题的路径
    browser = Browser(
        headless=False,  # 显示浏览器窗口
        downloads_path='../downloads',  # 改为相对路径
    )
    
    # 创建工具实例并注册 Element UI 工具和 Excel 导出工具
    tools = Tools()
    register_element_ui_tools(tools)
    register_excel_export_tools(tools)
    register_element_ui_select_tools(tools)  # 注册下拉框选择工具
    register_batch_download_images_tools(tools)  # 图片下载工具，定制版

    
    # 检查工具注册情况
    print("🔧 检查已注册的工具:")
    for action_name in tools.registry.registry.actions.keys():
            print(f"  ✅ {action_name}")
    print()
    
    agent = Agent(
        task='''
你是一个网页自动化助手。请严格按照以下步骤完成任务，每一步都要确认成功后再进行下一步。

=== 任务目标 ===
从打包带检查系统批量下载指定日期范围和筛选条件的图片。

=== 详细步骤 ===

步骤1: 导航到网站
- 打开网址: http://vision.lg.china-yongfeng.com/bundling-detection/#/history
- 等待页面完全加载

步骤2: 登录系统
- 在用户名输入框输入: admin
- 在密码输入框输入: cisdi_mv@8888
- 点击"登录"按钮
- 等待登录成功，确认看到数据表格

步骤3: 设置日期范围（重要！）
- 必须使用工具: fill_element_ui_date_range
- 参数设置:
  * start_date: "2026-03-06 20:00:00"  （注意：月份和日期必须是两位数，如 03 不能写成 3）
  * end_date: "2026-03-06 23:59:59"    （注意：月份和日期必须是两位数，如 06 不能写成 6）
- 日期格式要求: YYYY-MM-DD HH:mm:ss（年-月-日 时:分:秒）
- 示例正确格式: 2026-03-04 00:00:00
- 示例错误格式: 2026-3-4 00:00:00（月份和日期缺少前导零）
- 等待表格数据刷新完成

步骤4: 筛选打捆状态（重要！）
- 必须使用工具: select_element_ui_dropdown
- 参数设置:
  * filter_label: "打捆状态"  （用于定位筛选图标）
  * option_text: "异常"       （要选择的选项文本）
- 这个工具会自动:
  * 找到"打捆状态"列的筛选图标
  * 点击打开下拉框
  * 选择"异常"选项
  * 自动关闭下拉框
- 等待表格数据刷新完成

步骤5: 批量下载图片（重要！）
- 必须使用工具: batch_download_table_images
- 参数设置:
  * output_subdir: "TT2"  
  * extract_zip: true  （是否解压缩包）
  * delete_zip_after_extract: True  （是否删除原压缩包）
  * download_delay: 3.0  （下载间隔时间）
- 这个工具会自动:
  * 遍历表格所有页面
  * 找到每行的"下载图片"按钮
  * 逐个点击下载
  * 自动重命名文件（序号_时间.zip）
  * 自动解压缩包到独立文件夹
  * 处理所有分页数据
- ⚠️ 重要：这个工具只需要调用一次！它会自动处理所有行的下载
- 等待工具返回成功消息，确认所有文件都已下载完成

步骤6: 完成任务
- 使用 done 工具报告任务完成
- 说明下载的文件数量和保存位置

=== 关键注意事项 ===

1. 日期格式严格要求:
   - 正确: 2026-03-04 00:00:00
   - 错误: 2026-3-4 00:00:00
   - 月份和日期必须是两位数（01-12, 01-31）

2. 必须使用指定的工具:
   - 填写日期: fill_element_ui_date_range
   - 选择下拉框选项: select_element_ui_dropdown
   - 批量下载图片: batch_download_table_images
   - 不要尝试手动点击或输入

3. 下载工具说明:
   - 会自动处理所有分页
   - 会自动等待下载完成
   - 会自动重命名和组织文件
   - 每个压缩包会解压到独立的文件夹

4. 如果某一步失败:
   - 查看错误信息
   - 检查参数格式是否正确
   - 重试该步骤

现在开始执行任务！
''',
        llm=llm,
        browser=browser,
        tools=tools,
        use_vision=True,
        max_history_items=6,
        max_failures=2
    )

    result = await agent.run()
    # history_file = Path('agent_history_v1.json')
    # agent.save_history(history_file)

if __name__ == '__main__':
    asyncio.run(main())