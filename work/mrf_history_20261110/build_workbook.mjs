import fs from 'node:fs/promises';
import path from 'node:path';
import { Workbook, SpreadsheetFile } from '@oai/artifact-tool';

const base = process.env.MRF_BUILD_DIR ? path.resolve(process.env.MRF_BUILD_DIR) : path.dirname(new URL(import.meta.url).pathname);
const data = JSON.parse(await fs.readFile(path.join(base, 'canonical.json'), 'utf8'));
const outputDir = path.resolve(base, '../../outputs/MRF历史规模统计_20261110');
await fs.mkdir(outputDir, { recursive: true });
const workbook = Workbook.create();
const summary = workbook.worksheets.add('基金汇总');
const reports = workbook.worksheets.add('定报底稿');
const detail = workbook.worksheets.add('份额底稿');
const fxSheet = workbook.worksheets.add('期末汇率');
const firstRow = 8;
const font = { name: 'Arial', size: 10, color: '#243247' };
const navy = '#263F5E';
const numberFormat = '#,##0.00;(#,##0.00);0.00';
const missing = value => value === null || value === undefined;
const date = value => value ? new Date(`${value}T00:00:00Z`) : null;
const col = index => {
  let result = '';
  for (let n = index + 1; n; n = Math.floor((n - 1) / 26)) result = String.fromCharCode(65 + (n - 1) % 26) + result;
  return result;
};
const reportRow = new Map(data.reports.map((r, i) => [r.report_id, firstRow + i]));
const fxRow = new Map(data.fx.map((f, i) => [`${f.period_end}|${f.currency}`, firstRow + i]));
const classRows = new Map();
data.classes.forEach((c, i) => {
  if (!classRows.has(c.report_id)) classRows.set(c.report_id, []);
  classRows.get(c.report_id).push(firstRow + i);
});

function baseStyle(sheet, title, headers, count, widths, name, rowHeight) {
  const lastCol = col(headers.length - 1);
  const end = firstRow + count - 1;
  sheet.showGridLines = false;
  sheet.getRange(`A1:${lastCol}${end}`).format = { font, verticalAlignment: 'center', rowHeight };
  sheet.getRange(`A2:${lastCol}2`).format.rowHeight = 30;
  sheet.getRange('A2').values = [[title]];
  sheet.getRange('A2').format.font = { ...font, size: 15, bold: true };
  sheet.getRange(`A2:${lastCol}2`).format.borders = { bottom: { style: 'thin', color: navy } };
  sheet.getRange(`A3:${lastCol}6`).format.rowHeight = 23;
  sheet.getRange(`A3:${lastCol}6`).format.font = { ...font, color: '#596B80', italic: true };
  sheet.getRange(`A7:${lastCol}7`).values = [headers];
  const table = sheet.tables.add(`A7:${lastCol}${end}`, true, name);
  table.style = 'TableStyleMedium2';
  table.showFilterButton = true;
  sheet.getRange(`A7:${lastCol}7`).format = {
    fill: navy, font: { ...font, color: '#FFFFFF', bold: true }, wrapText: true,
    rowHeight: 48, horizontalAlignment: 'center', borders: { insideVertical: { style: 'thin', color: '#FFFFFF' } },
  };
  widths.forEach((width, i) => sheet.getRange(`${col(i)}1:${col(i)}${end}`).format.columnWidth = width);
  sheet.freezePanes.freezeRows(7);
  sheet.freezePanes.freezeColumns(sheet === summary ? 2 : 3);
  return end;
}

function compactNote(sheet, address, value, length = 130) {
  const text = String(value || '').trim();
  if (text.length <= length) return text;
  workbook.notes.add({ id: `${sheet.name}:${address}`, target: { cell: { sheetName: sheet.name, sheetId: sheet.sheetId, address } }, authorId: '', createdAt: '', body: { plainText: text } });
  return `${text.slice(0, length - 18)}… 完整说明见单元格备注。`;
}

function formulaColumn(sheet, column, formulas) {
  sheet.getRange(`${column}${firstRow}:${column}${firstRow + formulas.length - 1}`).formulas = formulas.map(f => [f]);
}

