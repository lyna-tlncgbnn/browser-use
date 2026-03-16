"""
自定义工具变量检测器
用于检测自定义工具中的可变参数

功能：
- 检测自定义工具（如 Element UI 工具、Excel 导出工具）中的变量
- 支持配置化的检测规则
- 易于扩展新工具的变量检测

支持的工具：
- fill_element_ui_date_range: start_date, end_date
- select_element_ui_dropdown: option_text, filter_label
- export_table_to_excel_with_images: filename

扩展方法：
1. 在 TOOL_VARIABLE_RULES 中添加新工具的检测规则
2. 或使用 add_tool_variable_rule() 动态添加规则

作者: Browser-Use 社区
版本: 1.0.0
"""

from typing import Dict, List, Optional
from browser_use.agent.views import AgentHistoryList, DetectedVariable


# ============================================================================
# 工具变量检测规则配置
# ============================================================================

TOOL_VARIABLE_RULES = {
    # Element UI 日期范围选择工具
    'fill_element_ui_date_range': [
        {
            'param': 'start_date',      # 工具参数名
            'var_name': 'start_date',   # 变量名（用于替换）
            'format': 'datetime',       # 变量格式
            'description': '开始日期时间'
        },
        {
            'param': 'end_date',
            'var_name': 'end_date',
            'format': 'datetime',
            'description': '结束日期时间'
        },
    ],
    
    # Element UI 下拉框选择工具
    # 注意：filter_label 是固定的标签（用于定位下拉框），不应该作为变量
    # option_text 是要选择的选项值，应该作为变量
    'select_element_ui_dropdown': [
        {
            'param': 'option_text',
            'var_name': 'dropdown_option',  # 基础变量名，会根据 filter_label 动态调整
            'format': 'text',
            'description': '下拉框选项文本',
            'context_param': 'filter_label',  # 使用 filter_label 作为上下文来区分不同的选项
        },
    ],
    
    # Excel 导出工具
    'export_table_to_excel_with_images': [
        {
            'param': 'filename',
            'var_name': 'excel_filename',
            'format': 'filename',
            'description': 'Excel 文件名'
        },
    ],
}


# ============================================================================
# 核心检测函数
# ============================================================================

def detect_custom_tool_variables(history: AgentHistoryList) -> Dict[str, DetectedVariable]:
    """
    检测自定义工具中的变量（从 AgentHistoryList 对象）
    
    ⚠️ 注意：由于 Pydantic 模型转换问题，推荐使用 detect_custom_tool_variables_from_json()
    
    遍历历史记录中的所有步骤，根据配置的规则提取自定义工具的参数作为变量。
    
    Args:
        history: Agent 历史记录对象
        
    Returns:
        变量字典 {变量名: DetectedVariable 对象}
        
    Example:
        >>> from browser_use.agent.views import AgentHistoryList
        >>> history = AgentHistoryList.load_from_file('agent_history.json', AgentOutput)
        >>> custom_vars = detect_custom_tool_variables(history)
        >>> print(custom_vars)
        {
            'start_date': DetectedVariable(name='start_date', original_value='2026-03-02 00:00:00', ...),
            'end_date': DetectedVariable(name='end_date', original_value='2026-03-02 23:59:59', ...),
            'dropdown_option': DetectedVariable(name='dropdown_option', original_value='异常', ...),
        }
    """
    custom_vars = {}
    
    # 遍历历史记录中的每一步
    for step_index, step in enumerate(history.history):
        if not step.model_output or not step.model_output.action:
            continue
        
        # 遍历该步骤中的所有 action
        for action_index, action in enumerate(step.model_output.action):
            # 遍历所有配置的工具规则
            for tool_name, rules in TOOL_VARIABLE_RULES.items():
                if tool_name not in action:
                    continue
                
                params = action[tool_name]
                
                # 根据规则提取变量
                for rule in rules:
                    param_name = rule['param']
                    var_name = rule['var_name']
                    var_format = rule.get('format', 'text')
                    is_optional = rule.get('optional', False)
                    description = rule.get('description', '')
                    
                    # 检查参数是否存在
                    if param_name not in params:
                        continue
                    
                    value = params[param_name]
                    
                    # 跳过空值（如果是可选参数）
                    if is_optional and not value:
                        continue
                    
                    # 创建 DetectedVariable 对象
                    # 注意：DetectedVariable 类的构造函数可能因 Browser-Use 版本而异
                    # 这里使用最基本的参数
                    try:
                        var = DetectedVariable(
                            name=var_name,
                            original_value=str(value),
                            type='string',
                            format=var_format,
                        )
                        
                        # 尝试添加额外信息（如果 DetectedVariable 类支持）
                        if hasattr(var, 'source'):
                            var.source = tool_name
                        if hasattr(var, 'description'):
                            var.description = description
                        if hasattr(var, 'step_index'):
                            var.step_index = step_index
                        if hasattr(var, 'action_index'):
                            var.action_index = action_index
                        
                        custom_vars[var_name] = var
                        
                    except Exception as e:
                        # 如果创建 DetectedVariable 失败，打印警告但继续
                        print(f"⚠️  创建变量 {var_name} 失败: {e}")
                        continue
    
    return custom_vars


