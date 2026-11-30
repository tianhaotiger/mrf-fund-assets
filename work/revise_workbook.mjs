import fs from 'node:fs/promises';
import path from 'node:path';
import { Workbook, SpreadsheetFile } from '@oai/artifact-tool';

const root = '/Users/tianhaotiger/Documents/Codex/2026-11-09/zai';
const data = JSON.parse(await fs.readFile(path.join(root, 'work/official_unified.json'), 'utf8'));
const workbook = Workbook.create();
const result = workbook.worksheets.add('查询结果');
const detail = workbook.worksheets.add('份额核查及底稿');
const coverage = workbook.worksheets.add('基金核查');
const start = 9;
const originalEnd = start + data.original_results.length - 1;
const detailEnd = start + data.records.length - 1;
const fundEnd = start + data.funds.length - 1;
const font = { name: 'Arial', size: 10, color: '#202C3A' };
const dateValue = (value) => value ? new Date(/^\d{4}-\d{2}-\d{2}$/.test(value) ? value + 'T00:00:00Z' : value + ' 00:00:00 GMT') : null;
const stringValue = (value) => Array.isArray(value) ? value.join('。') : value == null ? null : String(value);

function baseStyle(sheet, end, lastColumn) {
  sheet.showGridLines = false;
  sheet.getRange(`A1:${lastColumn}${end}`).format.font = font;
  sheet.getRange(`A1:${lastColumn}${end}`).format.verticalAlignment = 'center';
  sheet.getRange(`A9:${lastColumn}${end}`).format.rowHeight = 28;
  sheet.getRange(`A2:${lastColumn}2`).format.rowHeight = 30;
  sheet.getRange(`A2:${lastColumn}2`).format.borders = { bottom: { style: 'thin', color: '#274567' } };
  sheet.getRange('A2').format.font = { ...font, size: 15, bold: true };
  sheet.freezePanes.freezeRows(8);
  sheet.freezePanes.freezeColumns(2);
}

function tableStyle(sheet, lastColumn, end, name) {
  const table = sheet.tables.add(`A8:${lastColumn}${end}`, true, name);
  table.style = 'TableStyleMedium2';
  table.showFilterButton = true;
  sheet.getRange(`A8:${lastColumn}8`).format = {
    fill: '#274567', font: { ...font, bold: true, color: '#FFFFFF' },
    horizontalAlignment: 'center', verticalAlignment: 'center', wrapText: true,
    rowHeight: 44,
    borders: { insideVertical: { style: 'thin', color: '#FFFFFF' } },
  };
}

baseStyle(result, originalEnd, 'J');
baseStyle(detail, detailEnd, 'X');
baseStyle(coverage, fundEnd, 'R');
result.tabColor = '#274567';
detail.tabColor = '#D7E1EC';
coverage.tabColor = '#D7E1EC';
result.getRange('A2').values = [['互认基金各份额净资产（2026-06-30）']];
result.getRange('A3:B3').values = [['统一规模日', dateValue(data.target_date)]];
result.getRange('D3:E3').values = [['金额单位', '人民币亿元']];
result.getRange('F3:G3').values = [['核查日', dateValue(data.query_date)]];
result.getRange('B3').setNumberFormat('yyyy-mm-dd');
result.getRange('G3').setNumberFormat('yyyy-mm-dd');
result.getRange('A4').values = [['原表份额数']];
result.getRange('B4').formulas = [[`=COUNTA(A${start}:A${originalEnd})`]];
result.getRange('D4').values = [['同日规模可用']];
result.getRange('E4').formulas = [[`=COUNT(D${start}:D${originalEnd})`]];
result.getRange('G4').values = [['直接披露']];
result.getRange('H4').formulas = [[`=COUNTIF(F${start}:F${originalEnd},"直接披露")`]];
result.getRange('A5').values = [['同日测算']];
result.getRange('B5').formulas = [[`=COUNTIF(F${start}:F${originalEnd},"同日测算")`]];
result.getRange('D5').values = [['报告期零流通']];
result.getRange('E5').formulas = [[`=COUNTIF(F${start}:F${originalEnd},"报告期零流通")`]];
result.getRange('G5').values = [['缺口、待核或期后']];
result.getRange('H5').formulas = [['=B4-E4']];
result.getRange('A6').values = [['选定规模均为2026-06-30。测算值由同日份额数与净值计算，取数方法、发行证据及缺口原因逐行列示。']];
result.getRange('A7').values = [['外币采用6月30日人民币中间价。CNH按人民币名义金额1:1列示。完整份额核查清单及计算见“份额核查及底稿”。']];
result.getRange('A6:J7').format.font = { ...font, color: '#637084', italic: true };
result.getRange('A8:J8').values = [[
  '证券代码','原表份额名称','原表交易币种','份额净资产\n人民币亿元','规模日期','数据状态','6月30日适用性','官网或财报份额名称','原晨星份额ID','取数说明'
]];

