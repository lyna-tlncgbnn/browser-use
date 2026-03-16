"""
Element UI 专用工具集合
专门处理 Element UI 组件的复杂交互，提供确定性的操作方法

这些工具解决了AI模型在处理复杂前端组件时的常见问题：
- 日期选择器的循环点击问题
- Vue.js响应式系统的事件触发
- 复杂表单组件的状态管理

作者: Browser-Use 社区
版本: 1.0.0
"""

import asyncio
import logging
from typing import Optional
from pydantic import BaseModel, Field

from browser_use.browser.session import BrowserSession

logger = logging.getLogger(__name__)


class FillElementUIDateRangeParams(BaseModel):
    """Parameters for filling Element UI date range picker"""
    start_date: str = Field(
        description="Start date in STRICT format YYYY-MM-DD HH:mm:ss. Month and day MUST be 2 digits with leading zero. Example: '2026-03-04 00:00:00' (NOT '2026-3-4')"
    )
    end_date: str = Field(
        description="End date in STRICT format YYYY-MM-DD HH:mm:ss. Month and day MUST be 2 digits with leading zero. Example: '2026-03-06 23:59:59' (NOT '2026-3-6')"
    )


async def fill_element_ui_date_range_impl(
    params: FillElementUIDateRangeParams,
    browser_session: BrowserSession
):
    """
    填写 Element UI 日期时间范围选择器
    
    专门处理 Element UI 的 DateTimePicker 组件（el-date-editor--datetimerange）
    通过直接操作DOM和触发Vue.js事件来避免AI模型在复杂日历界面上的循环问题
    
    技术实现：
    1. 查找 .el-range-input 输入框（Element UI的标准类名）
    2. 清空现有值并设置新值
    3. 触发必要的DOM事件：input、change、keydown(Enter)
    4. 关闭可能打开的日历面板
    
    Args:
        params: 包含开始和结束日期的参数对象
        browser_session: Browser-Use自动注入的浏览器会话对象
        
    Returns:
        ActionResult: 包含操作结果的标准返回对象
        
    Raises:
        无直接异常，所有错误都封装在ActionResult中
        
    示例:
        # 在Agent任务中使用
        fill_element_ui_date_range:
          start_date: "2026-03-01 00:00:00"
          end_date: "2026-03-02 23:59:59"
    """
    try:
        start_date = params.start_date
        end_date = params.end_date
        
        logger.info(f"📅 开始填写Element UI日期范围: {start_date} 至 {end_date}")
        
        # 构建JavaScript代码 - 使用箭头函数格式（Browser-Use要求）
        js_code = f"""() => {{
            // 查找Element UI日期范围输入框
            const inputs = document.querySelectorAll('.el-range-input');
            console.log('找到Element UI输入框数量:', inputs.length);
            
            if (inputs.length >= 2) {{
                const startInput = inputs[0];  // 开始日期输入框
                const endInput = inputs[1];    // 结束日期输入框
                
                // 清空现有值，避免格式冲突
                startInput.value = '';
                endInput.value = '';
                
                // === 填写开始日期 ===
                startInput.focus();  // 聚焦到输入框
                startInput.value = '{start_date}';
                
                // 触发Vue.js响应式更新事件
                startInput.dispatchEvent(new Event('input', {{ bubbles: true }}));
                startInput.dispatchEvent(new Event('change', {{ bubbles: true }}));
                
                // 模拟用户按回车确认输入
                startInput.dispatchEvent(new KeyboardEvent('keydown', {{ 
                    key: 'Enter', 
                    code: 'Enter', 
                    bubbles: true 
                }}));
                
                // === 填写结束日期 ===
                endInput.focus();  // 聚焦到输入框
                endInput.value = '{end_date}';
                
                // 触发Vue.js响应式更新事件
                endInput.dispatchEvent(new Event('input', {{ bubbles: true }}));
                endInput.dispatchEvent(new Event('change', {{ bubbles: true }}));
                
                // 模拟用户按回车确认输入
                endInput.dispatchEvent(new KeyboardEvent('keydown', {{ 
                    key: 'Enter', 
                    code: 'Enter', 
                    bubbles: true 
                }}));
                
                // 关闭可能打开的日历面板（避免界面遮挡）
                const panels = document.querySelectorAll('.el-picker-panel');
                panels.forEach(panel => {{
                    if (panel.style) {{
                        panel.style.display = 'none';
                    }}
                }});
                
                console.log('Element UI日期填写完成');
                return '成功填写日期范围: {start_date} 至 {end_date}';
            }} else {{
                console.error('未找到Element UI日期输入框');
                return '错误: 未找到Element UI日期输入框 (.el-range-input)';
            }}
        }}"""
        
        # 通过Browser-Use的浏览器会话执行JavaScript
        page = await browser_session.get_current_page()
        result = await page.evaluate(js_code)
        
        # 处理执行结果
        if result and '成功' in str(result):
            logger.info("✅ Element UI日期填写成功")
            # 动态导入避免循环依赖 - 使用正确的导入路径
            from browser_use.agent.views import ActionResult
            return ActionResult(
                extracted_content=f"成功设置Element UI日期范围：{start_date} 至 {end_date}"
                # 注意：不设置success参数，保持默认的None值
                # Browser-Use规则：success=True只能在is_done=True时使用
            )
        else:
            error_msg = str(result) if result else "未知错误"
            logger.error(f"❌ Element UI日期填写失败: {error_msg}")
            from browser_use.agent.views import ActionResult
            return ActionResult(
                error=f"填写Element UI日期失败: {error_msg}"
                # 注意：失败时也不设置success=False，保持默认None
            )
        
    except Exception as e:
        logger.error(f"❌ Element UI工具异常: {str(e)}")
        from browser_use.agent.views import ActionResult
        return ActionResult(
            error=f"填写Element UI表单时发生异常: {str(e)}"
        )


# 工具注册函数 - 供外部调用
def register_element_ui_tools(tools_instance):
    """
    将Element UI工具注册到Browser-Use工具系统
    
    Args:
        tools_instance: Browser-Use的Tools实例
        
    使用示例:
        from browser_use import Tools
        from browser_use.tools.element_ui_tools import register_element_ui_tools
        
        tools = Tools()
        register_element_ui_tools(tools)
        
        agent = Agent(task="...", llm=llm, tools=tools)
    """
    
    @tools_instance.action(
        description='Fill Element UI date range picker with STRICT format YYYY-MM-DD HH:mm:ss. CRITICAL: Month and day MUST be 2 digits (use 01-09, not 1-9). Example: 2026-03-04 00:00:00 (CORRECT), 2026-3-4 00:00:00 (WRONG). Avoids complex calendar interactions by directly setting values.',
        param_model=FillElementUIDateRangeParams
    )
    async def fill_element_ui_date_range(
        params: FillElementUIDateRangeParams,
        browser_session: BrowserSession
    ):
        """工具注册包装函数 - 使用简化的名称"""
        return await fill_element_ui_date_range_impl(params, browser_session)


# 便捷导入
__all__ = [
    'FillElementUIDateRangeParams',
    'fill_element_ui_date_range_impl', 
    'register_element_ui_tools'
]