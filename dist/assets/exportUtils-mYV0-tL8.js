import{u as g,w as x}from"./xlsx-DrgRuPKf.js";async function y(a,n,c){try{const t=[],h=n.map(o=>o.label);t.push(h),a.forEach(o=>{const r=n.map(e=>{const l=e.value?e.value(o):o[e.key];return l??""});t.push(r)});const p=g.book_new(),i=g.aoa_to_sheet(t),u=h.map((o,r)=>{const e=Math.max(o.length,...t.slice(1).map(l=>l[r]?l[r].toString().length:0));return{wch:Math.min(e+2,50)}});i["!cols"]=u;const s=g.decode_range(i["!ref"]);for(let o=s.s.c;o<=s.e.c;o++){const r=g.encode_cell({r:0,c:o});i[r]&&(i[r].s={font:{bold:!0,color:{rgb:"FFFFFF"}},fill:{fgColor:{rgb:"4472C4"}},alignment:{horizontal:"center",vertical:"center"},border:{top:{style:"thin",color:{rgb:"000000"}},bottom:{style:"thin",color:{rgb:"000000"}},left:{style:"thin",color:{rgb:"000000"}},right:{style:"thin",color:{rgb:"000000"}}}})}return g.book_append_sheet(p,i,"核销记录"),x(p,`${c}.xlsx`),console.log("Excel文件导出成功"),!0}catch(t){throw console.error("Excel导出失败:",t),t}}function w(a,n,c){try{const t=n.length,h=Math.max(100/t,8),p=`
      <!DOCTYPE html>
      <html>
      <head>
        <meta charset="UTF-8">
        <title>${c}</title>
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
            width: ${h}%;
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
          <h1>${c}</h1>
        </div>
        <div class="info">
          <p>导出时间: ${new Date().toLocaleString("zh-CN")}</p>
          <p>数据条数: ${a.length} 条</p>
        </div>
        <table>
          <thead>
            <tr>
              ${n.map(o=>`<th>${o.label}</th>`).join("")}
            </tr>
          </thead>
          <tbody>
            ${a.map((o,r)=>`
              <tr>
                ${n.map(e=>{const l=e.value?e.value(o):o[e.key],b=l??"--";return`<td class="${e.key.includes("Amount")||e.key==="id"?"number":e.key.includes("Date")||e.key.includes("Status")||e.key.includes("Type")?"center":""}">${b}</td>`}).join("")}
              </tr>
            `).join("")}
          </tbody>
        </table>
        <div class="footer">
          <p>此报表由系统自动生成</p>
        </div>
      </body>
      </html>
    `,i=new Blob([p],{type:"text/html;charset=utf-8"}),u=URL.createObjectURL(i),s=document.createElement("a");return s.href=u,s.download=`${c}.html`,document.body.appendChild(s),s.click(),document.body.removeChild(s),URL.revokeObjectURL(u),console.log("PDF(HTML)文件导出成功"),!0}catch(t){throw console.error("PDF导出失败:",t),t}}function v(a,n,c){try{const t=[],h=n.map(e=>e.label);t.push(h),a.forEach(e=>{const l=n.map(b=>{const m=b.value?b.value(e):e[b.key],d=m??"";return d.toString().includes(",")||d.toString().includes(`
`)||d.toString().includes('"')?`"${d}"`:d});t.push(l)});const u="\uFEFF"+t.map(e=>e.join(",")).join(`
`),s=new Blob([u],{type:"text/csv;charset=utf-8"}),o=URL.createObjectURL(s),r=document.createElement("a");return r.setAttribute("href",o),r.setAttribute("download",`${c}.csv`),r.style.visibility="hidden",document.body.appendChild(r),r.click(),document.body.removeChild(r),URL.revokeObjectURL(o),console.log("CSV文件导出成功"),!0}catch(t){throw console.error("CSV导出失败:",t),t}}async function f(a,n,c,t){if(!n||n.length===0)throw new Error("没有数据可导出");if(!c||c.length===0)throw new Error("未指定导出字段");switch(a.toLowerCase()){case"excel":return await y(n,c,t);case"pdf":return w(n,c,t);case"csv":return v(n,c,t);default:throw new Error(`不支持的导出格式: ${a}`)}}export{f as exportData,v as exportToCSV,y as exportToExcel,w as exportToPDF};