detail.getRange('A2').values = [['49只基金份额核查及6月30日底稿']];
detail.getRange('A3').values = [['清单含已发行证据、零流通、期后登记及发行状态待核记录。发行证据日与规模日分别列示。']];
detail.getRange('A4').values = [['H列为选定规模。M、R列保留原币及人民币候选测算，勾稽待核项的H列留空。']];
detail.getRange('A5').values = [['原币资产与份额计价币种分别列示。财报可将不同币种份额的资产、单位净值统一以基金本位币列报。']];
detail.getRange('A6').values = [['单位数×财报净值属于近似测算，精度及勾稽说明见备注。直接披露金额采用原报表注明的会计或信托契约口径。']];
detail.getRange('A7').values = [['互认标识保留原表范围，新增类别按官网证据标记，未确认者显示待确认。人民币汇率输入见“基金核查”N8:R20。']];
detail.getRange('A3:X7').format.font = { ...font, color: '#637084', italic: true };
detail.getRange('A8:X8').values = [[
  '基金编号','基金名称','份额类别','原表证券代码','份额计价币种','内地互认范围','6月30日发行状态',
  '选定净资产\n人民币亿元','规模日期','取数方法','数据状态','资产原币币种','原币净资产\n原币元',
  '6月30日单位数','6月30日单位净值','单位净值币种','人民币换算汇率','候选净资产\n人民币元',
  '互认依据链接','规模来源链接','PDF页码或定位','发行证据日','发行证据链接','备注'
]];

const fxCurrencies = Object.keys(data.rates);
coverage.getRange('N8:R8').values = [['币种','折人民币汇率','汇率日期','依据','来源']];
const fxRows = new Map();
const fxValues = fxCurrencies.map((currency, index) => {
  fxRows.set(currency, start + index);
  return [currency, data.rates[currency], dateValue(data.target_date),
    currency === 'CNH' ? '人民币名义金额1:1假设' : currency === 'CNY' ? '人民币原币金额' : '人民币汇率中间价，1外币单位',
    currency === 'CNH' || currency === 'CNY' ? '口径设定' : data.fx_source];
});
coverage.getRange(`N${start}:R${start + fxValues.length - 1}`).values = fxValues;
coverage.getRange(`O${start}:O${start + fxValues.length - 1}`).setNumberFormat('0.00000000');
coverage.getRange(`P${start}:P${start + fxValues.length - 1}`).setNumberFormat('yyyy-mm-dd');
coverage.getRange('N8:R8').format = { fill:'#E8EEF4', font:{...font,bold:true}, horizontalAlignment:'center', wrapText:true };