const firstYear = Math.min(...data.reports.map(r => r.year));
const lastHistoryYear = Math.max(...data.reports.filter(r => r.year < 2026).map(r => r.year));
const summaryEnd = baseStyle(summary, `MRF基金${firstYear}年以来定报规模`, [
  '基金名称','年度/目标期','实际财报期末','全部份额净资产\n人民币亿元','可得MRF资产\n人民币亿元','可得MRF占比','表内份额数','有金额份额数','未发行份额数','缺失份额数','取数情况及备注','晨星基金ID',
], data.reports.length, [42,14,15,19,19,13,10,12,12,12,58,20], 'FundHistory', 54);
summary.tabColor = navy;
summary.getRange('A3').values = [[`沿用当前晨星MRF清单${data.stats.funds}只基金、${data.stats.share_classes}类份额回溯。${firstYear}—${lastHistoryYear}各年采用当年实际财报期末最晚已取得报告。`]];
summary.getRange('A4').values = [['2026年中延续6月30日优先口径，缺同日MRF数据时回退已取得的最新可用报告，实际日期逐项列明。']];
summary.getRange('A5').values = [['缺失份额采用已得小计。报告期未发行的单类为n.a.、汇总贡献为0。近似值、部分覆盖及日期回退在行内标明。']];
summary.getRange('A6').values = [['人民币亿元按实际期末最近公布中间价换算，CNH按名义1:1。不同基金实际日期可能不同。']];
summary.getRange(`A${firstRow}:A${summaryEnd}`).format.wrapText = true;
summary.getRange(`K${firstRow}:K${summaryEnd}`).format.wrapText = true;
summary.getRange(`C${firstRow}:C${summaryEnd}`).setNumberFormat('yyyy-mm-dd');
summary.getRange(`D${firstRow}:E${summaryEnd}`).setNumberFormat(numberFormat);
summary.getRange(`E${firstRow}:E${summaryEnd}`).setNumberFormat('#,##0.0000;(#,##0.0000);0.0000');
summary.getRange(`F${firstRow}:F${summaryEnd}`).setNumberFormat('0.00%');
summary.getRange(`C${firstRow}:J${summaryEnd}`).format.horizontalAlignment = 'right';

const reportEnd = baseStyle(reports, '实际期末、原币规模与来源', [
  '记录ID','基金名称','年度/目标期','实际财报期末','选定估值口径','全部份额净资产\n原币','资产币种','人民币/1原币','全部份额净资产\n人民币亿元','已得MRF小计\n人民币亿元','采用MRF资产\n人民币亿元','可得MRF占比','MRF取数情况','表内份额数','有金额份额数','未发行份额数','缺失份额数','完整非MRF资产\n原币','差额法MRF\n原币','差额法币种','采用差额法','差额法换算率','报告取得情况','总额PDF页','报告名称','报告链接','会计净资产原值','会计币种','交易净资产原值','交易币种','全类别勾稽结论','全类别差额原币','来源财报实际期末','取数及日期选择说明',
], data.reports.length, [27,42,14,15,35,23,11,16,20,20,20,13,45,11,13,13,13,23,23,12,12,16,30,18,65,100,23,12,23,12,78,23,17,110], 'ReportHistory', 66);
reports.getRange('A3').values = [['分母为同一产品/子基金全部份额净资产。分子为当前晨星MRF表内类别在同一期末的可得资产。']];
reports.getRange('A4').values = [['比较列可补同日期历史，来源财报期末另列。差额法仅在完整非MRF类别已覆盖、同口径且勾稽通过时采用。']];
reports.getRange('A5').values = [['全部份额净资产与MRF资产统一采用同日同估值基准。单类缺失时保留缺口，汇总采用已得小计。']];
reports.getRange('A6').values = [['来源、PDF页和取数说明随行列示。长说明的完整内容保存在对应单元格备注。']];
for (const c of ['B','E','M','W','X','Y','Z','AE','AH']) reports.getRange(`${c}${firstRow}:${c}${reportEnd}`).format.wrapText = true;
for (const c of ['D','AG']) reports.getRange(`${c}${firstRow}:${c}${reportEnd}`).setNumberFormat('yyyy-mm-dd');
for (const c of ['F','R','S','AA','AC','AF']) reports.getRange(`${c}${firstRow}:${c}${reportEnd}`).setNumberFormat(numberFormat);
for (const c of ['I','J','K']) reports.getRange(`${c}${firstRow}:${c}${reportEnd}`).setNumberFormat(numberFormat);
reports.getRange(`J${firstRow}:K${reportEnd}`).setNumberFormat('#,##0.0000;(#,##0.0000);0.0000');
for (const c of ['H','V']) reports.getRange(`${c}${firstRow}:${c}${reportEnd}`).setNumberFormat('0.000000');
reports.getRange(`L${firstRow}:L${reportEnd}`).setNumberFormat('0.00%');

