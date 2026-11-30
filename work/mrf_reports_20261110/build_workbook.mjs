import fs from 'node:fs/promises';
import path from 'node:path';
import { Workbook, SpreadsheetFile, FileBlob } from '@oai/artifact-tool';

const base = path.dirname(new URL(import.meta.url).pathname);
const canonicalPath = process.env.MRF_CANONICAL || path.join(base, 'canonical.json');
const data = JSON.parse(await fs.readFile(canonicalPath, 'utf8'));
const isRevision = Boolean(process.env.MRF_EDIT_SOURCE);
const runDir = isRevision ? path.dirname(canonicalPath) : base;
const oldNotes = isRevision ? JSON.parse(await fs.readFile(path.join(runDir, 'existing_notes.json'), 'utf8')) : {};
const outputDir = path.resolve(base, '../../outputs/MRF定报规模统计_20261110');
await fs.mkdir(outputDir, { recursive: true });
const workbook = isRevision ? await SpreadsheetFile.importXlsx(await FileBlob.load(process.env.MRF_EDIT_SOURCE)) : Workbook.create();
const selectSheet = name => isRevision ? workbook.worksheets.getItem(name) : workbook.worksheets.add(name);
const summary = selectSheet('基金汇总');
const reports = selectSheet('定报底稿');
const detail = selectSheet('份额底稿');
const fxSheet = selectSheet('期末汇率');
const firstRow = 8;
const font = { name: 'Arial', size: 10, color: '#243247' };
const navy = '#263F5E';
const date = value => value ? new Date(`${value}T00:00:00Z`) : null;
const numberFormat = '#,##0.00;(#,##0.00);0.00';
const nativeFormat = '#,##0.00;(#,##0.00);0.00';
const missing = value => value === null || value === undefined;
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

function baseStyle(sheet, title, headers, count, widths, name, rowHeight = 42) {
  const lastCol = col(headers.length - 1);
  const end = firstRow + count - 1;
  if (isRevision) {
    sheet.getRange('A2').values = [[title]];
    sheet.getRange(`A7:${lastCol}7`).values = [headers];
    if (sheet !== fxSheet) {
      const oldTable = sheet.tables.items.find(table => table.name === name);
      const style = oldTable.style;
      const totals = oldTable.showTotals;
      const bandedColumns = oldTable.showBandedColumns;
      oldTable.delete();
      const table = sheet.tables.add(`A7:${lastCol}${end}`, true, name);
      table.style = style;
      table.showTotals = totals;
      table.showBandedColumns = bandedColumns;
      table.showFilterButton = true;
    }
    return end;
  }
  sheet.showGridLines = false;
  sheet.getRange(`A1:${lastCol}${end}`).format = {
    font, verticalAlignment: 'center', rowHeight,
  };
  sheet.getRange(`A2:${lastCol}2`).format.rowHeight = 30;
  sheet.getRange('A2').values = [[title]];
  sheet.getRange('A2').format.font = { ...font, size: 15, bold: true };
  sheet.getRange(`A2:${lastCol}2`).format.borders = { bottom: { style: 'thin', color: navy } };
  sheet.getRange(`A3:${lastCol}6`).format.rowHeight = 23;
  sheet.getRange(`A3:${lastCol}4`).format.font = { ...font, color: '#596B80', italic: true };
  sheet.getRange(`A7:${lastCol}7`).values = [headers];
  const table = sheet.tables.add(`A7:${lastCol}${end}`, true, name);
  table.style = 'TableStyleMedium2';
  table.showFilterButton = true;
  sheet.getRange(`A7:${lastCol}7`).format = {
    fill: navy, font: { ...font, color: '#FFFFFF', bold: true },
    wrapText: true, rowHeight: 48, horizontalAlignment: 'center',
    borders: { insideVertical: { style: 'thin', color: '#FFFFFF' } },
  };
  widths.forEach((width, i) => sheet.getRange(`${col(i)}1:${col(i)}${end}`).format.columnWidth = width);
  sheet.freezePanes.freezeRows(7);
  sheet.freezePanes.freezeColumns(sheet === summary ? 2 : 3);
  return end;
}