def detect_custom_tool_variables_from_json(json_data: dict) -> Dict[str, DetectedVariable]:
    """
    从 JSON 数据直接检测自定义工具变量
    
    这个函数避免了 Pydantic 模型转换问题，直接从原始 JSON 数据中提取变量。
    推荐在回放历史记录时使用此函数。
    
    Args:
        json_data: 历史记录的 JSON 数据（dict 格式）
        
    Returns:
        变量字典 {变量名: DetectedVariable 对象}
        
    Example:
        >>> import json
        >>> with open('agent_history.json', 'r', encoding='utf-8') as f:
        ...     json_data = json.load(f)
        >>> custom_vars = detect_custom_tool_variables_from_json(json_data)
        >>> print(custom_vars)
        {
            'start_date': DetectedVariable(name='start_date', original_value='2026-03-02 00:00:00', ...),
            'end_date': DetectedVariable(name='end_date', original_value='2026-03-02 23:59:59', ...),
            'dropdown_option_打包状态': DetectedVariable(name='dropdown_option_打包状态', original_value='异常', ...),
            'dropdown_option_复核结果': DetectedVariable(name='dropdown_option_复核结果', original_value='未复核', ...),
        }
    """
    custom_vars = {}
    
    # 用于跟踪已检测的值，避免重复
    detected_values = {}
    
    # 遍历历史记录中的每一步
    for step_index, step in enumerate(json_data.get('history', [])):
        if 'model_output' not in step:
            continue
        
        model_output = step['model_output']
        if not model_output or 'action' not in model_output:
            continue
        
        actions = model_output['action']
        if not actions:
            continue
        
        # 遍历该步骤中的所有 action
        for action_index, action in enumerate(actions):
            if not isinstance(action, dict):
                continue
            
            # 遍历所有配置的工具规则
            for tool_name, rules in TOOL_VARIABLE_RULES.items():
                if tool_name not in action:
                    continue
                
                params = action[tool_name]
                if not isinstance(params, dict):
                    continue
                
                # 根据规则提取变量
                for rule in rules:
                    param_name = rule['param']
                    base_var_name = rule['var_name']
                    var_format = rule.get('format', 'text')
                    is_optional = rule.get('optional', False)
                    description = rule.get('description', '')
                    context_param = rule.get('context_param')  # 上下文参数，用于区分变量
                    
                    # 检查参数是否存在
                    if param_name not in params:
                        continue
                    
                    value = params[param_name]
                    
                    # 跳过空值（如果是可选参数）
                    if is_optional and not value:
                        continue
                    
                    # 根据上下文参数创建更具体的变量名
                    if context_param and context_param in params:
                        context_value = params[context_param]
                        # 使用上下文值来区分变量（如：dropdown_option_打包状态）
                        var_name = f"{base_var_name}_{context_value}"
                    else:
                        var_name = base_var_name
                    
                    # 检查是否已经检测过这个变量名
                    if var_name in detected_values:
                        continue
                    
                    # 创建 DetectedVariable 对象
                    try:
                        var = DetectedVariable(
                            name=var_name,
                            original_value=str(value),
                            type='string',
                            format=var_format,
                        )
                        
                        custom_vars[var_name] = var
                        detected_values[var_name] = value
                        
                    except Exception as e:
                        # 如果创建 DetectedVariable 失败，打印警告但继续
                        print(f"⚠️  创建变量 {var_name} 失败: {e}")
                        continue
    
    return custom_vars


