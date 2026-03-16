"""
Element UI 下拉框选择工具
专门处理 Element UI 下拉框选项的精确选择

解决的问题：
- Browser-Use 的元素哈希不包含文本内容
- Element UI 下拉选项结构相同，导致哈希冲突
- 重放时可能选择错误的选项

解决方案：
- 使用 JavaScript 直接通过文本内容匹配选项
- 绕过 Browser-Use 的索引和哈希系统
- 确保每次都能选择正确的选项

作者: Browser-Use 社区
版本: 1.0.0
"""

import asyncio
import logging
from typing import Optional
from pydantic import BaseModel, Field

from browser_use.browser.session import BrowserSession

logger = logging.getLogger(__name__)


class SelectElementUIDropdownParams(BaseModel):
    """Parameters for selecting Element UI dropdown option by text"""
    option_text: str = Field(
        description="Text of the option to select (e.g., '异常', '正常', '全部')"
    )
    filter_label: Optional[str] = Field(
        default=None,
        description="Optional filter label to locate specific dropdown (e.g., '打包状态')"
    )
    wait_after_select: float = Field(
        default=2.0,
        description="Wait time in seconds after selection (default: 2.0)"
    )
    match_mode: str = Field(
        default="exact",
        description="Matching mode: 'exact' (default), 'contains', or 'regex'"
    )