function compactNote(sheet, address, text) {
  const oldNote = oldNotes[sheet.name]?.[address];
  if (!text && !oldNote) return '';
  if (text.length <= 150 && !oldNote) return text;
  workbook.notes.add({
    id: `${sheet.name}:${address}`,
    target: { cell: { sheetName: sheet.name, sheetId: sheet.sheetId, address } },
    authorId: '', createdAt: '', body: { plainText: text || '请参照本行当前报告来源与取数说明。' },
  });
  return text.length <= 150 ? text : `${text.slice(0, 130)}… 完整说明见单元格备注。`;
}

const summaryHeaders = ['基金名称', 'MRF\n份额数', '2025年报\n实际期末', '全部份额净资产\n人民币亿元', 'MRF规模/近似值\n人民币亿元', 'MRF占比', '2025年报取数情况', '2026中报\n实际期末', '全部份额净资产\n人民币亿元', 'MRF规模/近似值\n人民币亿元', 'MRF占比', '2026中报取数情况', '晨星基金ID'];
if (isRevision) {
  summaryHeaders[2] = '2025年末栏\n实际期末';
  summaryHeaders[3] = '2025年末全份额净资产\n人民币亿元';
  summaryHeaders[4] = '2025年末可得MRF资产\n人民币亿元';
  summaryHeaders[5] = '2025可得MRF占比';
  summaryHeaders[6] = '2025年末取数及备注';
  summaryHeaders[7] = '2026年中栏\n实际期末';
  summaryHeaders[8] = '2026年中全份额净资产\n人民币亿元';
  summaryHeaders[9] = '2026年中可得MRF资产\n人民币亿元';
  summaryHeaders[10] = '2026可得MRF占比';
  summaryHeaders[11] = '2026年中取数及备注';
}
const summaryEnd = baseStyle(summary, isRevision ? 'MRF基金2025年末与2026年中规模' : 'MRF基金两期定报规模', summaryHeaders, data.funds.length, [44, 9, 14, 18, 18, 12, 34, 14, 18, 18, 12, 34, 19], 'FundSummary', 44);
summary.tabColor = navy;
summary.getRange('A3').values = [[isRevision ? '目标实际期末为2025-12-31与2026-06-30。2026缺同日数据时采用最新可得MRF报告，实际日期随行列示。' : '沿用晨星MRF清单的50只基金、185个份额。两期均按各基金报告实际期末列示。']];
summary.getRange('A4').values = [['近似值与勾稽待核在取数情况中标明。人民币采用实际期末最近公布中间价，CNH按名义1:1。']];
summary.getRange('A5').values = [[isRevision ? '年末总额可得' : '2025年报总额可得']];
summary.getRange('B5').formulas = [[`=COUNT(D${firstRow}:D${summaryEnd})`]];
summary.getRange('D5').values = [['MRF可列合计']];
summary.getRange('E5').formulas = [[`=COUNT(E${firstRow}:E${summaryEnd})`]];
summary.getRange('H5').values = [['中报总额可得']];
summary.getRange('I5').formulas = [[`=COUNT(I${firstRow}:I${summaryEnd})`]];
summary.getRange('J5').values = [['MRF可列合计']];
summary.getRange('K5').formulas = [[`=COUNT(J${firstRow}:J${summaryEnd})`]];
summary.getRange('A6').values = [[isRevision ? '沿用晨星50只基金、185类。缺失份额采用已得小计，覆盖数及缺失代码列于备注。完全缺失为n.a.。' : '可列合计含近似测算及报告期未发行的汇总贡献0。缺失为n.a.。各基金实际期末不同。']];
if (isRevision) {
  for (const c of ['G', 'L']) summary.getRange(`${c}1:${c}${summaryEnd}`).format.columnWidth = 47;
  summary.getRange(`A${firstRow}:M${summaryEnd}`).format.rowHeight = 50;
  summary.getRange(`C${firstRow}:F${summaryEnd}`).format.horizontalAlignment = 'right';
  summary.getRange(`H${firstRow}:K${summaryEnd}`).format.horizontalAlignment = 'right';
}
summary.getRange(`A${firstRow}:A${summaryEnd}`).format.wrapText = true;
summary.getRange(`G${firstRow}:G${summaryEnd}`).format.wrapText = true;
summary.getRange(`L${firstRow}:L${summaryEnd}`).format.wrapText = true;
summary.getRange(`C${firstRow}:C${summaryEnd}`).setNumberFormat('yyyy-mm-dd');
summary.getRange(`H${firstRow}:H${summaryEnd}`).setNumberFormat('yyyy-mm-dd');
for (const c of ['D', 'E', 'I', 'J']) summary.getRange(`${c}${firstRow}:${c}${summaryEnd}`).setNumberFormat(numberFormat);
for (const c of ['F', 'K']) summary.getRange(`${c}${firstRow}:${c}${summaryEnd}`).setNumberFormat('0.00%');