const detailValues = data.records.map((record) => [
  record.group_id,record.fund_name,record.class_name,record.code,record.share_currency,record.mrf_status,record.issued_status,
  null,dateValue(record.assets_date),record.method,record.state,record.asset_currency,record.assets_native,
  record.units,record.nav,record.nav_currency,null,null,record.mrf_source_url,record.assets_source_url,
  stringValue(record.assets_source_page),dateValue(record.issued_date),record.issued_source_url,record.notes,
]);
detail.getRange(`A${start}:X${detailEnd}`).values = detailValues;
for (const record of data.records) {
  const row = record.sheet_row;
  const estimated = record.assets_native != null && record.method && (record.method.includes('×') || record.method.includes('估算') || record.method.includes('近似'));
  if (estimated && record.units != null && record.nav != null) {
    detail.getRange(`M${row}`).formulas = [[`=N${row}*O${row}`]];
  }
  if (record.assets_native != null) {
    detail.getRange(`Q${row}`).formulas = [[`='基金核查'!$O$${fxRows.get(record.asset_currency)}`]];
  }
}
detail.getRange(`R${start}:R${detailEnd}`).formulas = data.records.map((record) => {
  const row = record.sheet_row;
  return [`=IF(AND(ISNUMBER(M${row}),ISNUMBER(Q${row})),M${row}*Q${row},"n.a.")`];
});
detail.getRange(`H${start}:H${detailEnd}`).formulas = data.records.map((record) => {
  const row = record.sheet_row;
  return [`=IF(K${row}="测算待核，选定值缺失","n.a.",IF(ISNUMBER(R${row}),R${row}/100000000,"n.a."))`];
});

const issueSummary = (record) => record.selected ? '已取得同日规模' : record.state === '参考日不适用' ? '期后发行' : record.state === '原表期后登记，待核' ? '原表期后登记，待核' : record.state.includes('测算待核') ? '勾稽待核' : '同日规模未取得';
result.getRange(`A${start}:J${originalEnd}`).values = data.original_results.map(({input,record}) => [
  input.code,input.name,input.currency,null,null,null,issueSummary(record),record.class_name,input.morningstar_id ?? 'n.a.',
  `底稿第${record.sheet_row}行。` + (record.selected ? record.state === '同日测算' ? '按同日单位数与净值测算。' : record.state === '报告期零流通' ? '期末单位数明确为零。' : '原文直接披露。' : record.state.includes('待核') ? '参见发行或勾稽说明。' : record.state === '参考日不适用' ? '参考日后发行。' : '原文未取得同日单类规模。'),
]);
result.getRange(`D${start}:F${originalEnd}`).formulas = data.original_results.map(({record}, index) => {
  const row = start + index;
  return [`='份额核查及底稿'!H${record.sheet_row}`,`=IF(ISNUMBER(D${row}),'份额核查及底稿'!I${record.sheet_row},"n.a.")`,`='份额核查及底稿'!K${record.sheet_row}`];
});