const detailEnd = baseStyle(detail, `${data.stats.share_classes}个MRF份额的历史底稿`, [
  '记录ID','基金名称','晨星MRF份额名称','SecID','ISIN','内地代码','份额币种','报告中类别名称','选定净资产/近似值\n原币','资产币种','期末单位数','同日单位净值','取数方法','金额状态','实际财报期末','年度/目标期','人民币/1原币','选定资产/近似值\n人民币亿元','未选定候选值\n原币','未选定候选值\n人民币亿元','PDF页','来源报告链接','取数说明','补充证据链接','补充PDF页','晨星清单来源','份额资产估值口径','份额资产日期',
], data.classes.length, [27,42,55,18,20,14,11,46,23,11,24,21,42,28,15,14,16,23,23,23,18,100,110,100,18,85,38,17], 'ShareHistory', 60);
detail.getRange('A3').values = [[`固定当前晨星${data.stats.share_classes}类份额，回溯${firstYear}—${lastHistoryYear}并保留2026年中。各类的份额币种、资产币种分别记录。`]];
detail.getRange('A4').values = [['单类未发行、母基金未成立、基金终止、明确零余额、单类缺失分别列示。仅明确披露的零余额填0。']];
detail.getRange('A5').values = [['单位数×同日NAV为近似测算。候选值因勾稽问题未采用时，单列保存并标明。']];
detail.getRange('A6').values = [['份额发行状态优先核对原报告。当前清单的晨星日期仅作补充，报告更早已列金额时以报告为准。']];
for (const c of ['B','C','H','M','N','U','V','W','X','Y','Z','AA']) detail.getRange(`${c}${firstRow}:${c}${detailEnd}`).format.wrapText = true;
for (const c of ['I','S']) detail.getRange(`${c}${firstRow}:${c}${detailEnd}`).setNumberFormat(numberFormat);
detail.getRange(`K${firstRow}:K${detailEnd}`).setNumberFormat('#,##0.0000');
detail.getRange(`L${firstRow}:L${detailEnd}`).setNumberFormat('0.000000');
for (const c of ['R','T']) detail.getRange(`${c}${firstRow}:${c}${detailEnd}`).setNumberFormat('#,##0.0000;(#,##0.0000);0.0000');
detail.getRange(`Q${firstRow}:Q${detailEnd}`).setNumberFormat('0.000000');
detail.getRange(`O${firstRow}:O${detailEnd}`).setNumberFormat('yyyy-mm-dd');
detail.getRange(`AB${firstRow}:AB${detailEnd}`).setNumberFormat('yyyy-mm-dd');

const fxEnd = baseStyle(fxSheet, '实际报告期末汇率', [
  '报告实际期末','币种','汇率公布日','1外币折人民币','原表每100外币\n折人民币','原表处理','来源链接','来源原表位置',
], data.fx.length, [17,12,17,22,25,95,110,35], 'PeriodFx', 48);
fxSheet.getRange('A3').values = [['取不晚于报告实际期末的最后公布人民币中间价。周末、节假日回溯到最后公布日，公布日期单列。']];
fxSheet.getRange('A4').values = [['CNY与CNH均按人民币名义金额1:1换算，为本次换算假设。外币原表每100单位报价，全部除以100。']];
for (const c of ['A','C']) fxSheet.getRange(`${c}${firstRow}:${c}${fxEnd}`).setNumberFormat('yyyy-mm-dd');
fxSheet.getRange(`D${firstRow}:D${fxEnd}`).setNumberFormat('0.000000');
fxSheet.getRange(`E${firstRow}:E${fxEnd}`).setNumberFormat('0.0000');
fxSheet.getRange(`F${firstRow}:H${fxEnd}`).format.wrapText = true;
fxSheet.getRange(`A${firstRow}:H${fxEnd}`).values = data.fx.map(f => [date(f.period_end),f.currency,date(f.fx_date),f.is_assumption ? 1 : null,f.raw_value_per_100,f.method,f.source_url || f.url,f.is_assumption ? '人民币名义金额假设' : `${f.source_sheet || '查询表'} 第${f.source_row}行 ${f.source_column}`]);
formulaColumn(fxSheet,'D',data.fx.map((f,i)=> f.is_assumption ? '=1' : `=IF(ISNUMBER(E${firstRow+i}),E${firstRow+i}/100,"n.a.")`));