const reportHeaders = [
  '报告ID', '基金名称', '目标报告', '实际期末', '选定估值口径', '全部份额净资产\n原币', '资产币种', '人民币/1原币', '全部份额净资产\n人民币亿元', '已得MRF小计\n人民币亿元', 'MRF合计/近似值\n人民币亿元', 'MRF占比', 'MRF取数情况', '表内份额数', '有金额份额数', '未发行/终止数', '未知份额数', '完整非MRF资产\n原币', '差额法MRF\n原币', '差额法币种', '采用差额法', '差额法换算率', '报告取得情况', '总额PDF页', '报告名称', '原报告/参考链接', '会计净资产原值', '会计币种', '交易净资产原值', '交易币种', '全类别勾稽结论', '全类别差额原币', '条件测算区间原币\n未纳入合计', '参考报告期末', '参考报告链接', '取数说明',
];
if (isRevision) {
  reportHeaders[0] = '目标记录ID';
  reportHeaders[2] = '目标实际期末';
  reportHeaders[10] = '采用MRF规模\n含可得小计，人民币亿元';
  reportHeaders[11] = '可得MRF占比';
  reportHeaders[35] = '取数及日期选择说明';
}
const reportEnd = baseStyle(reports, '两期定报原值、汇总和来源', reportHeaders, data.reports.length, [27, 44, 14, 14, 32, 22, 11, 16, 21, 21, 21, 12, 36, 11, 13, 15, 12, 22, 22, 11, 12, 16, 28, 18, 60, 100, 22, 11, 22, 11, 62, 23, 55, 14, 100, 100], 'ReportData', 72);
reports.getRange('A3').values = [['分母为对应产品/子基金全部份额的净资产。差额法仅在全部非MRF类别已覆盖时使用。']];
reports.getRange('A4').values = [[isRevision ? '2025年末严格取12/31。2026年中优先6/30，缺同日MRF数据时回退最新报告，分子分母保持同日。' : '目标中报未取得的行保留缺失，旧期材料只列在参考栏。后续年报比较列取数单独标明。']];
reports.getRange('A5').values = [['全类别跨币种勾稽缺基金估值汇率时保持待核。SAFE换算用于人民币展示。长说明保存在单元格备注。']];
for (const c of ['B', 'E', 'M', 'W', 'X', 'Y', 'Z', 'AE', 'AG', 'AI', 'AJ']) reports.getRange(`${c}${firstRow}:${c}${reportEnd}`).format.wrapText = true;
for (const c of ['D', 'AH']) reports.getRange(`${c}${firstRow}:${c}${reportEnd}`).setNumberFormat('yyyy-mm-dd');
for (const c of ['F', 'R', 'S', 'AA', 'AC', 'AF']) reports.getRange(`${c}${firstRow}:${c}${reportEnd}`).setNumberFormat(nativeFormat);
for (const c of ['I', 'J', 'K']) reports.getRange(`${c}${firstRow}:${c}${reportEnd}`).setNumberFormat(numberFormat);
for (const c of ['H', 'V']) reports.getRange(`${c}${firstRow}:${c}${reportEnd}`).setNumberFormat('0.000000');
reports.getRange(`L${firstRow}:L${reportEnd}`).setNumberFormat('0.00%');

