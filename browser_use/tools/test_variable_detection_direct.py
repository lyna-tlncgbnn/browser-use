"""
直接从 JSON 文件检测自定义工具变量
绕过 Browser-Use 的验证机制
"""

import json
from pathlib import Path
from browser_use.tools.custom_variable_detector import TOOL_VARIABLE_RULES


def detect_variables_from_json(json_file: str):
    """直接从 JSON 文件检测变量"""
    
    print("=" * 70)
    print(f"🔍 直接检测 JSON 文件中的自定义工具变量")
    print("=" * 70)
    print()
    
    # 1. 加载 JSON 文件
    history_path = Path(json_file)
    
    if not history_path.exists():
        print(f"❌ 错误: 找不到文件 {json_file}")
        return
    
    print(f"📂 文件: {json_file}")
    print(f"📊 大小: {history_path.stat().st_size / 1024:.2f} KB")
    print()
    
    with open(history_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    # 2. 提取历史记录
    if 'history' not in data:
        print("❌ 错误: JSON 文件中没有 'history' 字段")
        return
    
    history = data['history']
    print(f"✅ 加载成功，共 {len(history)} 个步骤")
    print()
    
    # 3. 检测自定义工具变量
    print("=" * 70)
    print("🔧 开始检测自定义工具变量")
    print("=" * 70)
    print()
    
    detected_vars = {}
    
    for step_index, step in enumerate(history):
        if 'model_output' not in step:
            continue
        
        model_output = step['model_output']
        
        if 'action' not in model_output or not model_output['action']:
            continue
        
        actions = model_output['action']
        
        for action_index, action in enumerate(actions):
            if not isinstance(action, dict):
                continue
            
            # 检查每个配置的工具
            for tool_name, rules in TOOL_VARIABLE_RULES.items():
                if tool_name not in action:
                    continue
                
                params = action[tool_name]
                
                if not isinstance(params, dict):
                    continue
                
                print(f"📌 步骤 {step_index + 1}: 发现工具 '{tool_name}'")
                
                # 提取变量
                for rule in rules:
                    param_name = rule['param']
                    var_name = rule['var_name']
                    var_format = rule.get('format', 'text')
                    is_optional = rule.get('optional', False)
                    
                    if param_name in params:
                        value = params[param_name]
                        
                        # 跳过空值（如果是可选参数）
                        if is_optional and not value:
                            continue
                        
                        print(f"   ✅ {param_name} = \"{value}\" → 变量: {var_name}")
                        
                        detected_vars[var_name] = {
                            'name': var_name,
                            'value': value,
                            'format': var_format,
                            'source': tool_name,
                            'step': step_index + 1
                        }
    
    print()
    print("=" * 70)
    print("📊 检测结果")
    print("=" * 70)
    print()
    
    if detected_vars:
        print(f"✅ 检测到 {len(detected_vars)} 个自定义工具变量:")
        print()
        
        for var_name, var_info in detected_vars.items():
            print(f"📌 变量: {var_name}")
            print(f"   值: \"{var_info['value']}\"")
            print(f"   格式: {var_info['format']}")
            print(f"   来源: {var_info['source']}")
            print(f"   步骤: {var_info['step']}")
            print()
    else:
        print("ℹ️  未检测到自定义工具变量")
        print()
        print("💡 可能的原因:")
        print("   1. 历史记录中没有使用自定义工具")
        print("   2. 工具名称不匹配")
        print("   3. 参数名称不匹配")
    
    print("=" * 70)


if __name__ == '__main__':
    import sys
    
    json_file = sys.argv[1] if len(sys.argv) > 1 else 'agent_history.json'
    detect_variables_from_json(json_file)