detail.getRange(`A${firstRow}:AB${detailEnd}`).values = data.classes.map((c,i) => [
  c.report_id,c.fund_name,c.name,c.sec_id,c.isin,c.code,c.share_currency,c.report_class,c.assets_native,c.asset_currency,c.units,c.nav,c.method,c.status,date(c.period_end),c.period,null,null,c.candidate_native,null,c.page,c.source_url,
  compactNote(detail,`W${firstRow+i}`,[c.notes,c.nav_page ? `同日NAV见PDF${c.nav_page}。` : ''].filter(Boolean).join(' ')),c.evidence_url,c.evidence_page,c.morningstar_url,c.basis,date(c.assets_date),
]);
for (const [i,c] of data.classes.entries()) {
  const row = firstRow+i;
  if (!missing(c.assets_native) && c.kind === '近似测算' && !missing(c.units) && !missing(c.nav)) detail.getRange(`I${row}`).formulas = [[`=K${row}*L${row}`]];
  if (!missing(c.candidate_native) && !missing(c.units) && !missing(c.nav)) detail.getRange(`S${row}`).formulas = [[`=K${row}*L${row}`]];
}
formulaColumn(detail,'Q',data.classes.map(c => { const fr=fxRow.get(`${c.period_end}|${c.asset_currency}`); return fr ? `='期末汇率'!D${fr}` : '="n.a."'; }));
formulaColumn(detail,'R',data.classes.map((c,i)=>{const row=firstRow+i;return `=IF(AND(ISNUMBER(I${row}),ISNUMBER(Q${row})),I${row}*Q${row}/100000000,"n.a.")`;}));
formulaColumn(detail,'T',data.classes.map((c,i)=>{const row=firstRow+i;return `=IF(AND(ISNUMBER(S${row}),ISNUMBER(Q${row})),S${row}*Q${row}/100000000,"n.a.")`;}));

reports.getRange(`A${firstRow}:AH${reportEnd}`).values = data.reports.map((r,i)=>{
  const recon=r.reconciliation;
  const reconText=typeof recon==='object' ? Object.values(recon).filter(v=>typeof v==='string').join(' ') : String(recon);
  const difference=recon.difference ?? recon.difference_native ?? (missing(recon.residual_total_minus_sum) ? null : -recon.residual_total_minus_sum);
  const interval=r.conditional_interval ? JSON.stringify(r.conditional_interval) : '';
  const accountingSource=r.accounting_total!==null&&r.accounting_source_url ? `会计净资产来源PDF${r.accounting_page||r.total_page}，${r.accounting_source_url}` : '';
  const tradingSource=r.trading_total!==null&&r.trading_source_url ? `交易净资产来源PDF${r.trading_page||r.total_page}，${r.trading_source_url}` : '';
  const notes=[r.selection_reason,r.notes,r.source_notes,r.summary_note,r.override_method,accountingSource,tradingSource,interval].filter(Boolean).join(' ');
  return [r.report_id,r.fund_name,r.period,date(r.period_end),r.basis,r.total_native,r.total_currency,null,null,null,null,null,r.coverage,r.expected_count,null,null,null,r.non_mrf_native,null,r.aggregate_override_currency,missing(r.aggregate_override_native)?0:1,null,r.source_status,r.total_page,r.report_name,r.source_url,r.accounting_total,r.accounting_currency,r.trading_total,r.trading_currency,compactNote(reports,`AE${firstRow+i}`,reconText),difference,date(r.source_report_end),compactNote(reports,`AH${firstRow+i}`,notes)];
});