const detailHeaders = ['报告ID', '基金名称', '晨星MRF份额名称', 'SecID', 'ISIN', '内地代码', '份额币种', '报告中类别名称', '选定净资产/近似值\n原币', '资产币种', '期末单位数', '同日单位净值', '取数方法', '金额状态', '实际期末', '目标报告', '人民币/1原币', '选定规模/近似值\n人民币亿元', '未选定候选值\n原币', '未选定候选值\n人民币亿元', 'PDF页', '来源报告链接', '取数说明', '补充证据链接', '补充PDF页', '晨星清单来源', '份额资产估值口径'];
if (isRevision) {
  detailHeaders[0] = '目标记录ID';
  detailHeaders[15] = '目标实际期末';
}
const detailEnd = baseStyle(detail, '185个MRF份额的两期底稿', detailHeaders, data.classes.length, [27, 44, 55, 18, 20, 14, 11, 44, 23, 11, 24, 21, 36, 26, 14, 14, 16, 23, 23, 23, 18, 100, 100, 100, 18, 85, 36], 'ShareData', 66);
detail.getRange('A3').values = [['固定范围为晨星表内185类，每类两期。份额币种与财报资产币种分别记录，换算使用资产币种。']];
detail.getRange('A4').values = [[isRevision ? '目标期末与报告实际期末分列。报告期未发行单类为n.a.，明确零余额为0。回退报告全未发行时规模仍缺失。' : '报告期未发行的单类规模为n.a.，汇总贡献为0。明确零余额保留数字0。候选值单独列示。']];
detail.getRange('A5').values = [['单位数乘同日NAV均为近似值。报告及发行状态的原始来源、页码随行列示，长说明见单元格备注。']];
for (const c of ['B', 'C', 'H', 'M', 'N', 'U', 'V', 'W', 'X', 'Y', 'Z', 'AA']) detail.getRange(`${c}${firstRow}:${c}${detailEnd}`).format.wrapText = true;
for (const c of ['I', 'K', 'L', 'S']) detail.getRange(`${c}${firstRow}:${c}${detailEnd}`).setNumberFormat(nativeFormat);
for (const c of ['R', 'T']) detail.getRange(`${c}${firstRow}:${c}${detailEnd}`).setNumberFormat('#,##0.0000;(#,##0.0000);0.0000');
detail.getRange(`Q${firstRow}:Q${detailEnd}`).setNumberFormat('0.000000');
detail.getRange(`O${firstRow}:O${detailEnd}`).setNumberFormat('yyyy-mm-dd');

const fxHeaders = ['报告实际期末', '币种', '汇率公布日', '1外币折人民币', '原表每100外币\n折人民币', '原表处理', '来源链接', '来源原表位置'];
const fxEnd = baseStyle(fxSheet, '实际报告期末汇率', fxHeaders, data.fx.length, [17, 12, 17, 22, 25, 95, 110, 35], 'PeriodFx', 50);
fxSheet.getRange('A3').values = [['取不晚于报告实际期末的最后公布人民币中间价。2026-01-31使用2026-01-30公布值。']];
fxSheet.getRange('A4').values = [['CNY与CNH均按人民币名义金额1:1列示，此为换算假设。日元等主要外币原表均以100外币报价。']];
fxSheet.getRange(`A${firstRow}:A${fxEnd}`).setNumberFormat('yyyy-mm-dd');
fxSheet.getRange(`C${firstRow}:C${fxEnd}`).setNumberFormat('yyyy-mm-dd');
fxSheet.getRange(`D${firstRow}:D${fxEnd}`).setNumberFormat('0.000000');
fxSheet.getRange(`E${firstRow}:E${fxEnd}`).setNumberFormat('0.0000');
fxSheet.getRange(`F${firstRow}:H${fxEnd}`).format.wrapText = true;
fxSheet.getRange(`A${firstRow}:H${fxEnd}`).values = data.fx.map(f => [date(f.period_end), f.currency, date(f.fx_date), f.is_assumption ? 1 : null, f.raw_value_per_100, f.method, f.source_url || f.url, f.is_assumption ? '人民币名义金额换算假设' : `${f.source_sheet || '查询表'} 第${f.source_row}行 ${f.source_column}`]);
data.fx.forEach((f, i) => {
  if (!f.is_assumption) fxSheet.getRange(`D${firstRow + i}`).formulas = [[`=E${firstRow + i}/100`]];
});

