import fs from 'node:fs/promises';
import path from 'node:path';
import assert from 'node:assert/strict';
import { Workbook, SpreadsheetFile } from '@oai/artifact-tool';

const root = '/Users/tianhaotiger/Documents/Codex/2026-11-09/zai';
const work = path.join(root, 'work/mrf_rebuild');
const output = path.join(root, 'outputs/晨星MRF筛选_20261109');
const data = JSON.parse(await fs.readFile(path.join(work, 'export_data.json'), 'utf8'));
const workbook = Workbook.create();
const funds = workbook.worksheets.add('MRF基金');
const shares = workbook.worksheets.add('MRF份额全量');
const first = 8;
const fundEnd = first + data.funds.length - 1;
const shareEnd = first + data.records.length - 1;
const font = { name: 'Arial', size: 10, color: '#253247' };
const date = (value) => value ? new Date(value.slice(0, 10) + 'T00:00:00Z') : null;
const records = new Map(data.records.map((r) => [r.sec_id, r]));

function setup(sheet, end, lastColumn) {
  sheet.showGridLines = false;
  sheet.getRange(`A1:${lastColumn}${end}`).format.font = font;
  sheet.getRange(`A1:${lastColumn}${end}`).format.verticalAlignment = 'center';
  sheet.getRange(`A8:${lastColumn}${end}`).format.rowHeight = 28;
  sheet.getRange('A2').format.font = { ...font, bold: true, size: 15 };
  sheet.getRange('A2:L2').format.borders = { bottom: { style: 'thin', color: '#284B70' } };
  sheet.getRange('A2:L2').format.rowHeight = 31;
  sheet.getRange('A3:L6').format.rowHeight = 23;
  sheet.getRange('A3:L6').format.font = { ...font, color: '#647288' };
  sheet.freezePanes.freezeRows(7);
  sheet.freezePanes.freezeColumns(sheet === shares ? 2 : 1);
}

function table(sheet, range, name) {
  const result = sheet.tables.add(range, true, name);
  result.style = 'TableStyleMedium2';
  result.showFilterButton = true;
  sheet.getRange(range.split(':')[0] + ':' + range.split(':')[1].replace(/\d+$/, '7')).format = {
    fill: '#284B70',
    font: { ...font, bold: true, color: '#FFFFFF' },
    wrapText: true,
    rowHeight: 52,
    horizontalAlignment: 'center',
    verticalAlignment: 'center',
    borders: { insideVertical: { style: 'thin', color: '#FFFFFF' } },
  };
}

setup(funds, fundEnd, 'N');
setup(shares, shareEnd, 'AB');
funds.tabColor = '#284B70';
shares.tabColor = '#B7CADD';
funds.getRange('A2').values = [['晨星北上MRF基金及最新可得规模']];
funds.getRange('A3').values = [[`查询日 ${data.query_date}。官网MRF全量185条，插件确认180条存续、4条待核、1条已失效。`]];
funds.getRange('A4').values = [['本页列49只已确认存续基金。B、C为最新同日不同份额返回的整体规模最小值、最大值。']];
funds.getRange('A5').values = [['人民币金额采用晨星CNY转换结果。各字段保留最新可得日期，份额净资产和基金整体规模分列。']];
funds.getRange('A6').values = [['筛选来源 ' + data.filter_url + '，选择“北上互认基金”。']];
funds.getRange('A7:L7').values = [[
  '基金名称', '整体规模最小返回\n人民币亿元', '整体规模最大返回\n人民币亿元', '整体规模日期',
  'MRF份额记录数', '有单独规模份额数', '确认存续份额数', '当前存续待核数', '管理人', '晨星FundID', '数据说明', '基金英文法定名称',
]];
funds.getRange(`A8:L${fundEnd}`).values = data.funds.map((r) => [
  r.name, null, null, null, null, null, null, null, r.firm, r.fund_id, r.notes, r.english_name,
]);
funds.getRange('N7').values = [['来源']];

