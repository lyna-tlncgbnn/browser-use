"""
Excel导出工具集合
专门处理网页表格数据导出到Excel文件，支持图片嵌入

功能特点：
- 智能识别表格结构，正确处理所有列
- 自动跳过复选框列，避免数据错位
- 支持序号列的特殊处理
- 完整提取所有数据列
- 支持分页数据的完整导出
- 并发下载图片并嵌入Excel
- 支持原图或压缩图片

作者: Browser-Use 社区
版本: 2.0.0
"""

import asyncio
import json
import logging
import os
import requests
import tempfile
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field
from concurrent.futures import ThreadPoolExecutor

from browser_use.browser.session import BrowserSession

logger = logging.getLogger(__name__)


class ExportTableToExcelParams(BaseModel):
    """Parameters for exporting table data to Excel"""
    filename: Optional[str] = Field(
        default="table_export.xlsx",
        description="Output Excel filename (e.g., 'report.xlsx')"
    )
    include_images: bool = Field(
        default=True,
        description="Whether to embed images in Excel cells"
    )
    display_image_size: Optional[int] = Field(
        default=80,
        description="Display size of images in Excel in pixels. Original high-quality images are always embedded. Set to None to use image's original dimensions (e.g., 150, 200, 300)"
    )
    download_timeout: int = Field(
        default=30,
        description="Timeout in seconds for downloading each image"
    )