detail.getRange(`A${firstRow}:AA${detailEnd}`).values = data.classes.map((c, i) => {
  const row = firstRow + i;
  const note = [c.notes, c.nav_page ? `同日NAV见PDF${c.nav_page}。` : ''].filter(Boolean).join(' ');
  const method = { direct: '财报直接披露', units_x_nav_approximate: '同日单位数×同日NAV（近似）' }[c.method] || c.method;
  const report = data.reports.find(r => r.report_id === c.report_id);
  return [c.report_id, c.fund_name, c.name, c.sec_id, c.isin, c.code, c.share_currency, c.report_class, c.assets_native, c.asset_currency, c.units, c.nav, method, c.status, date(c.period_end), isRevision ? date(report.target_period) : c.period, null, null, c.candidate_native, null, c.page, c.source_url, compactNote(detail, `W${row}`, note), c.evidence_url, c.evidence_page, c.morningstar_url, c.basis];
});
data.classes.forEach((c, i) => {
  const row = firstRow + i;
  const fr = fxRow.get(`${c.period_end}|${c.asset_currency}`);
  if (!missing(c.assets_native) && c.kind === '近似测算' && !missing(c.units) && !missing(c.nav)) detail.getRange(`I${row}`).formulas = [[`=K${row}*L${row}`]];
  if (!missing(c.candidate_native) && !missing(c.units) && !missing(c.nav)) detail.getRange(`S${row}`).formulas = [[`=K${row}*L${row}`]];
  detail.getRange(`Q${row}`).formulas = [[fr ? `='期末汇率'!D${fr}` : '="n.a."']];
  detail.getRange(`R${row}`).formulas = [[`=IF(AND(ISNUMBER(I${row}),ISNUMBER(Q${row})),I${row}*Q${row}/100000000,"n.a.")`]];
  detail.getRange(`T${row}`).formulas = [[`=IF(AND(ISNUMBER(S${row}),ISNUMBER(Q${row})),S${row}*Q${row}/100000000,"n.a.")`]];
});

