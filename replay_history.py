"""
通用的 Agent 历史记录回放脚本

功能：
1. 加载任意的 agent_history.json 文件
2. 支持变量检测和替换
3. 支持自定义 LLM 模型
4. 生成 AI 总结报告

使用方法：
    python replay_history.py                           # 默认回放 agent_history.json
    python replay_history.py custom_history.json       # 回放指定的历史文件
    python replay_history.py --with-substitution       # 启用变量替换
"""

import asyncio
import sys
from pathlib import Path
from browser_use import Agent, Browser, Tools
from browser_use.llm import ChatBrowserUse, ChatOpenAI
from dotenv import load_dotenv

# 导入自定义工具
from browser_use.tools.element_ui_tools import register_element_ui_tools
from browser_use.tools.excel_export_tools import register_excel_export_tools
from browser_use.tools.element_ui_select_tools import register_element_ui_select_tools

# 导入自定义变量检测器
from browser_use.tools.custom_variable_detector import (
    detect_custom_tool_variables_from_json,
    substitute_and_create_temp_file
)

load_dotenv()

# ============================================================================
# 配置区域 - 在这里修改配置参数
# ============================================================================

# 历史文件配置
DEFAULT_HISTORY_FILE = 'agent_history.json'  # 默认历史文件路径

# 是否启用变量替换
ENABLE_SUBSTITUTION = True  # True: 启用变量替换, False: 禁用

# LLM 配置（使用 test_vllm.py 中的配置）
LLM_CONFIG = {
    'model': 'Qwen/Qwen3-VL-32B-Instruct',  # 模型名称
    'base_url': 'http://10.180.34.4:22003/v1',  # API 地址
    'api_key': 'sk-sp-834112fb5d6b4e3cac74cc3c66bdb713',  # API 密钥
    'temperature': 0.7,  # 温度参数
    'max_retries': 2,  # 最大重试次数
}

# 浏览器配置（使用 test_vllm.py 中的配置）
BROWSER_CONFIG = {
    'headless': False,  # 是否无头模式
    'downloads_path': './downloads',  # 下载路径
}

# 回放配置
REPLAY_CONFIG = {
    'max_step_interval': 2,  # 步骤之间的最大间隔（秒）
    'delay_between_actions': 1.0,  # 动作之间的延迟（秒）
}

# 变量替换配置（当 ENABLE_SUBSTITUTION=True 时生效）
# 根据你的需求修改这里的变量替换规则
VARIABLE_SUBSTITUTION = {
    # 标准变量示例
    # 'username': 'new_admin',
    # 'password': 'new_password',
    
    # 自定义工具变量示例
    'start_date': '2026-03-01 00:00:00',
    'end_date': '2026-03-03 23:59:59',
    
    # 下拉框选项变量（根据 filter_label 区分）
    # 'dropdown_option_打包状态': '异常',  # 将"打包状态"下拉框的"异常"替换为"正常"
    'dropdown_option_复核结果': '已复核',  # 将"复核结果"下拉框的"未复核"替换为"已复核"
    'excel_filename': '回放.xlsx'
    
    # Excel 文件名
    # 'excel_filename': 'custom_export.xlsx',
}