coverage.getRange('A2').values = [['基金报告及份额覆盖核查']];
coverage.getRange('A3').values = [['统一规模日2026-06-30，所有选定金额均来自同日披露或同日单位数与净值。']];
coverage.getRange('A4').values = [['C列包括不同证据日期的份额核查记录。D列只统计6月30日可用规模，期后及待核记录分别保留状态。']];
coverage.getRange('A5').values = [['采用管理人或官方内地代理发布的原报告。财年不以6月结束的基金，尚缺同日份额规模的逐项保留缺口。']];
coverage.getRange('A6').values = [['瑞银四类加总差额超过净值显示精度界限，候选测算可复核，选定值留空。富达三类采用截位精度下的近似测算。']];
coverage.getRange('A7').values = [['外币汇率来自外汇管理局6月30日人民币中间价。CNH按人民币名义金额1:1列示，此项属于换算口径假设。']];
coverage.getRange('A3:L7').format.font = { ...font, color:'#637084', italic:true };
coverage.getRange('A8:L8').values = [[
  '基金编号','基金名称','份额核查记录数','同日规模可用','直接披露','同日测算','零流通份额','缺口、待核或期后','取数范围','报告或核查入口','原文基金名称','核查说明'
]];
const funds = [...data.funds].sort((left,right) => left.group_id - right.group_id);
coverage.getRange(`A${start}:L${fundEnd}`).values = funds.map((fund) => {
  const records = data.records.filter((record) => record.group_id === fund.group_id);
  const selected = records.filter((record) => record.selected);
  const reportUrl = selected.find((record) => record.assets_source_url)?.assets_source_url
    ?? fund.financial_report_url ?? fund.report_url ?? fund.latest_share_assets_url ?? fund.latest_monthly_url
    ?? records.find((record) => record.issued_source_url)?.issued_source_url ?? null;
  const scope = selected.length ? '已取得6月30日份额数据' : fund.group_id === 36 ? '取得6月30日报告，勾稽待核' : '同日份额规模缺口';
  return [fund.group_id,fund.fund_name,null,null,null,null,null,null,scope,reportUrl,fund.source_fund_name,
    stringValue(fund.notes)];
});
coverage.getRange(`C${start}:H${fundEnd}`).formulas = funds.map((fund,index) => {
  const row = start + index;
  const range = `'份额核查及底稿'!$A$${start}:$A$${detailEnd}`;
  const stateRange = `'份额核查及底稿'!$K$${start}:$K$${detailEnd}`;
  return [
    `=COUNTIF(${range},A${row})`,
    `=E${row}+F${row}+G${row}`,
    `=COUNTIFS(${range},A${row},${stateRange},"直接披露")`,
    `=COUNTIFS(${range},A${row},${stateRange},"同日测算")`,
    `=COUNTIFS(${range},A${row},${stateRange},"报告期零流通")`,
    `=C${row}-D${row}`,
  ];
});

tableStyle(result,'J',originalEnd,'ShareClassResults');
tableStyle(detail,'X',detailEnd,'OfficialShareClassInputs');
tableStyle(coverage,'L',fundEnd,'FundCoverage');
const widths = [
  [result,{A:21,B:57,C:15,D:22,E:16,F:29,G:29,H:68,I:22,J:61}],
  [detail,{A:13,B:54,C:72,D:18,E:16,F:30,G:62,H:24,I:17,J:58,K:31,L:17,M:25,N:24,O:21,P:19,Q:22,R:26,S:90,T:110,U:28,V:18,W:100,X:115}],
  [coverage,{A:13,B:54,C:20,D:20,E:16,F:16,G:18,H:25,I:44,J:110,K:78,L:120,M:3,N:14,O:22,P:18,Q:46,R:100}],
];
for (const [sheet, columns] of widths) {
  const end = sheet === result ? originalEnd : sheet === detail ? detailEnd : fundEnd;
  for (const [column,width] of Object.entries(columns)) sheet.getRange(`${column}1:${column}${end}`).format.columnWidth = width;
}
result.getRange(`D${start}:D${originalEnd}`).setNumberFormat('0.000000;[Red](0.000000);0.000000');
detail.getRange(`H${start}:H${detailEnd}`).setNumberFormat('0.000000;[Red](0.000000);0.000000');
result.getRange(`E${start}:E${originalEnd}`).setNumberFormat('yyyy-mm-dd');
detail.getRange(`I${start}:I${detailEnd}`).setNumberFormat('yyyy-mm-dd');
detail.getRange(`V${start}:V${detailEnd}`).setNumberFormat('yyyy-mm-dd');
detail.getRange(`M${start}:O${detailEnd}`).setNumberFormat('#,##0.0000;[Red](#,##0.0000);0.0000');
detail.getRange(`Q${start}:Q${detailEnd}`).setNumberFormat('0.00000000');
detail.getRange(`R${start}:R${detailEnd}`).setNumberFormat('#,##0.00;[Red](#,##0.00);0.00');
result.getRange(`D${start}:E${originalEnd}`).format.horizontalAlignment = 'right';
detail.getRange(`H${start}:I${detailEnd}`).format.horizontalAlignment = 'right';
detail.getRange(`F${start}:G${detailEnd}`).format.wrapText = true;
detail.getRange(`J${start}:J${detailEnd}`).format.wrapText = true;
detail.getRange(`X${start}:X${detailEnd}`).format.wrapText = true;
detail.getRange(`A${start}:X${detailEnd}`).format.autofitRows();
coverage.getRange(`I${start}:L${fundEnd}`).format.wrapText = true;
coverage.getRange(`A${start}:L${fundEnd}`).format.autofitRows();
for (const [sheet,column,end] of [[result,'F',originalEnd],[detail,'K',detailEnd]]) {
  for (const text of ['缺失','待核']) sheet.getRange(`${column}${start}:${column}${end}`).conditionalFormats.add('containsText', {text,format:{fill:'#FFF0DD',font:{color:'#8A4D0F'}}});
  sheet.getRange(`${column}${start}:${column}${end}`).conditionalFormats.add('containsText', {text:'不适用',format:{fill:'#F0F2F5',font:{color:'#637084'}}});
}