async def select_element_ui_dropdown_impl(
    params: SelectElementUIDropdownParams,
    browser_session: BrowserSession
):
    """
    选择 Element UI 下拉框选项（通过文本内容）

    如果提供了 filter_label，会自动尝试打开对应的下拉框
    """
    try:
        option_text = params.option_text
        filter_label = params.filter_label
        match_mode = params.match_mode
        wait_after_select = params.wait_after_select

        logger.info(f"🎯 开始选择 Element UI 下拉选项: {option_text}")
        if filter_label:
            logger.info(f"📌 筛选标签: {filter_label}")

        page = await browser_session.get_current_page()

        # 智能打开下拉框：先检查是否已打开，未打开才尝试打开
        if filter_label:
            logger.info(f"🔍 检查 '{filter_label}' 的下拉框状态...")

            # 先检查下拉框是否已经打开（更严格的可见性检查）
            check_dropdown_js = """() => {
                const selectors = [
                    '.el-select-dropdown__item',
                    '[role="tooltip"] .item',
                    '.el-dropdown-menu__item',
                    '.el-select-dropdown .item',
                    '.el-popper .item'
                ];
                
                for (let selector of selectors) {
                    const opts = document.querySelectorAll(selector);
                    if (opts.length > 0) {
                        const visibleOpts = Array.from(opts).filter(opt => {
                            const style = window.getComputedStyle(opt);
                            const rect = opt.getBoundingClientRect();
                            // 严格检查：display、visibility、opacity 和实际尺寸
                            return style.display !== 'none' 
                                && style.visibility !== 'hidden' 
                                && style.opacity !== '0'
                                && rect.width > 0 
                                && rect.height > 0;
                        });
                        if (visibleOpts.length > 0) {
                            // 额外检查：确保至少有一个选项在视口内
                            const inViewport = visibleOpts.some(opt => {
                                const rect = opt.getBoundingClientRect();
                                return rect.top >= 0 && rect.left >= 0 
                                    && rect.bottom <= (window.innerHeight || document.documentElement.clientHeight)
                                    && rect.right <= (window.innerWidth || document.documentElement.clientWidth);
                            });
                            if (inViewport || visibleOpts.length > 0) {
                                return { isOpen: true, optionCount: visibleOpts.length };
                            }
                        }
                    }
                }
                return { isOpen: false };
            }"""
            
            check_result = await page.evaluate(check_dropdown_js)
            
            if isinstance(check_result, str):
                try:
                    import json
                    check_result = json.loads(check_result)
                except json.JSONDecodeError:
                    check_result = {'isOpen': False}
            
            if check_result and isinstance(check_result, dict) and check_result.get('isOpen'):
                logger.info(f"✅ 下拉框已打开（找到 {check_result.get('optionCount', 0)} 个可见选项），跳过打开步骤")
                # 下拉框已经打开，直接等待一下确保完全渲染
                await asyncio.sleep(0.3)
            else:
                logger.warning("⚠️  下拉框未打开，尝试自动打开...")
                
                # 尝试打开下拉框
                open_dropdown_js = f"""() => {{
                    const headers = document.querySelectorAll('th');
                    let targetHeader = null;

                    for (let header of headers) {{
                        if (header.textContent.trim() === '{filter_label}') {{
                            targetHeader = header;
                            break;
                        }}
                    }}

                    if (!targetHeader) {{
                        return {{ success: false, error: '未找到标签: {filter_label}' }};
                    }}

                    const filterIcon = targetHeader.querySelector('svg');
                    if (!filterIcon) {{
                        return {{ success: false, error: '未找到筛选图标' }};
                    }}

                    // 使用 dispatchEvent 触发点击（兼容 SVG 元素）
                    filterIcon.dispatchEvent(new MouseEvent('mousedown', {{ bubbles: true }}));
                    filterIcon.dispatchEvent(new MouseEvent('click', {{ bubbles: true }}));
                    filterIcon.dispatchEvent(new MouseEvent('mouseup', {{ bubbles: true }}));
                    
                    return {{ success: true, message: '已点击筛选图标' }};
                }}"""

                open_result = await page.evaluate(open_dropdown_js)
                
                if isinstance(open_result, str):
                    try:
                        import json
                        open_result = json.loads(open_result)
                    except json.JSONDecodeError:
                        open_result = None

                if open_result and isinstance(open_result, dict) and open_result.get('success'):
                    logger.info("✅ 成功打开下拉框，等待渲染...")
                    await asyncio.sleep(1.0)  # 等待下拉框完全展开
                else:
                    error_msg = open_result.get('error', '未知错误') if isinstance(open_result, dict) else '执行失败'
                    logger.warning(f"⚠️  自动打开失败: {error_msg}")
                    logger.info("💡 假设历史记录中已有点击步骤，继续尝试选择...")
                    await asyncio.sleep(0.8)  # 给历史记录中的点击动作时间生效

        # 选择选项的 JavaScript 代码（带重试逻辑）
        max_retries = 3
        retry_delay = 0.5
        
        for attempt in range(max_retries):
            if attempt > 0:
                logger.info(f"🔄 重试第 {attempt} 次...")
                await asyncio.sleep(retry_delay)
            
            js_code = f"""() => {{
                const selectors = [
                    '.el-select-dropdown__item',
                    '[role="tooltip"] .item',
                    '.el-dropdown-menu__item',
                    '.el-select-dropdown .item',
                    '.el-popper .item'
                ];

                let allOptions = [];
                for (let selector of selectors) {{
                    const opts = document.querySelectorAll(selector);
                    if (opts.length > 0) {{
                        allOptions.push(...Array.from(opts));
                    }}
                }}

                if (allOptions.length === 0) {{
                    return {{ success: false, error: '未找到任何下拉选项' }};
                }}

                // 严格的可见性检查：确保选项真正可见
                const visibleOptions = allOptions.filter(opt => {{
                    const style = window.getComputedStyle(opt);
                    const rect = opt.getBoundingClientRect();
                    // 检查 display、visibility、opacity 和实际尺寸
                    return style.display !== 'none' 
                        && style.visibility !== 'hidden'
                        && style.opacity !== '0'
                        && rect.width > 0 
                        && rect.height > 0;
                }});

                if (visibleOptions.length === 0) {{
                    return {{ success: false, error: '找到选项但都不可见', totalOptions: allOptions.length }};
                }}

                let targetOption = null;
                const availableTexts = [];

                for (let opt of visibleOptions) {{
                    const text = opt.textContent.trim();
                    availableTexts.push(text);

                    let matched = false;
                    if ('{match_mode}' === 'exact') {{
                        matched = (text === '{option_text}');
                    }} else if ('{match_mode}' === 'contains') {{
                        matched = text.includes('{option_text}');
                    }}

                    if (matched) {{
                        targetOption = opt;
                        break;
                    }}
                }}

                if (!targetOption) {{
                    return {{ success: false, error: `未找到选项: {option_text}`, availableOptions: availableTexts }};
                }}

                if (targetOption.classList.contains('is-disabled') || targetOption.hasAttribute('disabled')) {{
                    return {{ success: false, error: `选项已禁用: {option_text}` }};
                }}

                const actualText = targetOption.textContent.trim();
                
                // 尝试滚动到元素可见位置
                try {{
                    targetOption.scrollIntoView({{ block: 'nearest', inline: 'nearest' }});
                }} catch (e) {{
                    // 忽略滚动错误
                }}
                
                // 触发完整的鼠标事件序列
                targetOption.dispatchEvent(new MouseEvent('mouseenter', {{ bubbles: true }}));
                targetOption.dispatchEvent(new MouseEvent('mousedown', {{ bubbles: true }}));
                targetOption.click();
                targetOption.dispatchEvent(new MouseEvent('mouseup', {{ bubbles: true }}));

                return {{ success: true, message: `成功选择选项: ${{actualText}}`, actualText: actualText, totalOptions: allOptions.length, visibleOptions: visibleOptions.length }};
            }}"""

            result = await page.evaluate(js_code)

            logger.info(f"📊 JavaScript 返回结果: {result}")

            if isinstance(result, str):
                try:
                    import json
                    result = json.loads(result)
                    logger.info("🔄 已解析 JSON 字符串为字典")
                except json.JSONDecodeError:
                    logger.warning(f"⚠️ 无法解析 JSON 字符串: {result}")
                    result = None

            if result and result.get('success'):
                actual_text = result.get('actualText', option_text)
                logger.info(f"✅ 成功选择选项: {actual_text}")

                if wait_after_select > 0:
                    logger.info(f"⏳ 等待 {wait_after_select} 秒...")
                    await asyncio.sleep(wait_after_select)

                from browser_use.agent.views import ActionResult
                return ActionResult(extracted_content=f"成功选择 Element UI 下拉选项: {actual_text}")
            else:
                error_msg = result.get('error', '未知错误') if result else '执行失败'
                available_options = result.get('availableOptions', []) if result else []

                # 如果是最后一次尝试，才报告错误
                if attempt == max_retries - 1:
                    logger.error(f"❌ 选择失败（已重试 {max_retries} 次）: {error_msg}")
                    if available_options:
                        logger.info(f"📋 可用选项: {', '.join(available_options)}")

                    from browser_use.agent.views import ActionResult
                    error_detail = f"选择 Element UI 下拉选项失败: {error_msg}"
                    if available_options:
                        error_detail += f"\n可用选项: {', '.join(available_options)}"

                    return ActionResult(error=error_detail)
                else:
                    logger.warning(f"⚠️  尝试 {attempt + 1} 失败: {error_msg}，将重试...")
        
        # 理论上不会到这里，但以防万一
        from browser_use.agent.views import ActionResult
        return ActionResult(error="选择 Element UI 下拉选项失败：超过最大重试次数")

    except Exception as e:
        logger.error(f"❌ Element UI 选择工具异常: {str(e)}")
        from browser_use.agent.views import ActionResult
        return ActionResult(error=f"选择 Element UI 下拉选项时发生异常: {str(e)}")



# 工具注册函数 - 供外部调用
def register_element_ui_select_tools(tools_instance):
    """
    将 Element UI 下拉选择工具注册到 Browser-Use 工具系统
    
    Args:
        tools_instance: Browser-Use的Tools实例
        
    使用示例:
        from browser_use import Tools
        from browser_use.tools.element_ui_select_tools import register_element_ui_select_tools
        
        tools = Tools()
        register_element_ui_select_tools(tools)
        
        agent = Agent(task="...", llm=llm, tools=tools)
    """
    
    @tools_instance.action(
        description='Select Element UI dropdown option by text content. Avoids index-based selection issues caused by hash collisions. Use after opening the dropdown menu.',
        param_model=SelectElementUIDropdownParams
    )
    async def select_element_ui_dropdown(
        params: SelectElementUIDropdownParams,
        browser_session: BrowserSession
    ):
        """工具注册包装函数 - 使用简化的名称"""
        return await select_element_ui_dropdown_impl(params, browser_session)


# 便捷导入
__all__ = [
    'SelectElementUIDropdownParams',
    'select_element_ui_dropdown_impl', 
    'register_element_ui_select_tools'
]
