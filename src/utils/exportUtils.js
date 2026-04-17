/**
 * 导出工具类
 * 提供将数据导出为Excel、CSV、PDF等格式的功能
 */

/**
 * 导出工具类
 * 提供将数据导出为Excel、CSV、PDF等格式的功能
 */

import * as XLSX from 'xlsx';

/**
 * 将数据导出为真正的Excel文件
 * @param {Array} data - 要导出的数据数组
 * @param {Array} fields - 要包含的字段配置
 * @param {string} filename - 导出的文件名
 */
export async function exportToExcel(data, fields, filename) {
  try {
    // 创建工作表数据
    const worksheet = [];
    
    // 添加表头
    const header = fields.map(field => field.label);
    worksheet.push(header);
    
    // 添加数据行
    data.forEach(item => {
      const row = fields.map(field => {
        const value = field.value ? field.value(item) : item[field.key];
        return value !== undefined && value !== null ? value : '';
      });
      worksheet.push(row);
    });
    
    // 创建工作簿
    const workbook = XLSX.utils.book_new();
    const ws = XLSX.utils.aoa_to_sheet(worksheet);
    
    // 设置列宽（自动调整）
    const colWidths = header.map((h, i) => {
      const maxLength = Math.max(
        h.length,
        ...worksheet.slice(1).map(row => 
          row[i] ? row[i].toString().length : 0
        )
      );
      return { wch: Math.min(maxLength + 2, 50) }; // 最大宽度50
    });
    ws['!cols'] = colWidths;
    
    // 设置表头样式
    const headerRange = XLSX.utils.decode_range(ws['!ref']);
    for (let col = headerRange.s.c; col <= headerRange.e.c; col++) {
      const cellAddress = XLSX.utils.encode_cell({ r: 0, c: col });
      if (!ws[cellAddress]) continue;
      
      ws[cellAddress].s = {
        font: { bold: true, color: { rgb: "FFFFFF" } },
        fill: { fgColor: { rgb: "4472C4" } },
        alignment: { horizontal: "center", vertical: "center" },
        border: {
          top: { style: "thin", color: { rgb: "000000" } },
          bottom: { style: "thin", color: { rgb: "000000" } },
          left: { style: "thin", color: { rgb: "000000" } },
          right: { style: "thin", color: { rgb: "000000" } }
        }
      };
    }
    
    // 添加工作表到工作簿
    XLSX.utils.book_append_sheet(workbook, ws, '核销记录');
    
    // 写入文件
    XLSX.writeFile(workbook, `${filename}.xlsx`);
    
    console.log('Excel文件导出成功');
    return true;
  } catch (error) {
    console.error('Excel导出失败:', error);
    throw error;
  }
}

/**
 * 导出为PDF格式
 * @param {Array} data - 要导出的数据
 * @param {Array} fields - 字段配置
 * @param {string} filename - 文件名
 */