const reportFormulas={H:[],I:[],J:[],K:[],L:[],M:[],O:[],P:[],Q:[],S:[],V:[]};
for (const [i,r] of data.reports.entries()) {
  const row=firstRow+i;
  const cr=classRows.get(r.report_id),lo=cr[0],hi=cr.at(-1);
  const fr=fxRow.get(`${r.period_end}|${r.total_currency}`);
  const overrideFr=fxRow.get(`${r.period_end}|${r.aggregate_override_currency}`);
  const usable=(r.available||r.unissued_without_report)&&!r.fallback_no_issued;
  reportFormulas.H.push(fr ? `='期末汇率'!D${fr}` : '="n.a."');
  reportFormulas.I.push(`=IF(AND(ISNUMBER(F${row}),ISNUMBER(H${row})),F${row}*H${row}/100000000,"n.a.")`);
  reportFormulas.O.push(`=COUNT('份额底稿'!I${lo}:I${hi})`);
  reportFormulas.P.push(`=COUNTIF('份额底稿'!N${lo}:N${hi},"报告期未发行")`);
  reportFormulas.Q.push(r.pre_fund||r.terminated ? '=0' : `=N${row}-O${row}-P${row}`);
  reportFormulas.J.push(usable ? `=IF(O${row}>0,IF(COUNT('份额底稿'!R${lo}:R${hi})=O${row},SUM('份额底稿'!R${lo}:R${hi}),"n.a."),IF(P${row}=N${row},0,"n.a."))` : '="n.a."');
  reportFormulas.S.push(`=IF(AND(U${row}=1,ISNUMBER(F${row}),ISNUMBER(R${row})),F${row}-R${row},"n.a.")`);
  reportFormulas.V.push(overrideFr ? `='期末汇率'!D${overrideFr}` : '="n.a."');
  reportFormulas.K.push(usable ? `=IF(U${row}=1,IF(AND(ISNUMBER(S${row}),ISNUMBER(V${row})),S${row}*V${row}/100000000,"n.a."),IF(O${row}>0,J${row},IF(P${row}=N${row},0,"n.a.")))` : '="n.a."');
  reportFormulas.L.push(`=IF(AND(ISNUMBER(I${row}),ISNUMBER(K${row})),IF(I${row}=0,"n.a.",K${row}/I${row}),"n.a.")`);
  const completeLabel=r.coverage.replaceAll('"','');
  const dynamicComplete=r.uses_partial_subtotal?'完整可得':completeLabel;
  const partialLabel=data.classes.some(c=>c.report_id===r.report_id&&c.kind==='近似测算'&&!missing(c.assets_native))?'类近似小计，缺':'类小计，缺';
  const coverageFormula=!usable||r.unissued_without_report||!missing(r.aggregate_override_native) ? `"${completeLabel}"` : `IF(O${row}+P${row}=N${row},"${dynamicComplete}",IF(O${row}>0,"已得"&O${row}&"/"&N${row}&"${partialLabel}"&Q${row}&"类"&IF(P${row}>0,"，另"&P${row}&"类未发行",""),"MRF单类规模未取得或未拆分"))`;
  reportFormulas.M.push(`=IF(AND(O${row}>0,COUNT('份额底稿'!R${lo}:R${hi})<O${row}),"换算汇率缺失",${coverageFormula})`);
}
for (const [column,formulas] of Object.entries(reportFormulas)) formulaColumn(reports,column,formulas);