shares.getRange('A2').values = [['晨星MRF标记份额全量']];
shares.getRange('A3').values = [['185条完整保留官网“北上互认基金”结果，逐项标记存续、待核及已失效状态。']];
shares.getRange('A4').values = [['D、F单位为人民币亿元。I、J为份额计价币种元，K、L为美元元。U、V为晨星转换后的人民币元。']];
shares.getRange('A5').values = [['W为官网未附日期的整体规模快照，单位为亿原币。X、Y补列4个插件未匹配份额的官网带日整体规模。']];
shares.getRange('A6').values = [['n.a.表示该字段未取得。13条份额规模早于2026年。官网MRF标签及申赎展示存在更新时滞。']];
shares.getRange('A7:Z7').values = [[
  '基金名称', 'MRF份额名称', '当前状态', '份额净资产\n人民币亿元', '份额规模日期', '基金整体规模\n人民币亿元', '整体规模日期',
  '份额计价币种', '份额净资产\n原币元', '基金整体规模\n原币元', '份额净资产\n美元元', '基金整体规模\n美元元',
  '晨星FundID', '晨星SecID', '内地销售代码', 'ISIN', '管理人', '份额成立日', '流通份额数', '流通份额日期',
  '份额净资产\n人民币元', '基金整体规模\n人民币元', '官网整体规模\n亿原币，未附日期', '官网带日整体规模\n原币元', '官网整体规模日期', '晨星来源',
]];
shares.getRange('AB7').values = [['数据说明']];
shares.getRange(`A8:Z${shareEnd}`).values = data.records.map((r) => [
  r.fund_name, r.name, r.status, null, date(r.share_date), null, date(r.fund_date), r.currency,
  r.share_native, r.fund_native, r.share_usd, r.fund_usd, r.fund_id, r.sec_id, r.code, r.isin,
  r.firm, date(r.inception_date), r.units, date(r.units_date), r.share_cny, r.fund_cny,
  r.website_fund_size, r.website_dated_fund_size_native, date(r.website_dated_fund_size_date), r.source,
]);
shares.getRange(`AB8:AB${shareEnd}`).values = data.records.map((r) => [r.notes]);
shares.getRange(`D8:D${shareEnd}`).formulas = data.records.map((r) => [`=IF(ISNUMBER(U${r.sheet_row}),U${r.sheet_row}/100000000,"n.a.")`]);
shares.getRange(`F8:F${shareEnd}`).formulas = data.records.map((r) => [`=IF(ISNUMBER(V${r.sheet_row}),V${r.sheet_row}/100000000,"n.a.")`]);

for (let i = 0; i < data.funds.length; i++) {
  const r = data.funds[i];
  const row = first + i;
  const lo = records.get(r.min_sec_id).sheet_row;
  const hi = records.get(r.max_sec_id).sheet_row;
  const fundKeys = `'MRF份额全量'!$M$8:$M$${shareEnd}`;
  const statuses = `'MRF份额全量'!$C$8:$C$${shareEnd}`;
  const assets = `'MRF份额全量'!$D$8:$D$${shareEnd}`;
  funds.getRange(`B${row}:H${row}`).formulas = [[
    `='MRF份额全量'!F${lo}`,
    `='MRF份额全量'!F${hi}`,
    `='MRF份额全量'!G${hi}`,
    `=COUNTIFS(${fundKeys},J${row})`,
    `=COUNTIFS(${fundKeys},J${row},${assets},">=0")`,
    `=COUNTIFS(${fundKeys},J${row},${statuses},"存续")`,
    `=COUNTIFS(${fundKeys},J${row},${statuses},"当前存续待核")`,
  ]];
  funds.getRange(`N${row}`).values = [[records.get(r.max_sec_id).source]];
}