export function exportToPDF(data, fields, filename) {
  try {
    // 计算表格列数，用于动态调整样式
    const columnCount = fields.length;
    const cellWidth = Math.max(100 / columnCount, 8); // 最小8%宽度
    
    // 创建HTML内容
    const htmlContent = `
      <!DOCTYPE html>
      <html>
      <head>
        <meta charset="UTF-8">
        <title>${filename}</title>
        <style>
          body {
            font-family: 'Microsoft YaHei', Arial, sans-serif;
            margin: 20px;
            font-size: 12px;
            line-height: 1.4;
          }
          .header {
            text-align: center;
            margin-bottom: 20px;
            padding-bottom: 10px;
            border-bottom: 2px solid #333;
          }
          .header h1 {
            margin: 0;
            color: #333;
            font-size: 18px;
          }
          .info {
            margin-bottom: 15px;
            color: #666;
            font-size: 11px;
          }
          table {
            width: 100%;
            border-collapse: collapse;
            margin-top: 10px;
            font-size: 10px;
          }
          th, td {
            border: 1px solid #ddd;
            padding: 6px 4px;
            text-align: left;
            word-wrap: break-word;
            width: ${cellWidth}%;
          }
          th {
            background-color: #f5f5f5;
            font-weight: bold;
            text-align: center;
            color: #333;
          }
          tr:nth-child(even) {
            background-color: #f9f9f9;
          }
          .number {
            text-align: right;
          }
          .center {
            text-align: center;
          }
          .footer {
            margin-top: 20px;
            text-align: center;
            font-size: 10px;
            color: #999;
          }
        </style>
      </head>
      <body>
        <div class="header">
          <h1>${filename}</h1>
        </div>
        <div class="info">
          <p>导出时间: ${new Date().toLocaleString('zh-CN')}</p>
          <p>数据条数: ${data.length} 条</p>
        </div>
        <table>
          <thead>
            <tr>
              ${fields.map(field => `<th>${field.label}</th>`).join('')}
            </tr>
          </thead>
          <tbody>
            ${data.map((item, index) => `
              <tr>
                ${fields.map(field => {
                  const value = field.value ? field.value(item) : item[field.key];
                  const cellValue = value !== undefined && value !== null ? value : '--';
                  
                  // 检查是否为数字类型（金额等）
                  const isNumber = field.key.includes('Amount') || field.key === 'id';
                  const cellClass = isNumber ? 'number' :
                    field.key.includes('Date') || field.key.includes('Status') || field.key.includes('Type') ? 'center' : '';
                  
                  return `<td class="${cellClass}">${cellValue}</td>`;
                }).join('')}
              </tr>
            `).join('')}
          </tbody>
        </table>
        <div class="footer">
          <p>此报表由系统自动生成</p>
        </div>
      </body>
      </html>
    `;

    // 创建Blob对象
    const blob = new Blob([htmlContent], { type: 'text/html;charset=utf-8' });
    const url = URL.createObjectURL(blob);
    
    // 创建下载链接
    const link = document.createElement('a');
    link.href = url;
    link.download = `${filename}.html`;
    
    // 触发下载
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    
    // 清理URL对象
    URL.revokeObjectURL(url);
    
    console.log('PDF(HTML)文件导出成功');
    return true;
  } catch (error) {
    console.error('PDF导出失败:', error);
    throw error;
  }
}

/**
 * 导出为CSV格式
 * @param {Array} data - 要导出的数据
 * @param {Array} fields - 字段配置
 * @param {string} filename - 文件名
 */
export function exportToCSV(data, fields, filename) {
  try {
    // 创建工作表数据
    const worksheet = [];
    
    // 添加表头
    const header = fields.map(field => field.label);
    worksheet.push(header);
    
    // 添加数据行
    data.forEach(item => {
      const row = fields.map(field => {
        const value = field.value ? field.value(item) : item[field.key];
        
        const cellValue = value !== undefined && value !== null ? value : '';
        
        // 如果包含逗号、换行符或双引号，需要用双引号包围
        return cellValue.toString().includes(',') || cellValue.toString().includes('\n') || cellValue.toString().includes('"')
          ? `"${cellValue}"`
          : cellValue;
      });
      worksheet.push(row);
    });
    
    // 转换为CSV格式
    const csvContent = worksheet.map(row => row.join(',')).join('\n');
    
    // 添加BOM以支持中文
    const BOM = '\uFEFF';
    const csvWithBOM = BOM + csvContent;
    
    // 创建Blob对象
    const blob = new Blob([csvWithBOM], { type: 'text/csv;charset=utf-8' });
    const url = URL.createObjectURL(blob);
    
    // 创建下载链接
    const link = document.createElement('a');
    
    // 设置下载属性
    link.setAttribute('href', url);
    link.setAttribute('download', `${filename}.csv`);
    link.style.visibility = 'hidden';
    
    // 触发下载
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    
    // 清理URL对象
    URL.revokeObjectURL(url);
    
    console.log('CSV文件导出成功');
    return true;
  } catch (error) {
    console.error('CSV导出失败:', error);
    throw error;
  }
}

/**
 * 根据导出格式选择相应的导出函数
 * @param {string} format - 导出格式 (excel, pdf, csv)
 * @param {Array} data - 要导出的数据
 * @param {Array} fields - 字段配置
 * @param {string} filename - 文件名
 */
export async function exportData(format, data, fields, filename) {
  // 验证参数
  if (!data || data.length === 0) {
    throw new Error('没有数据可导出');
  }
  
  if (!fields || fields.length === 0) {
    throw new Error('未指定导出字段');
  }
  
  // 根据格式调用相应的导出函数
  switch (format.toLowerCase()) {
    case 'excel':
      return await exportToExcel(data, fields, filename);
    case 'pdf':
      return exportToPDF(data, fields, filename);
    case 'csv':
      return exportToCSV(data, fields, filename);
    default:
      throw new Error(`不支持的导出格式: ${format}`);
  }
}
