import asyncio
from browser_use import Agent, Browser, ChatOpenAI, Tools
from browser_use.tools.element_ui_tools import register_element_ui_tools
from browser_use.tools.excel_export_tools import register_excel_export_tools
from browser_use.tools.element_ui_select_tools import register_element_ui_select_tools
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
    
    # 检查工具注册情况
    print("🔧 检查已注册的工具:")
    for action_name in tools.registry.registry.actions.keys():
            print(f"  ✅ {action_name}")
    print()
    
    agent = Agent(
        task=
''' 
        1.打开百度
        2.搜索重庆今天的天气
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