reports.getRange(`A${firstRow}:AJ${reportEnd}`).values = data.reports.map((r, i) => {
  const row = firstRow + i;
  const recon = r.reconciliation;
  const reconText = typeof recon === 'object' ? Object.values(recon).filter(v => typeof v === 'string').join(' ') : String(recon);
  const difference = recon.difference ?? recon.difference_native ?? (missing(recon.residual_total_minus_sum) ? null : -recon.residual_total_minus_sum);
  const interval = r.conditional_interval ? `${r.conditional_interval.lower_native.toFixed(2)} 至 ${r.conditional_interval.upper_native.toFixed(2)} ${r.conditional_interval.currency}。仅条件测算。` : '';
  const note = [isRevision ? r.selection_reason : '', r.notes, r.source_notes, r.override_method, r.conditional_interval?.assumption].filter(Boolean).join(' ');
  return [r.report_id, r.fund_name, isRevision ? date(r.target_period) : r.period, date(r.period_end), r.basis, r.total_native, r.total_currency, null, null, null, null, null, r.coverage, r.expected_count, null, null, null, r.non_mrf_native, null, r.aggregate_override_currency, missing(r.aggregate_override_native) ? 0 : 1, null, r.source_status, r.total_page, r.report_name, r.source_url, r.accounting_total, r.accounting_currency, r.trading_total, r.trading_currency, compactNote(reports, `AE${row}`, reconText), difference, interval, date(r.reference_date), r.reference_url, compactNote(reports, `AJ${row}`, note)];
});
data.reports.forEach((r, i) => {
  const row = firstRow + i;
  const cr = classRows.get(r.report_id);
  const lo = cr[0], hi = cr.at(-1);
  const fr = fxRow.get(`${r.period_end}|${r.total_currency}`);
  const overrideFr = fxRow.get(`${r.period_end}|${r.aggregate_override_currency}`);
  reports.getRange(`H${row}`).formulas = [[fr ? `='期末汇率'!D${fr}` : '="n.a."']];
  reports.getRange(`I${row}`).formulas = [[`=IF(AND(ISNUMBER(F${row}),ISNUMBER(H${row})),F${row}*H${row}/100000000,"n.a.")`]];
  reports.getRange(`O${row}:Q${row}`).formulas = [[`=COUNT('份额底稿'!I${lo}:I${hi})`, `=COUNTIF('份额底稿'!N${lo}:N${hi},"报告期未发行")+COUNTIF('份额底稿'!N${lo}:N${hi},"基金终止，不适用")`, `=N${row}-O${row}-P${row}`]];
  reports.getRange(`J${row}`).formulas = [[r.available ? `=IF(O${row}>0,SUM('份额底稿'!R${lo}:R${hi}),IF(P${row}=N${row},0,"n.a."))` : '="n.a."']];
  reports.getRange(`S${row}`).formulas = [[`=IF(AND(U${row}=1,ISNUMBER(F${row}),ISNUMBER(R${row})),F${row}-R${row},"n.a.")`]];
  reports.getRange(`V${row}`).formulas = [[overrideFr ? `='期末汇率'!D${overrideFr}` : '="n.a."']];
  reports.getRange(`K${row}`).formulas = [[r.available ? `=IF(U${row}=1,S${row}*V${row}/100000000,IF(O${row}+P${row}=N${row},J${row},"n.a."))` : '="n.a."']];
  if (isRevision) {
    const noIssuedAtFallback = r.available && r.period_end !== r.target_period && r.not_issued_count === r.expected_count;
    reports.getRange(`K${row}`).formulas = [[r.available && !noIssuedAtFallback ? `=IF(U${row}=1,S${row}*V${row}/100000000,IF(O${row}>0,J${row},IF(P${row}=N${row},0,"n.a.")))` : '="n.a."']];
    if (noIssuedAtFallback) reports.getRange(`J${row}`).formulas = [['="n.a."']];
    if (r.available && !noIssuedAtFallback && !r.aggregate_override_native) {
      const completeLabel = r.uses_partial_subtotal ? '可得份额完整' : r.coverage;
      const partialLabel = data.classes.some(c => c.report_id === r.report_id && c.kind === '近似测算' && !missing(c.assets_native)) ? '类近似小计，缺' : '类小计，缺';
      reports.getRange(`M${row}`).formulas = [[`=IF(O${row}+P${row}=N${row},"${completeLabel}",IF(O${row}>0,"已得"&O${row}&"/"&N${row}&"${partialLabel}"&Q${row}&"类"&IF(P${row}>0,"，另"&P${row}&"类未发行",""),"MRF规模未取得"))`]];
    }
  }
  reports.getRange(`L${row}`).formulas = [[`=IF(AND(ISNUMBER(I${row}),ISNUMBER(K${row})),IF(I${row}=0,"n.a.",K${row}/I${row}),"n.a.")`]];
});

summary.getRange(`A${firstRow}:M${summaryEnd}`).values = data.funds.map(f => [f.fund_name, f.sec_ids.length, null, null, null, null, null, null, null, null, null, null, f.fund_id]);
data.funds.forEach((f, i) => {
  const row = firstRow + i;
  for (const [period, offset] of [['2025年报', 2], ['2026中报', 7]]) {
    const r = data.reports.find(r => r.fund_id === f.fund_id && r.period === period);
    const rr = reportRow.get(r.report_id);
    const sourceCols = ['D', 'I', 'K', 'L'];
    sourceCols.forEach((c, j) => summary.getRange(`${col(offset + j)}${row}`).formulas = [[`=IF(ISNUMBER('定报底稿'!${c}${rr}),'定报底稿'!${c}${rr},"n.a.")`]]);
    const status = r.source_status === '后续报告比较列' ? `${r.coverage}，比较列取数` : r.coverage;
    if (isRevision) {
      const prefix = r.available && r.period_end !== r.target_period ? '日期回退。' : '';
      const gapCodes = data.classes.filter(c => c.report_id === r.report_id && c.status === '单类规模缺失').map(c => c.code).filter(Boolean);
      const suffix = r.uses_partial_subtotal && gapCodes.length ? `。缺失代码${gapCodes.join('、')}` : r.fund_id === 'FS0000D4JG' && period === '2026中报' ? '。6/30测算勾稽待核' : '';
      summary.getRange(`${col(offset + 4)}${row}`).formulas = [[`="${prefix}"&'定报底稿'!M${rr}&"${suffix}"`]];
    } else summary.getRange(`${col(offset + 4)}${row}`).values = [[status]];
  }
});