table(funds, `A7:L${fundEnd}`, 'MrfFunds');
table(shares, `A7:Z${shareEnd}`, 'MrfShares');
funds.getRange(`A8:A${fundEnd}`).format.wrapText = true;
funds.getRange(`A8:A${fundEnd}`).format.rowHeight = 38;
funds.getRange(`B8:C${fundEnd}`).setNumberFormat('#,##0.0000');
funds.getRange(`D8:D${fundEnd}`).setNumberFormat('yyyy-mm-dd');
funds.getRange(`E8:H${fundEnd}`).setNumberFormat('0');
funds.getRange(`B8:H${fundEnd}`).format.horizontalAlignment = 'right';
for (const [col, width] of Object.entries({ A: 43, B: 21, C: 21, D: 16, E: 16, F: 18, G: 17, H: 17, I: 43, J: 19, K: 75, L: 95, M: 3, N: 80 })) {
  funds.getRange(`${col}1:${col}${fundEnd}`).format.columnWidth = width;
}
for (const [col, width] of Object.entries({ A: 38, B: 70, C: 26, D: 22, E: 16, F: 22, G: 16, H: 14, I: 24, J: 24, K: 24, L: 24, M: 19, N: 19, O: 16, P: 19, Q: 45, R: 16, S: 24, T: 16, U: 24, V: 24, W: 24, X: 24, Y: 18, Z: 75, AA: 3, AB: 130 })) {
  shares.getRange(`${col}1:${col}${shareEnd}`).format.columnWidth = width;
}
for (const col of ['D', 'F', 'W']) shares.getRange(`${col}8:${col}${shareEnd}`).setNumberFormat('#,##0.0000');
for (const col of ['I', 'J', 'K', 'L', 'S', 'U', 'V', 'X']) shares.getRange(`${col}8:${col}${shareEnd}`).setNumberFormat('#,##0.00');
for (const col of ['E', 'G', 'R', 'T', 'Y']) shares.getRange(`${col}8:${col}${shareEnd}`).setNumberFormat('yyyy-mm-dd');
for (const col of ['D', 'F', 'I', 'J', 'K', 'L', 'S', 'U', 'V', 'W', 'X']) shares.getRange(`${col}8:${col}${shareEnd}`).format.horizontalAlignment = 'right';
shares.getRange(`C8:C${shareEnd}`).conditionalFormats.add('containsText', { text: '待核', format: { fill: '#FFF1CC', font: { color: '#8A5B00' } } });
shares.getRange(`C8:C${shareEnd}`).conditionalFormats.add('containsText', { text: '已失效', format: { fill: '#F7DDDE', font: { color: '#9B2C2C' } } });
shares.getRange(`E8:E${shareEnd}`).conditionalFormats.addCustom('AND(ISNUMBER(E8),E8<DATE(2026,1,1))', { fill: '#FFF1CC', font: { color: '#8A5B00' } });
for (let i = 0; i < data.funds.length; i++) {
  if (data.funds[i].conflict) funds.getRange(`B${i + first}:C${i + first}`).format.fill = '#FFF1CC';
}

workbook.recalculate();
assert.equal(shares.getRange(`D8:D${shareEnd}`).values.flat().filter((v) => typeof v === 'number').length, data.stats.share_size_count);
assert.equal(shares.getRange(`F8:F${shareEnd}`).values.flat().filter((v) => typeof v === 'number').length, data.stats.fund_size_count);
assert.equal(funds.getRange(`G8:G${fundEnd}`).values.flat().reduce((a, b) => a + b, 0), 180);
assert.equal(funds.getRange(`H8:H${fundEnd}`).values.flat().reduce((a, b) => a + b, 0), 4);
const probe = data.records.find((r) => r.share_cny > 0);
const cell = shares.getRange(`U${probe.sheet_row}`);
cell.values = [[0]];
workbook.recalculate();
assert.equal(shares.getRange(`D${probe.sheet_row}`).values[0][0], 0);
cell.values = [[null]];
workbook.recalculate();
assert.equal(shares.getRange(`D${probe.sheet_row}`).values[0][0], 'n.a.');
cell.values = [[probe.share_cny]];
workbook.recalculate();
assert(Math.abs(shares.getRange(`D${probe.sheet_row}`).values[0][0] - probe.share_cny / 1e8) < 1e-10);

const errors = await workbook.inspect({ kind: 'match', searchTerm: '#REF!|#DIV/0!|#VALUE!|#NAME\\?|#N/A|#NUM!|#NULL!|#SPILL!|#CALC!', options: { useRegex: true, maxResults: 100 }, summary: 'formula errors' });
await fs.writeFile(path.join(work, 'formula_check.ndjson'), errors.ndjson);
const inspection = await workbook.inspect({ kind: 'region', sheetId: funds.name, range: 'A7:H15', maxChars: 5000 });
await fs.writeFile(path.join(work, 'final_inspection.ndjson'), inspection.ndjson);
for (const [sheetName, range, file] of [
  [funds.name, 'A1:H16', 'funds_preview.png'],
  [shares.name, 'A1:H16', 'shares_preview.png'],
]) {
  const preview = await workbook.render({ sheetName, range, scale: 1.4, format: 'png' });
  await fs.writeFile(path.join(work, file), new Uint8Array(await preview.arrayBuffer()));
}
await fs.mkdir(output, { recursive: true });
const xlsx = await SpreadsheetFile.exportXlsx(workbook);
const filename = path.join(output, '晨星MRF基金及份额清单_最新规模_20261109.xlsx');
await xlsx.save(filename);
console.log(JSON.stringify({ filename, stats: data.stats }));
