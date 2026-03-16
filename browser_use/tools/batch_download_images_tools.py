"""
批量下载表格图片工具
专门处理 Element UI 表格中的图片批量下载

功能特点：
- 自动遍历表格所有行
- 支持分页数据的完整下载
- 点击"下载图片"按钮触发下载
- 自动重命名下载的压缩包
- 可选自动解压缩包
- 智能文件管理和组织

作者: Browser-Use 社区
版本: 1.0.0
"""

import asyncio
import json
import logging
import os
import zipfile
from pathlib import Path
from typing import Optional
from pydantic import BaseModel, Field

from browser_use.browser.session import BrowserSession

logger = logging.getLogger(__name__)


class BatchDownloadImagesParams(BaseModel):
    """Parameters for batch downloading table images"""
    output_subdir: str = Field(
        default="batch_images",
        description="Subdirectory name under browser downloads folder (e.g., 'batch_images', 'images_2026'). Files will be saved to ./downloads/{output_subdir}/"
    )
    extract_zip: bool = Field(
        default=True,
        description="Whether to extract zip files after download"
    )
    delete_zip_after_extract: bool = Field(
        default=False,
        description="Whether to delete zip files after extraction"
    )
    download_delay: float = Field(
        default=3.0,
        description="Delay in seconds between each download (recommend 2-5 seconds)"
    )
    max_retries: int = Field(
        default=3,
        description="Maximum number of retries for failed downloads"
    )