for (const [sheet, ranges] of [[summary, [`E${firstRow}:E${summaryEnd}`, `J${firstRow}:J${summaryEnd}`]], [reports, [`K${firstRow}:K${reportEnd}`]]]) {
  for (const range of ranges) sheet.getRange(range).conditionalFormats.add('containsText', { text: 'n.a.', format: { fill: '#FFF1D9', font: { color: '#8A4B08' } } });
}
detail.getRange(`N${firstRow}:N${detailEnd}`).conditionalFormats.add('containsText', { text: '待核', format: { fill: '#FFF1D9', font: { color: '#8A4B08' } } });
for (const sheet of [summary, reports, detail, fxSheet]) {
  sheet.getUsedRange().format.verticalAlignment = 'center';
}
for (const c of ['G', 'J', 'O', 'P']) detail.getRange(`${c}${firstRow}:${c}${detailEnd}`).format.horizontalAlignment = 'center';
for (const c of ['C', 'D', 'G', 'T']) reports.getRange(`${c}${firstRow}:${c}${reportEnd}`).format.horizontalAlignment = 'center';
fxSheet.getRange(`A${firstRow}:C${fxEnd}`).format.horizontalAlignment = 'center';
if (isRevision) {
  reports.getRange(`C${firstRow}:C${reportEnd}`).setNumberFormat('yyyy-mm-dd');
  detail.getRange(`P${firstRow}:P${detailEnd}`).setNumberFormat('yyyy-mm-dd');
  reports.getRange(`H${firstRow}:L${reportEnd}`).format.horizontalAlignment = 'right';
  for (const c of ['R', 'T']) detail.getRange(`${c}${firstRow}:${c}${detailEnd}`).format.horizontalAlignment = 'right';
}
detail.getRange(`K${firstRow}:K${detailEnd}`).setNumberFormat('#,##0.0000');
detail.getRange(`L${firstRow}:L${detailEnd}`).setNumberFormat('0.000000');

function assertClose(actual, expected, label) {
  if (expected === null) {
    if (actual !== 'n.a.' && actual !== null) throw new Error(`${label} expected unavailable, got ${actual}`);
  } else if (typeof actual !== 'number' || Math.abs(actual - expected) > Math.max(1e-8, Math.abs(expected) * 1e-10)) {
    throw new Error(`${label} expected ${expected}, got ${actual}`);
  }
}

// Test blank versus zero and a live FX change, then restore the source inputs.
const efund = data.reports.find(r => r.fund_id === 'FS0000D17Z' && r.period === '2025年报');
const efundClassIndex = data.classes.findIndex(c => c.report_id === efund.report_id && c.sec_id === 'F0000186X9');
const inputRow = firstRow + efundClassIndex;
const efundReportRow = reportRow.get(efund.report_id);
const originalValue = detail.getRange(`I${inputRow}`).values[0][0];
detail.getRange(`I${inputRow}`).values = [[0]];
assertClose(detail.getRange(`R${inputRow}`).values[0][0], 0, 'zero source');
detail.getRange(`I${inputRow}`).values = [[null]];
if (isRevision) {
  const removed = data.classes[efundClassIndex].assets_rmb_bn;
  assertClose(reports.getRange(`K${efundReportRow}`).values[0][0], efund.mrf_selected_rmb_bn - removed, 'missing class exposes available subtotal');
  if (!String(reports.getRange(`M${efundReportRow}`).values[0][0]).includes('小计')) throw new Error('missing class not disclosed');
} else assertClose(reports.getRange(`K${efundReportRow}`).values[0][0], null, 'missing class blocks complete total');
detail.getRange(`I${inputRow}`).values = [[originalValue]];
const fxTestRow = fxRow.get('2025-12-31|USD');
const oldFxInput = fxSheet.getRange(`E${fxTestRow}`).values[0][0];
fxSheet.getRange(`E${fxTestRow}`).values = [[oldFxInput * 1.01]];
assertClose(reports.getRange(`I${efundReportRow}`).values[0][0], efund.total_rmb_bn * 1.01, 'FX change');
fxSheet.getRange(`E${fxTestRow}`).values = [[oldFxInput]];