summary.getRange(`A${firstRow}:L${summaryEnd}`).values=data.reports.map(r=>[r.fund_name,r.period,null,null,null,null,null,null,null,null,null,r.fund_id]);
for (const [destination,source] of [['C','D'],['D','I'],['E','K'],['F','L'],['G','N'],['H','O'],['I','P'],['J','Q']]) {
  formulaColumn(summary,destination,data.reports.map(r=>{const rr=reportRow.get(r.report_id);return `=IF(ISNUMBER('定报底稿'!${source}${rr}),'定报底稿'!${source}${rr},"n.a.")`;}));
}
formulaColumn(summary,'K',data.reports.map(r=>{
  const rr=reportRow.get(r.report_id);
  const prefix=r.year===2026&&r.available&&r.period_end!=='2026-06-30'?'日期回退。':'';
  const gaps=data.classes.filter(c=>c.report_id===r.report_id&&c.status==='单类规模缺失').map(c=>c.code).filter(Boolean);
  const suffix=gaps.length ? `。缺失代码${gaps.join('、')}` : '';
  const totalGap=r.total_native===null&&!r.pre_fund&&!r.terminated?'。母基金总额缺失':'';
  const closure=r.year<2026&&r.notes.includes('终止')?'。年度最后一期为终止报告':'';
  const status=String(r.reconciliation.status||'');
  const recon=status==='outside_rounding_bound'?'。全类勾稽超披露精度界':(r.mrf_selected_rmb_bn||0)>0&&['without_report_fx','无法按财报内部汇率','币种混合','跨币种类别'].some(s=>status.includes(s))?'。跨币种勾稽未完成':status.includes('截位')?'。采用价格截位假设':'';
  const sourceLimit=r.source_notes.includes('搜索索引')||r.source_notes.includes('search index')?'。母总额仅官网索引验证':'';
  const assetDates=[...new Set(data.classes.filter(c=>c.report_id===r.report_id&&c.assets_native!==null&&c.assets_date&&c.assets_date!==r.period_end).map(c=>c.assets_date))];
  const dateNote=assetDates.length?`。部分份额资产日${assetDates.join('、')}`:'';
  const shortNote=r.summary_note.includes('对调')?'非MRF单位数对调，已按变动表修正':r.summary_note.includes('修复全类勾稽')?'补齐非MRF类别后勾稽通过':r.summary_note?'MRF原报值已交叉复核，保留近似及待核标志':'';
  const extra=shortNote?`。${shortNote}`:'';
  return `="${prefix}"&'定报底稿'!M${rr}&"${suffix}${totalGap}${closure}${recon}${sourceLimit}${dateNote}${extra}"`;
}));

// Source figures are editable inputs. The summary keeps its restrained output colors.
for (const c of ['F','R','AA','AC']) reports.getRange(`${c}${firstRow}:${c}${reportEnd}`).format.font={...font,color:'#185ABD'};
for (const c of ['I','K','L','S']) detail.getRange(`${c}${firstRow}:${c}${detailEnd}`).format.font={...font,color:'#185ABD'};
for (const [i,c] of data.classes.entries()) {
  if(c.kind==='近似测算'&&!missing(c.assets_native)) detail.getRange(`I${firstRow+i}`).format.font=font;
  if(!missing(c.candidate_native)) detail.getRange(`S${firstRow+i}`).format.font=font;
}
for (const c of ['Q','R','T']) detail.getRange(`${c}${firstRow}:${c}${detailEnd}`).format.font={...font,color:'#00804A'};
fxSheet.getRange(`E${firstRow}:E${fxEnd}`).format.font={...font,color:'#185ABD'};
for (const sheet of [summary,reports,detail,fxSheet]) {
  const end=sheet===summary?summaryEnd:sheet===reports?reportEnd:sheet===detail?detailEnd:fxEnd;
  const column=sheet===summary?'K':sheet===reports?'M':sheet===detail?'N':'F';
  sheet.getRange(`${column}${firstRow}:${column}${end}`).conditionalFormats.add('expression',{formula:`ISNUMBER(SEARCH("缺",${column}${firstRow}))`,format:{fill:'#FFF0D4',font:{color:'#855A12'}}});
}
summary.getRange(`K${firstRow}:K${summaryEnd}`).conditionalFormats.add('expression',{formula:`ISNUMBER(SEARCH("待核",K${firstRow}))`,format:{fill:'#FFF0D4',font:{color:'#855A12'}}});

function assertClose(actual,expected,label) {
  if (expected===null) {
    if (actual!=='n.a.'&&actual!==null) throw new Error(`${label} expected unavailable, got ${actual}`);
  } else if (typeof actual!=='number'||Math.abs(actual-expected)>Math.max(1e-8,Math.abs(expected)*1e-10)) throw new Error(`${label} expected ${expected}, got ${actual}`);
}