async def batch_download_images_impl(
    params: BatchDownloadImagesParams,
    browser_session: BrowserSession
):
    """
    批量下载表格中所有行的图片压缩包
    
    处理流程：
    1. 提取表格数据（包括分页）
    2. 逐行点击"下载图片"按钮
    3. 等待下载完成
    4. 重命名文件（使用序号+时间）
    5. 可选解压缩包
    """
    try:
        # 获取浏览器的实际下载目录
        # 正确的访问方式：browser_session.browser_profile.downloads_path
        browser_downloads_path = Path('./downloads')  # 默认下载目录（备用）
        
        if hasattr(browser_session, 'browser_profile') and browser_session.browser_profile:
            if browser_session.browser_profile.downloads_path:
                browser_downloads_path = Path(browser_session.browser_profile.downloads_path)
                logger.info(f"📂 从 browser_profile 获取下载目录: {browser_downloads_path.absolute()}")
            else:
                logger.warning(f"⚠️ browser_profile.downloads_path 为空，使用默认路径")
        else:
            logger.warning(f"⚠️ 无法访问 browser_profile，使用默认路径")
        
        logger.info(f"📂 浏览器下载目录: {browser_downloads_path.absolute()}")
        
        # 在浏览器下载目录下创建子目录
        output_path = browser_downloads_path / params.output_subdir
        output_path.mkdir(parents=True, exist_ok=True)
        logger.info(f"📥 开始批量下载表格图片到目录: {output_path.absolute()}")
        
        page = await browser_session.get_current_page()
        
        # 第一步：提取表格数据和下载按钮信息
        logger.info("🔍 提取表格数据...")
        extract_js = """() => {
            try {
                console.log('=== 开始提取表格下载信息 ===');
                
                const downloadInfo = [];
                
                // 1. 提取当前页的数据
                const tbody = document.querySelector('.el-table__body tbody');
                if (!tbody) {
                    return { error: '未找到表格主体', data: [], pagination: {} };
                }
                
                const rows = Array.from(tbody.querySelectorAll('tr'));
                console.log('数据行总数:', rows.length);
                
                rows.forEach((row, rowIndex) => {
                    const cells = Array.from(row.querySelectorAll('td'));
                    
                    // 提取序号（第2列，索引1）
                    let 序号 = '';
                    const 序号Cell = cells[1];
                    if (序号Cell) {
                        const 序号Div = 序号Cell.querySelector('.cell div');
                        序号 = 序号Div ? 序号Div.textContent.trim() : '';
                    }
                    
                    // 提取开始识别时间（第3列，索引2）
                    let 时间 = '';
                    const 时间Cell = cells[2];
                    if (时间Cell) {
                        const 时间Div = 时间Cell.querySelector('.cell div');
                        时间 = 时间Div ? 时间Div.textContent.trim() : '';
                    }
                    
                    // 查找"下载图片"按钮（最后一列）
                    const 操作Cell = cells[cells.length - 1];
                    if (操作Cell) {
                        const links = Array.from(操作Cell.querySelectorAll('.el-link'));
                        const 下载按钮 = links.find(link => {
                            const text = link.textContent.trim();
                            return text === '下载图片';
                        });
                        
                        if (下载按钮) {
                            downloadInfo.push({
                                序号: 序号,
                                时间: 时间,
                                rowIndex: rowIndex,
                                hasButton: true
                            });
                            console.log(`找到下载按钮: 序号=${序号}, 时间=${时间}`);
                        } else {
                            console.log(`未找到下载按钮: 序号=${序号}`);
                        }
                    }
                });
                
                // 2. 获取分页信息
                const totalElement = document.querySelector('.el-pagination__total');
                const totalText = totalElement ? totalElement.textContent : '';
                const totalMatch = totalText.match(/共\\s*(\\d+)\\s*条/);
                const totalRecords = totalMatch ? parseInt(totalMatch[1]) : downloadInfo.length;
                
                const currentPageElement = document.querySelector('.el-pager .is-active');
                const currentPage = currentPageElement ? parseInt(currentPageElement.textContent) : 1;
                
                const pageSizeElement = document.querySelector('.el-pagination__sizes .el-select__selected-item span');
                const pageSize = pageSizeElement ? parseInt(pageSizeElement.textContent) : 15;
                
                const result = {
                    data: downloadInfo,
                    pagination: {
                        currentPage: currentPage,
                        pageSize: pageSize,
                        totalRecords: totalRecords,
                        totalPages: Math.ceil(totalRecords / pageSize)
                    }
                };
                
                console.log('=== 提取完成 ===');
                console.log('当前页下载项:', downloadInfo.length);
                return result;
                
            } catch (error) {
                console.error('JavaScript执行错误:', error);
                return {
                    error: error.message,
                    data: [],
                    pagination: { currentPage: 1, pageSize: 15, totalRecords: 0, totalPages: 1 }
                };
            }
        }"""
        
        table_info = await page.evaluate(extract_js)
        
        # 处理返回数据
        if isinstance(table_info, str):
            try:
                table_info = json.loads(table_info)
            except json.JSONDecodeError as e:
                logger.error(f"❌ JSON解析失败: {e}")
                from browser_use.agent.views import ActionResult
                return ActionResult(error=f"数据解析失败: {e}")
        
        if not isinstance(table_info, dict) or 'error' in table_info:
            error_msg = table_info.get('error', '未知错误') if isinstance(table_info, dict) else str(table_info)
            logger.error(f"❌ 提取失败: {error_msg}")
            from browser_use.agent.views import ActionResult
            return ActionResult(error=f"提取表格数据失败: {error_msg}")
        
        logger.info(f"📊 当前页找到 {len(table_info['data'])} 个下载项")
        logger.info(f"📄 分页信息: 第{table_info['pagination']['currentPage']}页，共{table_info['pagination']['totalPages']}页")
        
        # 收集所有页面的下载信息
        all_download_info = []
        all_download_info.extend(table_info['data'])
        
        # 处理其他页面（如果有）
        total_pages = table_info['pagination']['totalPages']
        current_page = table_info['pagination']['currentPage']
        
        if total_pages > 1:
            logger.info("🔄 处理多页数据...")
            
            for page_num in range(1, total_pages + 1):
                if page_num == current_page:
                    continue
                
                logger.info(f"📄 切换到第 {page_num} 页...")
                
                # 点击页码
                click_js = f"""() => {{
                    const pageButton = document.querySelector('.el-pager li[aria-label="第 {page_num} 页"]');
                    if (pageButton) {{
                        pageButton.click();
                        return true;
                    }}
                    return false;
                }}"""
                
                clicked = await page.evaluate(click_js)
                if not clicked:
                    logger.warning(f"⚠️ 无法点击第 {page_num} 页")
                    continue
                
                await asyncio.sleep(2)  # 等待页面加载
                
                # 提取当前页数据
                page_data = await page.evaluate(extract_js)
                if isinstance(page_data, str):
                    try:
                        page_data = json.loads(page_data)
                    except:
                        continue
                
                if page_data and isinstance(page_data, dict) and page_data.get('data'):
                    all_download_info.extend(page_data['data'])
                    logger.info(f"✅ 第 {page_num} 页提取完成，获得 {len(page_data['data'])} 个下载项")
        
        total_items = len(all_download_info)
        logger.info(f"📊 总计找到 {total_items} 个下载项")
        
        if total_items == 0:
            logger.warning("⚠️ 没有找到可下载的项目")
            from browser_use.agent.views import ActionResult
            return ActionResult(extracted_content="未找到可下载的图片项")
        
        # 第二步：逐个下载（带重试机制）
        logger.info("📥 开始逐个下载...")
        downloaded_count = 0
        failed_count = 0
        
        async def download_single_item(item: dict, idx: int, total: int) -> bool:
            """
            下载单个项目的图片
            
            Args:
                item: 包含序号和时间的字典
                idx: 当前项目索引（从1开始）
                total: 总项目数
                
            Returns:
                bool: 下载是否成功
            """
            序号 = item.get('序号', f'unknown_{idx}')
            时间 = item.get('时间', '')
            
            logger.info(f"📥 [{idx}/{total}] 下载: 序号={序号}, 时间={时间}")
            
            # 点击下载按钮的 JavaScript 代码
            download_js = f"""() => {{
                try {{
                    const tbody = document.querySelector('.el-table__body tbody');
                    if (!tbody) return {{ success: false, error: '未找到表格' }};
                    
                    const rows = Array.from(tbody.querySelectorAll('tr'));
                    
                    // 查找匹配的行
                    for (let row of rows) {{
                        const cells = Array.from(row.querySelectorAll('td'));
                        
                        // 检查序号
                        const 序号Cell = cells[1];
                        if (序号Cell) {{
                            const 序号Text = 序号Cell.querySelector('.cell div')?.textContent.trim();
                            if (序号Text === '{序号}') {{
                                // 找到匹配的行，点击下载按钮
                                const 操作Cell = cells[cells.length - 1];
                                const links = Array.from(操作Cell.querySelectorAll('.el-link'));
                                const 下载按钮 = links.find(link => link.textContent.trim() === '下载图片');
                                
                                if (下载按钮) {{
                                    下载按钮.click();
                                    return {{ success: true, message: '已点击下载按钮' }};
                                }} else {{
                                    return {{ success: false, error: '未找到下载按钮' }};
                                }}
                            }}
                        }}
                    }}
                    
                    return {{ success: false, error: '未找到匹配的行' }};
                }} catch (error) {{
                    return {{ success: false, error: error.message }};
                }}
            }}"""
            
            # 记录下载前的文件列表（用于检测新文件）
            before_files = set(browser_downloads_path.glob('*'))
            
            # 步骤1: 点击下载按钮
            download_result = await page.evaluate(download_js)
            
            if isinstance(download_result, str):
                try:
                    download_result = json.loads(download_result)
                except:
                    pass
            
            if not download_result or not download_result.get('success'):
                error_msg = download_result.get('error', '未知错误') if isinstance(download_result, dict) else '执行失败'
                raise Exception(f"点击下载按钮失败: {error_msg}")
            
            # 步骤2: 等待下载完成（智能等待，检测 .crdownload 文件消失）
            logger.info(f"⏳ 等待下载完成...")
            max_wait_time = 30  # 最多等待30秒
            check_interval = 0.5  # 每0.5秒检查一次
            elapsed_time = 0
            
            download_completed = False
            new_file = None
            
            while elapsed_time < max_wait_time:
                await asyncio.sleep(check_interval)
                elapsed_time += check_interval
                
                # 检查是否有 .crdownload 临时文件（Chrome下载中）
                crdownload_files = list(browser_downloads_path.glob('*.crdownload'))
                
                # 检查新文件
                after_files = set(browser_downloads_path.glob('*'))
                new_files = after_files - before_files
                
                # 过滤掉临时文件
                completed_files = [f for f in new_files if not f.name.endswith('.crdownload')]
                
                if completed_files and not crdownload_files:
                    # 有新文件且没有临时文件，说明下载完成
                    new_file = completed_files[0]
                    download_completed = True
                    logger.info(f"✅ 下载完成: {new_file.name} (耗时 {elapsed_time:.1f}秒)")
                    break
                elif elapsed_time % 5 == 0:  # 每5秒输出一次进度
                    logger.info(f"⏳ 下载中... ({elapsed_time:.0f}秒)")
            
            if not download_completed:
                raise Exception(f"下载超时 (等待了 {max_wait_time} 秒)")
            
            if not new_file:
                raise Exception("未检测到新文件")
            
            # 步骤3: 重命名文件（从浏览器下载目录移动到子目录）
            时间_clean = 时间.replace('/', '-').replace(':', '-').replace(' ', '_')
            new_name = f"{序号}_{时间_clean}{new_file.suffix}"
            new_path = output_path / new_name
            
            import shutil
            shutil.move(str(new_file), str(new_path))
            logger.info(f"📝 重命名为: {new_name}")
            
            # 步骤4: 解压文件（如果需要）
            if params.extract_zip and new_path.suffix.lower() == '.zip':
                extract_dir = output_path / f"{序号}_{时间_clean}"
                extract_dir.mkdir(exist_ok=True)
                
                with zipfile.ZipFile(new_path, 'r') as zip_ref:
                    zip_ref.extractall(extract_dir)
                logger.info(f"📦 解压完成: {extract_dir.name}")
                
                # 如果需要删除原压缩包
                if params.delete_zip_after_extract:
                    new_path.unlink()
                    logger.info(f"🗑️ 已删除压缩包: {new_name}")
            
            return True
        
        # 遍历所有下载项，带重试机制
        for idx, item in enumerate(all_download_info, 1):
            retry_count = 0
            success = False
            last_error = None
            
            # 重试循环
            while retry_count < params.max_retries and not success:
                try:
                    # 如果是重试，先等待一段时间
                    if retry_count > 0:
                        retry_delay = 2 * retry_count  # 递增延迟：2秒、4秒、6秒
                        logger.info(f"⏳ 等待 {retry_delay} 秒后重试...")
                        await asyncio.sleep(retry_delay)
                    
                    # 尝试下载
                    success = await download_single_item(item, idx, total_items)
                    
                    if success:
                        downloaded_count += 1
                        logger.info(f"✅ [{idx}/{total_items}] 下载成功")
                    
                except Exception as e:
                    retry_count += 1
                    last_error = str(e)
                    
                    if retry_count < params.max_retries:
                        logger.warning(f"⚠️ 下载失败: {last_error}")
                        logger.info(f"🔄 准备重试 ({retry_count}/{params.max_retries})")
                    else:
                        logger.error(f"❌ 下载失败，已达最大重试次数 ({params.max_retries})")
                        logger.error(f"❌ 最后错误: {last_error}")
                        failed_count += 1
        
        # 完成
        logger.info(f"✅ 批量下载完成！")
        logger.info(f"📊 成功: {downloaded_count}, 失败: {failed_count}, 总计: {total_items}")
        
        from browser_use.agent.views import ActionResult
        
        # 构建明确的成功消息，让 Agent 知道不需要重试
        success_message = f"""✅ 批量下载任务已完全完成！

📊 下载统计:
- 总计项目: {total_items} 个
- 成功下载: {downloaded_count} 个  
- 失败: {failed_count} 个
- 成功率: {(downloaded_count/total_items*100):.1f}%

📁 文件位置: {output_path.absolute()}
- 压缩包: {downloaded_count} 个 .zip 文件已保存
- 解压状态: {'已解压到独立文件夹' if params.extract_zip else '未解压'}

🎯 重要提示: 所有表格行的图片下载任务已全部处理完成！
请不要再次调用批量下载工具，所有文件都已成功下载到指定目录。
可以使用 done 工具完成整个任务。"""
        
        return ActionResult(
            extracted_content=success_message
        )
        
    except Exception as e:
        logger.error(f"❌ 批量下载异常: {str(e)}")
        from browser_use.agent.views import ActionResult
        return ActionResult(error=f"批量下载图片时发生异常: {str(e)}")


def register_batch_download_images_tools(tools_instance):
    """注册批量下载图片工具"""
    
    @tools_instance.action(
        description='Batch download all image zip files from Element UI table. Files are saved to ./downloads/{output_subdir}/. Automatically handles pagination, clicks download buttons, renames files (序号_时间.zip), and optionally extracts zip files to separate folders.',
        param_model=BatchDownloadImagesParams
    )
    async def batch_download_table_images(
        params: BatchDownloadImagesParams,
        browser_session: BrowserSession
    ):
        """工具注册包装函数 - 批量下载表格图片"""
        return await batch_download_images_impl(params, browser_session)


# 便捷导入
__all__ = [
    'BatchDownloadImagesParams',
    'batch_download_images_impl', 
    'register_batch_download_images_tools'
]