async def export_table_to_excel_impl(
    params: ExportTableToExcelParams,
    browser_session: BrowserSession
):
    """
    导出网页表格数据到Excel文件
    
    专门处理Element UI表格，支持分页、图片下载和Excel生成
    """
    try:
        logger.info(f"📊 开始导出表格数据到Excel: {params.filename}")
        
        # 检查必要的Python库
        try:
            import openpyxl
            from openpyxl.drawing import image as xl_image
            from openpyxl.utils import get_column_letter
        except ImportError as e:
            missing_lib = str(e).split("'")[1] if "'" in str(e) else "unknown"
            error_msg = f"缺少必要的Python库: {missing_lib}。请运行: uv add {missing_lib}"
            logger.error(f"❌ {error_msg}")
            from browser_use.agent.views import ActionResult
            return ActionResult(error=error_msg)
        
        page = await browser_session.get_current_page()
        
        # 第一步：提取当前页面的表格数据
        logger.info("🔍 提取表格数据...")
        extract_js = """() => {
            try {
                console.log('=== 开始提取表格数据 ===');
                
                const tableData = [];
                const headers = [];
                
                // 1. 提取表头
                const headerRow = document.querySelector('.el-table__header tr');
                if (!headerRow) {
                    return { error: '未找到表头行', headers: [], data: [], pagination: {} };
                }
                
                const headerCells = Array.from(headerRow.querySelectorAll('th'));
                console.log('表头单元格总数:', headerCells.length);
                
                // 提取所有表头文本，记录需要跳过的列（只跳过复选框列）
                const skipColumns = new Set();  // 记录所有需要跳过的列索引
                
                headerCells.forEach((th, index) => {
                    let headerText = '';
                    
                    // 尝试多种方式获取表头文本
                    const cellDiv = th.querySelector('.cell');
                    if (cellDiv) {
                        headerText = cellDiv.textContent.trim();
                    } else {
                        headerText = th.textContent.trim();
                    }
                    
                    console.log(`表头 ${index}: "${headerText}"`);
                    
                    // 跳过空表头（通常是复选框列）
                    if (headerText === '' || headerText === ' ') {
                        skipColumns.add(index);
                        console.log(`跳过空表头列 ${index} (可能是复选框)`);
                    }
                    // 添加有效表头（包括操作列）
                    else if (headerText !== '') {
                        headers.push(headerText);
                    }
                });
                
                console.log('有效表头:', headers);
                console.log('需要跳过的列索引:', Array.from(skipColumns));
                
                // 2. 提取数据行
                const tbody = document.querySelector('.el-table__body tbody');
                if (!tbody) {
                    return { error: '未找到表格主体', headers: headers, data: [], pagination: {} };
                }
                
                const rows = Array.from(tbody.querySelectorAll('tr'));
                console.log('数据行总数:', rows.length);
                
                rows.forEach((row, rowIndex) => {
                    const cells = Array.from(row.querySelectorAll('td'));
                    const rowData = {};
                    let headerIndex = 0;
                    
                    console.log(`处理第 ${rowIndex + 1} 行，单元格数: ${cells.length}`);
                    
                    cells.forEach((td, cellIndex) => {
                        // 跳过需要跳过的列（复选框列）
                        if (skipColumns.has(cellIndex)) {
                            console.log(`  跳过列 ${cellIndex}`);
                            return;
                        }
                        
                        // 确保还有表头可以对应
                        if (headerIndex >= headers.length) {
                            console.log(`  超出表头范围: headerIndex=${headerIndex}, headers.length=${headers.length}`);
                            return;
                        }
                        
                        const headerName = headers[headerIndex];
                        let cellValue = null;
                        
                        // 检查是否有图片
                        const img = td.querySelector('img');
                        if (img && img.src) {
                            cellValue = {
                                type: 'image',
                                url: img.src,
                                alt: img.alt || '图片'
                            };
                            console.log(`  ${headerName}: 图片 ${img.src.substring(0, 50)}...`);
                        } else {
                            // 获取文本内容
                            let textContent = '';
                            
                            // 尝试从 .cell 获取
                            const cellDiv = td.querySelector('.cell');
                            if (cellDiv) {
                                // 检查状态标签
                                const stateLabel = cellDiv.querySelector('.state-label .label');
                                if (stateLabel) {
                                    textContent = stateLabel.textContent.trim();
                                } else {
                                    textContent = cellDiv.textContent.trim();
                                }
                            } else {
                                // 直接从td获取（可能是序号列）
                                textContent = td.textContent.trim();
                            }
                            
                            cellValue = {
                                type: 'text',
                                value: textContent
                            };
                            console.log(`  ${headerName}: 文本 "${textContent}"`);
                        }
                        
                        rowData[headerName] = cellValue;
                        headerIndex++;
                    });
                    
                    if (Object.keys(rowData).length > 0) {
                        tableData.push(rowData);
                    }
                });
                
                console.log('提取完成，数据行数:', tableData.length);
                
                // 3. 获取分页信息
                const totalElement = document.querySelector('.el-pagination__total');
                const totalText = totalElement ? totalElement.textContent : '';
                const totalMatch = totalText.match(/共\\s*(\\d+)\\s*条/);
                const totalRecords = totalMatch ? parseInt(totalMatch[1]) : tableData.length;
                
                const currentPageElement = document.querySelector('.el-pager .is-active');
                const currentPage = currentPageElement ? parseInt(currentPageElement.textContent) : 1;
                
                const pageSizeElement = document.querySelector('.el-pagination__sizes .el-select__selected-item span');
                const pageSize = pageSizeElement ? parseInt(pageSizeElement.textContent) : 15;
                
                const result = {
                    headers: headers,
                    data: tableData,
                    pagination: {
                        currentPage: currentPage,
                        pageSize: pageSize,
                        totalRecords: totalRecords,
                        totalPages: Math.ceil(totalRecords / pageSize)
                    }
                };
                
                console.log('=== 提取完成 ===');
                return result;
                
            } catch (error) {
                console.error('JavaScript执行错误:', error);
                return {
                    error: error.message,
                    headers: [],
                    data: [],
                    pagination: { currentPage: 1, pageSize: 15, totalRecords: 0, totalPages: 1 }
                };
            }
        }"""
        
        table_info = await page.evaluate(extract_js)
        
        # 处理返回数据
        logger.info(f"🔍 JavaScript返回的数据类型: {type(table_info)}")
        
        if isinstance(table_info, str):
            try:
                table_info = json.loads(table_info)
                logger.info("🔍 JSON解析成功")
            except json.JSONDecodeError as e:
                logger.error(f"❌ JSON解析失败: {e}")
                from browser_use.agent.views import ActionResult
                return ActionResult(error=f"数据解析失败: {e}")
        
        if not isinstance(table_info, dict) or not table_info.get('data'):
            logger.error("❌ 数据格式错误或无数据")
            from browser_use.agent.views import ActionResult
            return ActionResult(error=f"数据格式错误: {table_info}")
        
        logger.info(f"📋 找到表头: {table_info['headers']}")
        logger.info(f"📊 当前页数据行数: {len(table_info['data'])}")
        logger.info(f"📄 分页信息: 第{table_info['pagination']['currentPage']}页，共{table_info['pagination']['totalPages']}页")
        
        # 收集所有页面的数据
        all_data = []
        all_data.extend(table_info['data'])
        
        # 处理其他页面（如果有）
        total_pages = table_info['pagination']['totalPages']
        current_page = table_info['pagination']['currentPage']
        
        if total_pages > 1:
            logger.info("🔄 处理多页数据...")
            
            for page_num in range(1, total_pages + 1):
                if page_num == current_page:
                    continue
                
                logger.info(f"📄 提取第 {page_num} 页数据...")
                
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
                    all_data.extend(page_data['data'])
                    logger.info(f"✅ 第 {page_num} 页提取完成，获得 {len(page_data['data'])} 条记录")
        
        logger.info(f"📊 总计提取到 {len(all_data)} 条记录")
        
        # 去重：根据所有列的值组合去重
        logger.info("🔍 检查重复数据...")
        unique_data = []
        seen_rows = set()
        
        for row in all_data:
            # 创建行的唯一标识（基于所有文本列的值）
            row_key = tuple(
                cell_data.get('value', '') if isinstance(cell_data, dict) and cell_data.get('type') == 'text' 
                else str(cell_data)
                for cell_data in row.values()
            )
            
            if row_key not in seen_rows:
                seen_rows.add(row_key)
                unique_data.append(row)
        
        if len(unique_data) < len(all_data):
            logger.warning(f"⚠️  发现并移除 {len(all_data) - len(unique_data)} 条重复记录")
            all_data = unique_data
        else:
            logger.info("✅ 无重复数据")
        
        logger.info(f"📊 最终记录数: {len(all_data)} 条")
        
        # 下载图片（如果需要）
        image_files = {}
        if params.include_images:
            logger.info("🖼️ 开始下载图片...")
            
            image_urls = set()
            for row in all_data:
                for header, cell_data in row.items():
                    if isinstance(cell_data, dict) and cell_data.get('type') == 'image':
                        image_urls.add(cell_data['url'])
            
            logger.info(f"🔗 找到 {len(image_urls)} 个唯一图片URL")
            
            def download_image(url):
                try:
                    headers = {
                        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
                    }
                    response = requests.get(url, timeout=15, stream=True, headers=headers, verify=False)
                    response.raise_for_status()
                    
                    # 下载原图到临时文件
                    temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.jpg')
                    for chunk in response.iter_content(chunk_size=8192):
                        temp_file.write(chunk)
                    temp_file.close()
                    
                    # 直接返回原图路径，不做任何压缩
                    # display_image_size 参数只用于控制 Excel 中的显示尺寸，不影响图片质量
                    return url, temp_file.name
                except Exception as e:
                    logger.warning(f"⚠️ 下载图片失败: {str(e)[:50]}...")
                    return url, None
            
            with ThreadPoolExecutor(max_workers=2) as executor:
                download_results = list(executor.map(download_image, image_urls))
            
            for url, file_path in download_results:
                if file_path:
                    image_files[url] = file_path
            
            logger.info(f"✅ 成功下载 {len(image_files)} 个图片")
        
        # 创建Excel文件
        logger.info("📝 创建Excel文件...")
        
        workbook = openpyxl.Workbook()
        worksheet = workbook.active
        worksheet.title = "表格数据"
        
        # 写入表头
        headers = table_info['headers']
        for col_idx, header in enumerate(headers, 1):
            worksheet.cell(row=1, column=col_idx, value=header)
        
        # 设置行高
        if params.include_images:
            # 根据显示尺寸设置行高
            display_size = params.display_image_size if params.display_image_size else 200
            row_height = display_size * 0.75  # Excel 行高单位转换
            for row_idx in range(2, len(all_data) + 2):
                worksheet.row_dimensions[row_idx].height = row_height
        
        # 写入数据
        for row_idx, row_data in enumerate(all_data, 2):
            for col_idx, header in enumerate(headers, 1):
                cell_data = row_data.get(header)
                
                if not cell_data:
                    continue
                
                if isinstance(cell_data, dict):
                    if cell_data.get('type') == 'image' and params.include_images:
                        image_url = cell_data.get('url')
                        if image_url and image_url in image_files:
                            try:
                                # 使用原图文件（高质量）
                                img = xl_image.Image(image_files[image_url])
                                
                                # 只设置显示尺寸，不改变图片本身
                                # 图片数据完整嵌入，用户可以在 Excel 中双击查看原图
                                if params.display_image_size:
                                    img.width = params.display_image_size
                                    img.height = params.display_image_size
                                else:
                                    # 如果不设置，使用默认显示尺寸 200 像素
                                    img.width = 200
                                    img.height = 200
                                
                                cell_ref = f"{get_column_letter(col_idx)}{row_idx}"
                                worksheet.add_image(img, cell_ref)
                                worksheet.cell(row=row_idx, column=col_idx, value="[图片]")
                            except Exception as e:
                                worksheet.cell(row=row_idx, column=col_idx, value="[图片加载失败]")
                        else:
                            worksheet.cell(row=row_idx, column=col_idx, value="[图片未下载]")
                    elif cell_data.get('type') == 'text':
                        worksheet.cell(row=row_idx, column=col_idx, value=cell_data.get('value', ''))
                else:
                    worksheet.cell(row=row_idx, column=col_idx, value=str(cell_data))
        
        # 调整列宽
        for col_idx, header in enumerate(headers, 1):
            column_letter = get_column_letter(col_idx)
            if '图片' in header and params.include_images:
                # 根据显示尺寸设置列宽
                display_size = params.display_image_size if params.display_image_size else 200
                col_width = display_size / 7  # Excel 列宽单位转换
                worksheet.column_dimensions[column_letter].width = col_width
            else:
                worksheet.column_dimensions[column_letter].width = 15
        
        # 保存文件
        output_path = os.path.abspath(params.filename)
        workbook.save(output_path)
        
        # 清理临时文件
        for temp_file in image_files.values():
            try:
                os.unlink(temp_file)
            except:
                pass
        
        logger.info(f"✅ Excel文件已保存: {output_path}")
        
        from browser_use.agent.views import ActionResult
        display_size = params.display_image_size if params.display_image_size else 200
        return ActionResult(
            extracted_content=f"成功导出表格数据到Excel文件: {output_path}\\n"
                             f"- 总记录数: {len(all_data)}\\n"
                             f"- 表头数量: {len(headers)}\\n"
                             f"- 包含图片: {'是' if params.include_images else '否'}\\n"
                             f"- 成功下载图片: {len(image_files)}个（原图质量）\\n"
                             f"- 图片显示尺寸: {display_size}x{display_size} 像素\\n"
                             f"- 提示: 在Excel中双击图片可查看完整原图"
        )
        
    except Exception as e:
        logger.error(f"❌ Excel导出异常: {str(e)}")
        from browser_use.agent.views import ActionResult
        return ActionResult(error=f"导出Excel文件时发生异常: {str(e)}")


def register_excel_export_tools(tools_instance):
    """注册Excel导出工具"""
    
    @tools_instance.action(
        description='Export Element UI table data from current webpage to Excel file with optional image embedding. Original high-quality images are embedded and can be viewed by clicking. Automatically handles pagination, skips checkbox columns, and downloads images concurrently.',
        param_model=ExportTableToExcelParams
    )
    async def export_table_to_excel_with_images(
        params: ExportTableToExcelParams,
        browser_session: BrowserSession
    ):
        """工具注册包装函数 - 导出表格到Excel"""
        return await export_table_to_excel_impl(params, browser_session)


# 便捷导入
__all__ = [
    'ExportTableToExcelParams',
    'export_table_to_excel_impl', 
    'register_excel_export_tools'
]