// Check a genuine zero, a newly missing class and a live FX change, then restore.
const efund=data.reports.find(r=>r.fund_id==='FS0000D17Z'&&r.year===2025);
const testClassIndex=data.classes.findIndex(c=>c.report_id===efund.report_id&&c.sec_id==='F0000186X9');
const inputRow=firstRow+testClassIndex,rr=reportRow.get(efund.report_id),oldValue=detail.getRange(`I${inputRow}`).values[0][0];
detail.getRange(`I${inputRow}`).values=[[0]];
assertClose(detail.getRange(`R${inputRow}`).values[0][0],0,'zero input');
detail.getRange(`I${inputRow}`).values=[[null]];
assertClose(reports.getRange(`K${rr}`).values[0][0],efund.mrf_selected_rmb_bn-data.classes[testClassIndex].assets_rmb_bn,'blank exposes subtotal');
if(!String(reports.getRange(`M${rr}`).values[0][0]).includes('小计')) throw new Error('Missing class not disclosed');
detail.getRange(`I${inputRow}`).values=[[oldValue]];
const fr=fxRow.get('2025-12-31|USD'),oldFx=fxSheet.getRange(`E${fr}`).values[0][0];
fxSheet.getRange(`E${fr}`).values=[[null]];
assertClose(reports.getRange(`I${rr}`).values[0][0],null,'blank FX total unavailable');
assertClose(reports.getRange(`K${rr}`).values[0][0],null,'blank FX MRF unavailable');
fxSheet.getRange(`E${fr}`).values=[[oldFx]];
fxSheet.getRange(`E${fr}`).values=[[oldFx*1.01]];
assertClose(reports.getRange(`I${rr}`).values[0][0],efund.total_rmb_bn*1.01,'FX change');
fxSheet.getRange(`E${fr}`).values=[[oldFx]];
workbook.recalculate();

for (const [i,r] of data.reports.entries()) {
  const row=firstRow+i;
  for (const [column,key] of [['I','total_rmb_bn'],['J','mrf_subtotal_rmb_bn'],['K','mrf_selected_rmb_bn'],['L','mrf_ratio']]) assertClose(reports.getRange(`${column}${row}`).values[0][0],r[key],`${r.report_id} report ${column}`);
  for (const [column,key] of [['D','total_rmb_bn'],['E','mrf_selected_rmb_bn'],['F','mrf_ratio'],['G','expected_count'],['H','amount_count'],['I','not_issued_count'],['J','unknown_count']]) assertClose(summary.getRange(`${column}${row}`).values[0][0],r[key],`${r.report_id} summary ${column}`);
}
for (const [i,c] of data.classes.entries()) assertClose(detail.getRange(`R${firstRow+i}`).values[0][0],c.assets_rmb_bn,`${c.report_id} ${c.sec_id}`);
const errors=await workbook.inspect({kind:'match',searchTerm:'#REF!|#DIV/0!|#VALUE!|#NAME\\?|#N/A|#NUM!|#NULL!|#SPILL!|#CALC!',options:{useRegex:true,maxResults:40},maxChars:4000,summary:'final formula error scan'});
await fs.writeFile(path.join(base,'formula_scan.ndjson'),errors.ndjson);
const inspect=await workbook.inspect({kind:'table',range:'基金汇总!A7:L19',include:'values,formulas',tableMaxRows:13,tableMaxCols:12,maxChars:5500});
await fs.writeFile(path.join(base,'summary_inspect.ndjson'),inspect.ndjson);
for(const [sheetName,range,filename] of [
  ['基金汇总','A1:K15','summary_preview.png'],['基金汇总','A160:K170','exceptions_preview.png'],['定报底稿','A1:J13','reports_preview.png'],['定报底稿','I7:Q15','report_calculations_preview.png'],['份额底稿','A1:J13','shares_preview.png'],['份额底稿','I7:T15','share_calculations_preview.png'],['期末汇率','A1:F14','fx_preview.png'],
]) {
  const preview=await workbook.render({sheetName,range,scale:1.3,format:'png'});
  await fs.writeFile(path.join(base,filename),new Uint8Array(await preview.arrayBuffer()));
}
const file=await SpreadsheetFile.exportXlsx(workbook);
const outputPath=process.env.MRF_OUTPUT_PATH ? path.resolve(process.env.MRF_OUTPUT_PATH) : path.join(outputDir,'MRF基金2021年以来规模统计.xlsx');
await file.save(outputPath);
await fs.writeFile(path.join(base,'workbook_qa.json'),JSON.stringify({stats:data.stats,verifiedReports:data.reports.length,verifiedShareRows:data.classes.length,inputTests:['zero','blank exposes partial subtotal','blank FX exposes unavailable','FX change'],outputPath,formulaScan:errors.ndjson},null,2));
console.log(JSON.stringify({outputPath,stats:data.stats,formulaScan:errors.ndjson},null,2));