const testPair = data.original_results.find((pair) => pair.input.code === '968117.OF');
const testSourceRow = testPair.record.sheet_row;
const testResultRow = start + data.original_results.indexOf(testPair);
const sourceCell = detail.getRange(`M${testSourceRow}`);
const savedAmount = sourceCell.values[0][0];
sourceCell.values = [[0]];
workbook.recalculate();
if (result.getRange(`D${testResultRow}`).values[0][0] !== 0) throw new Error('Zero amount was lost');
sourceCell.values = [[null]];
workbook.recalculate();
if (result.getRange(`D${testResultRow}`).values[0][0] !== 'n.a.' || result.getRange('E4').values[0][0] !== data.stats.original_selected_count - 1) throw new Error('Missing source handling failed');
sourceCell.values = [[savedAmount]];
const fxCell = coverage.getRange(`O${fxRows.get('USD')}`);
const savedRate = fxCell.values[0][0];
fxCell.values = [[savedRate * 1.01]];
workbook.recalculate();
const expectedChangedAmount = testPair.record.selected_cny * 1.01 / 100000000;
if (Math.abs(result.getRange(`D${testResultRow}`).values[0][0] - expectedChangedAmount) > 1e-9) throw new Error('FX input did not recalculate');
fxCell.values = [[savedRate]];
workbook.recalculate();
const expected = data.stats;
if (result.getRange('E4').values[0][0] !== expected.original_selected_count) throw new Error('Original result count mismatch');
for (const {record} of data.original_results) {
  if (record.selected && record.assets_date !== data.target_date) throw new Error('Non-uniform output date');
}
const errors = await workbook.inspect({kind:'match',searchTerm:'#REF!|#DIV/0!|#VALUE!|#NAME\\?|#N/A|#NUM!|#NULL!|#SPILL!|#CALC!',options:{useRegex:true,maxResults:30},summary:'Uniform-date final error scan',maxChars:2000});
console.log(errors.ndjson);
console.log((await workbook.inspect({kind:'table',range:'查询结果!A3:J12',include:'values,formulas',tableMaxRows:10,tableMaxCols:10,maxChars:3500})).ndjson);
const previews = [
  ['查询结果','A1:G17','uniform_result_preview.png'],
  ['份额核查及底稿',`L${data.records.find((record) => record.group_id === 30).sheet_row}:R${data.records.find((record) => record.group_id === 30).sheet_row + 5}`,'uniform_detail_preview.png'],
  ['基金核查','A1:I16','uniform_coverage_preview.png'],
];
for (const [sheetName,range,filename] of previews) {
  const preview = await workbook.render({sheetName,range,scale:1.5,format:'png'});
  await fs.writeFile(path.join(root,'work',filename),new Uint8Array(await preview.arrayBuffer()));
}
const outputPath = path.join(root,'outputs/互认基金份额规模_20261109/互认基金_晨星份额净资产_人民币亿元.xlsx');
const output = await SpreadsheetFile.exportXlsx(workbook);
await output.save(outputPath);
console.log('SAVED',outputPath);
console.log('STATS',JSON.stringify(expected));