async def replay_history(
    history_file: str,
    use_substitution: bool,
):
    """
    回放 Agent 历史记录
    
    参数:
        history_file: 历史记录文件路径
        use_substitution: 是否启用变量替换
    """
    history_path = Path(history_file)
    
    # 检查文件是否存在
    if not history_path.exists():
        print(f"❌ 错误：找不到历史文件 {history_file}")
        return
    
    print(f"📂 加载历史文件: {history_file}")
    print(f"📊 文件大小: {history_path.stat().st_size / 1024:.2f} KB")
    print()
    
    # 创建 LLM 实例（使用配置区域的设置）
    llm = ChatOpenAI(**LLM_CONFIG)
    print(f"🤖 使用模型: {LLM_CONFIG['model']}")
    print(f"🌐 API 地址: {LLM_CONFIG['base_url']}")
    print()
    
    # 创建自定义工具并注册
    tools = Tools()
    register_element_ui_tools(tools)
    register_excel_export_tools(tools)
    register_element_ui_select_tools(tools)
    
    # 创建 Agent 实例
    agent = Agent(task='', llm=llm, tools=tools)
    
    # 步骤 1: 检测变量
    print("=" * 60)
    print("🔍 步骤 1: 检测历史记录中的变量")
    print("=" * 60)
    
    # 先加载历史记录到 agent.history
    from browser_use.agent.views import AgentHistoryList, DetectedVariable
    import json
    
    # 方案：直接从 JSON 文件检测自定义工具变量，避免 Pydantic 模型转换问题
    with open(history_path, 'r', encoding='utf-8') as f:
        json_data = json.load(f)
    
    try:
        # 加载历史记录（用于标准变量检测和后续回放）
        agent.history = AgentHistoryList.load_from_file(history_path, agent.AgentOutput)
        
        # 检测标准变量（Browser-Use 内置）
        print("📊 检测标准变量（input, navigate 等）...")
        variables = agent.detect_variables()
        standard_var_count = len(variables)
        
    except Exception as e:
        print(f"⚠️  加载历史文件失败: {e}")
        print("� 将只检测自定义工具变量")
        variables = {}
        standard_var_count = 0
    
    # 检测自定义工具的变量（使用封装好的函数）
    print("🔧 检测自定义工具变量（Element UI, Excel 等）...")
    custom_variables = detect_custom_tool_variables_from_json(json_data)
    custom_var_count = len(custom_variables)
    
    # 合并变量
    variables.update(custom_variables)
    
    if variables:
        print(f"\n✅ 发现 {len(variables)} 个变量:")
        print(f"   • 标准变量: {standard_var_count} 个")
        print(f"   • 自定义工具变量: {custom_var_count} 个")
        print()
        
        for var_name, var_info in variables.items():
            format_info = f" (格式: {var_info.format})" if var_info.format else ""
            
            # 尝试获取来源信息
            source_info = ""
            if hasattr(var_info, 'source') and var_info.source:
                source_info = f" [来源: {var_info.source}]"
            
            print(f"  • {var_name}: \"{var_info.original_value}\"{format_info}{source_info}")
    else:
        print("ℹ️  未检测到变量")
    print()
    
    # 步骤 2: 准备变量替换（如果启用）
    if use_substitution and variables:
        print("=" * 60)
        print("🔄 步骤 2: 准备变量替换")
        print("=" * 60)
        
        # 使用配置区域定义的变量替换规则
        new_values = {}
        for var_name, var_info in variables.items():
            if var_name in VARIABLE_SUBSTITUTION:
                new_values[var_name] = VARIABLE_SUBSTITUTION[var_name]
        
        if new_values:
            print(f"✅ 将替换 {len(new_values)} 个变量:")
            for var_name, new_value in new_values.items():
                old_value = variables[var_name].original_value
                print(f"  • {var_name}: \"{old_value}\" → \"{new_value}\"")
            
            # 使用封装好的函数进行变量替换和临时文件创建
            temp_path, substitution_count = substitute_and_create_temp_file(
                json_data, custom_variables, new_values, verbose=True
            )
            
            # 重新加载修改后的历史记录
            agent.history = AgentHistoryList.load_from_file(temp_path, agent.AgentOutput)
            history_path = Path(temp_path)  # 更新路径为临时文件
            
        else:
            print("ℹ️  未配置变量替换规则")
            print("💡 提示: 在文件顶部的 VARIABLE_SUBSTITUTION 中配置替换规则")
        print()
    else:
        new_values = {}
    
    # 步骤 3: 回放历史记录
    print("=" * 60)
    print("▶️  步骤 3: 开始回放历史记录")
    print("=" * 60)
    print(f"⏱️  最大步骤间隔: {REPLAY_CONFIG['max_step_interval']} 秒")
    print(f"⏱️  动作间延迟: {REPLAY_CONFIG['delay_between_actions']} 秒")
    print()
    
    try:
        results = await agent.load_and_rerun(
            history_path,
            variables=None,  # 不使用 Browser-Use 的变量替换，我们已经手动替换了
            ai_step_llm=llm,  # 用于重新评估 extract 动作
            summary_llm=llm,  # 用于生成最终总结
            max_step_interval=REPLAY_CONFIG['max_step_interval'],
            delay_between_actions=REPLAY_CONFIG['delay_between_actions'],
        )
        
        # 步骤 4: 显示结果
        print()
        print("=" * 60)
        print("📊 步骤 4: 回放结果")
        print("=" * 60)
        
        if results:
            print(f"✅ 完成 {len(results)} 个步骤")
            
            # 显示 AI 生成的总结（最后一个结果）
            if results[-1].is_done:
                summary = results[-1]
                print()
                print("📝 AI 总结:")
                print(f"  内容: {summary.extracted_content}")
                print(f"  成功: {'✅ 是' if summary.success else '❌ 否'}")
        else:
            print("⚠️  未返回任何结果")
        
        print()
        print("=" * 60)
        print("✅ 回放完成！")
        print("=" * 60)
        
    except Exception as e:
        print()
        print("=" * 60)
        print(f"❌ 回放失败: {e}")
        print("=" * 60)
        import traceback
        traceback.print_exc()



async def main():
    """主函数：解析命令行参数并执行回放"""
    
    # 从配置区域读取默认值
    history_file = DEFAULT_HISTORY_FILE
    use_substitution = ENABLE_SUBSTITUTION
    
    # 解析命令行参数（命令行参数会覆盖配置文件的设置）
    args = sys.argv[1:]
    
    for arg in args:
        if arg == '--with-substitution':
            use_substitution = True
        elif arg == '--no-substitution':
            use_substitution = False
        elif arg == '--help' or arg == '-h':
            print(__doc__)
            print("\n命令行参数:")
            print("  <文件名>              指定历史文件（默认: agent_history.json）")
            print("  --with-substitution   启用变量替换")
            print("  --no-substitution     禁用变量替换")
            print("  --help, -h            显示帮助信息")
            print("\n💡 提示: 大部分配置可以直接在文件顶部的配置区域修改")
            return
        elif not arg.startswith('--'):
            history_file = arg
    
    # 显示配置
    print()
    print("🎬 Agent 历史记录回放工具")
    print("=" * 60)
    print(f"📁 历史文件: {history_file}")
    print(f"🔄 变量替换: {'启用' if use_substitution else '禁用'}")
    print()
    
    # 执行回放
    await replay_history(
        history_file=history_file,
        use_substitution=use_substitution,
    )


if __name__ == '__main__':
    asyncio.run(main())