# ============================================================================
# 辅助函数
# ============================================================================

def add_tool_variable_rule(
    tool_name: str,
    param_name: str,
    var_name: str,
    var_format: str = 'text',
    optional: bool = False,
    description: str = ''
):
    """
    动态添加工具变量检测规则
    
    用于在运行时添加新工具的变量检测规则，无需修改源代码。
    
    Args:
        tool_name: 工具名称（action 中的键名）
        param_name: 工具参数名称
        var_name: 变量名称（用于替换时的标识）
        var_format: 变量格式（text/datetime/filename/password 等）
        optional: 是否为可选参数（可选参数为空时不会被检测）
        description: 变量描述
        
    Example:
        >>> add_tool_variable_rule(
        ...     tool_name='my_custom_tool',
        ...     param_name='user_input',
        ...     var_name='custom_input',
        ...     var_format='text',
        ...     description='用户自定义输入'
        ... )
        >>> # 之后调用 detect_custom_tool_variables() 时会自动检测这个工具
    """
    if tool_name not in TOOL_VARIABLE_RULES:
        TOOL_VARIABLE_RULES[tool_name] = []
    
    rule = {
        'param': param_name,
        'var_name': var_name,
        'format': var_format,
        'optional': optional,
    }
    
    if description:
        rule['description'] = description
    
    TOOL_VARIABLE_RULES[tool_name].append(rule)
    
    print(f"✅ 已添加工具变量检测规则: {tool_name}.{param_name} → {var_name}")


def get_tool_variable_rules(tool_name: Optional[str] = None) -> Dict:
    """
    获取工具变量检测规则
    
    Args:
        tool_name: 工具名称，如果为 None 则返回所有规则
        
    Returns:
        规则字典或规则列表
        
    Example:
        >>> # 获取所有规则
        >>> all_rules = get_tool_variable_rules()
        >>> 
        >>> # 获取特定工具的规则
        >>> date_rules = get_tool_variable_rules('fill_element_ui_date_range')
    """
    if tool_name is None:
        return TOOL_VARIABLE_RULES
    
    return TOOL_VARIABLE_RULES.get(tool_name, [])


def substitute_variables_in_json(
    json_data: dict, 
    variables: Dict[str, DetectedVariable], 
    substitution_rules: Dict[str, str]
) -> tuple[dict, int]:
    """
    在 JSON 数据中直接替换自定义工具的变量
    
    这个函数绕过 Browser-Use 的变量替换限制，直接在原始 JSON 数据中
    查找和替换自定义工具的参数值。
    
    Args:
        json_data: 历史记录的 JSON 数据
        variables: 检测到的变量字典 {变量名: DetectedVariable}
        substitution_rules: 替换规则 {变量名: 新值}
        
    Returns:
        tuple: (修改后的 JSON 数据, 替换次数)
        
    Example:
        >>> json_data = {...}  # 历史记录数据
        >>> variables = detect_custom_tool_variables_from_json(json_data)
        >>> rules = {'start_date': '2026-03-03 00:00:00', 'dropdown_option': '正常'}
        >>> modified_data, count = substitute_variables_in_json(json_data, variables, rules)
        >>> print(f"替换了 {count} 个变量")
    """
    import copy
    
    # 创建深拷贝，避免修改原始数据
    modified_data = copy.deepcopy(json_data)
    substitution_count = 0
    
    # 构建替换映射：{旧值: 新值}
    value_replacements = {}
    for var_name, new_value in substitution_rules.items():
        if var_name in variables:
            old_value = variables[var_name].original_value
            value_replacements[old_value] = new_value
    
    if not value_replacements:
        return modified_data, 0
    
    # 在 JSON 数据中执行替换
    for step_index, step in enumerate(modified_data.get('history', [])):
        if 'model_output' not in step:
            continue
        
        model_output = step['model_output']
        if not model_output or 'action' not in model_output:
            continue
        
        actions = model_output['action']
        if not actions:
            continue
        
        for action_index, action in enumerate(actions):
            if not isinstance(action, dict):
                continue
            
            # 替换自定义工具中的变量
            for tool_name in action.keys():
                if tool_name in TOOL_VARIABLE_RULES:  # 只处理已配置的自定义工具
                    params = action[tool_name]
                    if isinstance(params, dict):
                        for param_name, param_value in params.items():
                            # 检查是否需要替换
                            str_value = str(param_value)
                            if str_value in value_replacements:
                                params[param_name] = value_replacements[str_value]
                                substitution_count += 1
    
    return modified_data, substitution_count