workbook.recalculate();
for (const [i, r] of data.reports.entries()) {
  const row = firstRow + i;
  assertClose(reports.getRange(`I${row}`).values[0][0], r.total_rmb_bn, `${r.report_id} total`);
  assertClose(reports.getRange(`J${row}`).values[0][0], r.mrf_subtotal_rmb_bn, `${r.report_id} subtotal`);
  assertClose(reports.getRange(`K${row}`).values[0][0], isRevision ? r.mrf_selected_rmb_bn : r.mrf_complete_rmb_bn, `${r.report_id} MRF`);
  assertClose(reports.getRange(`L${row}`).values[0][0], r.mrf_ratio, `${r.report_id} ratio`);
}
for (const [i, c] of data.classes.entries()) {
  const row = firstRow + i;
  assertClose(detail.getRange(`R${row}`).values[0][0], c.assets_rmb_bn, `${c.report_id} ${c.sec_id}`);
}
for (const [i, f] of data.funds.entries()) {
  const row = firstRow + i;
  for (const [period, columns] of [['2025年报', ['D', 'E', 'F']], ['2026中报', ['I', 'J', 'K']]]) {
    const r = data.reports.find(r => r.fund_id === f.fund_id && r.period === period);
    [r.total_rmb_bn, isRevision ? r.mrf_selected_rmb_bn : r.mrf_complete_rmb_bn, r.mrf_ratio].forEach((v, j) => assertClose(summary.getRange(`${columns[j]}${row}`).values[0][0], v, `${f.fund_id} summary ${period} ${j}`));
  }
}
const errors = await workbook.inspect({ kind: 'match', searchTerm: '#REF!|#DIV/0!|#VALUE!|#NAME\\?|#N/A|#NUM!|#NULL!|#SPILL!|#CALC!', options: { useRegex: true, maxResults: 30 }, maxChars: 2500, summary: 'formula error scan' });
await fs.writeFile(path.join(runDir, 'formula_scan.ndjson'), errors.ndjson);
const inspect = await workbook.inspect({ kind: 'table', range: '基金汇总!A7:L12', include: 'values,formulas', tableMaxRows: 6, tableMaxCols: 12, maxChars: 3500 });
await fs.writeFile(path.join(runDir, 'summary_inspect.ndjson'), inspect.ndjson);
for (const [sheetName, range, filename] of [
  ['基金汇总', 'A1:L15', 'summary_preview.png'],
  ['定报底稿', 'A1:J12', 'reports_preview.png'],
  ['定报底稿', 'I7:Q17', 'report_calculations_preview.png'],
  ['份额底稿', 'A1:J13', 'shares_preview.png'],
  ['份额底稿', 'I7:T16', 'share_calculations_preview.png'],
  ['期末汇率', 'A1:F14', 'fx_preview.png'],
]) {
  const image = await workbook.render({ sheetName, range, scale: 1.3, format: 'png' });
  await fs.writeFile(path.join(runDir, filename), new Uint8Array(await image.arrayBuffer()));
}
const file = await SpreadsheetFile.exportXlsx(workbook);
const outputPath = path.join(outputDir, isRevision ? 'MRF基金2025年末及2026年中规模_修订.xlsx' : 'MRF基金2026中报及2025年报规模.xlsx');
await file.save(outputPath);
await fs.writeFile(path.join(runDir, 'workbook_qa.json'), JSON.stringify({ stats: data.stats, verifiedReports: 100, verifiedShareRows: 370, inputTests: ['zero', 'blank', 'FX change'], outputPath, formulaScan: errors.ndjson }, null, 2));
console.log(JSON.stringify({ outputPath, reports: data.reports.length, shareRows: data.classes.length, formulaScan: errors.ndjson }, null, 2));