def create_temp_history_file(json_data: dict) -> str:
    """
    创建包含修改后数据的临时历史文件
    
    Args:
        json_data: 修改后的 JSON 数据
        
    Returns:
        临时文件路径
        
    Example:
        >>> modified_data, _ = substitute_variables_in_json(...)
        >>> temp_path = create_temp_history_file(modified_data)
        >>> agent.history = AgentHistoryList.load_from_file(temp_path, agent.AgentOutput)
    """
    import tempfile
    import json
    
    # 创建临时文件
    temp_file = tempfile.NamedTemporaryFile(
        mode='w', 
        suffix='.json', 
        delete=False, 
        encoding='utf-8',
        prefix='browser_use_history_'
    )
    
    # 写入修改后的数据
    json.dump(json_data, temp_file, indent=2, ensure_ascii=False)
    temp_file.close()
    
    return temp_file.name


def substitute_and_create_temp_file(
    json_data: dict,
    variables: Dict[str, DetectedVariable],
    substitution_rules: Dict[str, str],
    verbose: bool = True
) -> tuple[str, int]:
    """
    一站式变量替换和临时文件创建
    
    结合变量替换和临时文件创建，提供完整的解决方案。
    
    Args:
        json_data: 原始 JSON 数据
        variables: 检测到的变量
        substitution_rules: 替换规则
        verbose: 是否打印详细信息
        
    Returns:
        tuple: (临时文件路径, 替换次数)
        
    Example:
        >>> json_data = json.load(open('agent_history.json'))
        >>> variables = detect_custom_tool_variables_from_json(json_data)
        >>> rules = {'start_date': '2026-03-03 00:00:00'}
        >>> temp_path, count = substitute_and_create_temp_file(json_data, variables, rules)
        >>> print(f"创建临时文件: {temp_path}，替换了 {count} 个变量")
    """
    # 执行变量替换
    modified_data, substitution_count = substitute_variables_in_json(
        json_data, variables, substitution_rules
    )
    
    if verbose and substitution_count > 0:
        print(f"🔧 在历史记录中执行变量替换...")
        
        # 显示替换详情
        for var_name, new_value in substitution_rules.items():
            if var_name in variables:
                old_value = variables[var_name].original_value
                print(f"     替换: {var_name} = \"{old_value}\" → \"{new_value}\"")
        
        print(f"✅ 完成 {substitution_count} 个变量替换")
    
    # 创建临时文件
    temp_path = create_temp_history_file(modified_data)
    
    if verbose:
        print(f"📝 使用临时文件: {temp_path}")
    
    return temp_path, substitution_count


def print_tool_variable_rules():
    """
    打印所有已配置的工具变量检测规则
    
    用于调试和查看当前支持的工具。
    """
    print("=" * 60)
    print("📋 自定义工具变量检测规则")
    print("=" * 60)
    
    if not TOOL_VARIABLE_RULES:
        print("ℹ️  未配置任何规则")
        return
    
    for tool_name, rules in TOOL_VARIABLE_RULES.items():
        print(f"\n🔧 工具: {tool_name}")
        print(f"   规则数: {len(rules)}")
        
        for i, rule in enumerate(rules, 1):
            param = rule['param']
            var_name = rule['var_name']
            var_format = rule.get('format', 'text')
            optional = rule.get('optional', False)
            desc = rule.get('description', '')
            
            optional_tag = " [可选]" if optional else ""
            desc_text = f" - {desc}" if desc else ""
            
            print(f"   {i}. {param} → {var_name} ({var_format}){optional_tag}{desc_text}")
    
    print("\n" + "=" * 60)


# ============================================================================
# 便捷导出
# ============================================================================

__all__ = [
    'detect_custom_tool_variables',
    'detect_custom_tool_variables_from_json',
    'substitute_variables_in_json',
    'create_temp_history_file',
    'substitute_and_create_temp_file',
    'add_tool_variable_rule',
    'get_tool_variable_rules',
    'print_tool_variable_rules',
    'TOOL_VARIABLE_RULES',
]
