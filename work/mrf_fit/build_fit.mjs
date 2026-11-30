import fs from 'node:fs/promises';
import path from 'node:path';
import assert from 'node:assert/strict';
import { Workbook, SpreadsheetFile } from '@oai/artifact-tool';

const root = '/Users/tianhaotiger/Documents/Codex/2026-11-09/zai';
const work = path.join(root, 'work/mrf_fit');
const output = path.join(root, 'outputs/MRF跨期组合对照_20261109');
const data = JSON.parse(await fs.readFile(path.join(work, 'fit_results.json'), 'utf8'));
const workbook = Workbook.create();
const result = workbook.worksheets.add('月度对照');
const selection = workbook.worksheets.add('份额组合');
const inputs = workbook.worksheets.add('月度底数');
const font = { name: 'Arial', size: 10, color: '#253247' };
const firstShare = 8;
const lastShare = firstShare + data.shares.length - 1;
const firstMonth = 18;
const lastMonth = firstMonth + data.months.length - 1;
const firstRaw = 202;
const firstFx = 391;
const firstFxDate = 401;
const currencies = ['CNY', 'CNH', 'USD', 'HKD', 'AUD', 'EUR', 'CAD'];
const rates = new Map(data.fx.map((r) => [`${r.currency}/${r.month}`, r]));
const panel = new Map(data.panel.map((r) => [`${r.sec_id}/${r.month}`, r]));
const windows = new Map(data.windows.map((r) => [r.key, r]));
const date = (text) => text ? new Date(text.slice(0, 10) + 'T00:00:00Z') : null;

function col(number) {
  let result = '';
  while (number > 0) {
    number--;
    result = String.fromCharCode(65 + number % 26) + result;
    number = Math.floor(number / 26);
  }
  return result;
}

function setup(sheet, end, lastColumn) {
  sheet.showGridLines = false;
  sheet.getRange(`A1:${lastColumn}${end}`).format.font = font;
  sheet.getRange(`A1:${lastColumn}${end}`).format.verticalAlignment = 'center';
  sheet.getRange(`A8:${lastColumn}${end}`).format.rowHeight = 25;
  sheet.getRange('A2').format.font = { ...font, bold: true, size: 15 };
  sheet.getRange('A2:J2').format.rowHeight = 31;
  sheet.getRange('A2:J2').format.borders = { bottom: { style: 'thin', color: '#294B70' } };
  sheet.getRange('A3:K6').format.rowHeight = 23;
  sheet.getRange('A4:K6').format.font = { ...font, color: '#617187' };
}

function header(sheet, range) {
  sheet.getRange(range).format = {
    fill: '#294B70', font: { ...font, bold: true, color: '#FFFFFF' },
    wrapText: true, rowHeight: 46,
    horizontalAlignment: 'center', verticalAlignment: 'center',
    borders: { insideVertical: { style: 'thin', color: '#FFFFFF' } },
  };
}

function table(sheet, range, name) {
  const t = sheet.tables.add(range, true, name);
  t.style = 'TableStyleMedium2';
  t.showFilterButton = true;
  const start = range.split(':')[0];
  const end = range.split(':')[1].replace(/\d+$/, start.match(/\d+$/)[0]);
  header(sheet, `${start}:${end}`);
}

setup(result, 56, 'X');
setup(selection, lastShare, 'W');
setup(inputs, 412, 'AL');
result.tabColor = '#294B70';
selection.tabColor = '#9CB4CF';
inputs.tabColor = '#D8E2ED';
result.freezePanes.freezeRows(17);
selection.freezePanes.freezeRows(7);
selection.freezePanes.freezeColumns(2);
inputs.freezePanes.freezeRows(7);
inputs.freezePanes.freezeColumns(4);

selection.getRange('A2').values = [['固定份额选择与产品覆盖']];
selection.getRange('A3').values = [['候选为当前确认存续的180个MRF份额，49只产品。1表示纳入，0表示暂未纳入。']];
selection.getRange('A4').values = [['C至E列分别对应19月、6月、33月固定组合。缺失产品保持未覆盖状态，详见右侧49只产品清单。']];
selection.getRange('A5').values = [['仅完整披露或明确发行前为零的月份可进入组合。全窗口无实测的期后成立份额另标明。']];
selection.getRange('A6').values = [['当前MRF清单向前回溯，历史互认注册、注销范围可能不同。']];
selection.getRange('A7:O7').values = [[
  '基金名称', 'MRF份额名称', '主组合\n19月选入', '近期组合\n6月选入', '长组合\n33月选入', '计价币种',
  '33月实测月数', '发行前月数', '发行后缺失月数', '份额成立日', '最近历史规模日', '晨星SecID', '晨星FundID', '数据条件', '晨星来源',
]];
selection.getRange(`A8:O${lastShare}`).values = data.shares.map((r) => [
  r.fund_name, r.name, r.selection_main, r.selection_recent, r.selection_long, r.currency,
  r.observed_months, r.pre_inception_months, r.unknown_months, date(r.inception_date), date(r.last_history_date),
  r.sec_id, r.fund_id, r.window_reason, `https://www.morningstar.cn/cn-api/v2/funds/${r.sec_id}/sizes`,
]);
selection.getRange(`C8:E${lastShare}`).dataValidation = { rule: { type: 'list', values: ['0', '1'] } };
selection.getRange(`C8:E${lastShare}`).format.fill = '#FFF5D9';
selection.getRange(`J8:K${lastShare}`).setNumberFormat('yyyy-mm-dd');
selection.getRange('Q7:W7').values = [[
  '全部49只目标产品', '主组合选入数', '每产品至少1份额', '近期组合选入数', '长组合选入数', '晨星FundID', '范围说明',
]];
selection.getRange(`Q8:W${7 + data.funds.length}`).values = data.funds.map((r) => [r.name, null, null, null, null, r.fund_id, r.coverage]);
for (let i = 0; i < data.funds.length; i++) {
  const row = 8 + i;
  const ids = `$M$8:$M$${lastShare}`;
  selection.getRange(`R${row}:U${row}`).formulas = [[
    `=COUNTIFS(${ids},V${row},$C$8:$C$${lastShare},1)`,
    `=IF(R${row}>=1,"已覆盖","未覆盖")`,
    `=COUNTIFS(${ids},V${row},$D$8:$D$${lastShare},1)`,
    `=COUNTIFS(${ids},V${row},$E$8:$E$${lastShare},1)`,
  ]];
}
table(selection, `A7:O${lastShare}`, 'FitSelections');
table(selection, `Q7:W${7 + data.funds.length}`, 'FundCoverage');
selection.getRange(`S8:S${7 + data.funds.length}`).conditionalFormats.add('containsText', {
  text: '未覆盖', format: { fill: '#F8DFDF', font: { color: '#9C2F2F' } },
});

inputs.getRange('A2').values = [['月末份额规模与人民币换算']];
inputs.getRange('A3').values = [['上表为人民币亿元。原币亿元在第200行起，月末汇率在第390行起。n.a.保持缺失，发行前月单独记零。']];
inputs.getRange('A4').values = [['外币采用SAFE月末最后公布日中间价。CNH按名义人民币1:1假设，区别于实际兑换汇率。']];
inputs.getRange('A5').values = [['月度规模来自晨星fundClassSizes。整体基金规模未代入此表。']];
inputs.getRange('A6').values = [['晨星MRF筛选 https://www.morningstar.cn/page.html#/wmc']];
const monthHeaders = data.months.map((m) => date(m + '-01'));
const matrixHeader = [['基金名称', 'MRF份额', '币种', '晨星SecID', ...monthHeaders, '规模来源']];
inputs.getRange('A7:AL7').values = matrixHeader;
inputs.getRange('A201:AL201').values = matrixHeader;
inputs.getRange('A200').values = [['原币亿元。零值包括已披露的零规模和明确发行前月份。']];
for (const [offset, r] of data.shares.entries()) {
  const row = firstShare + offset;
  const rawRow = firstRaw + offset;
  const source = `https://www.morningstar.cn/cn-api/v2/funds/${r.sec_id}/sizes`;
  inputs.getRange(`A${row}:D${row}`).values = [[r.fund_name, r.name, r.currency, r.sec_id]];
  inputs.getRange(`A${rawRow}:AL${rawRow}`).values = [[
    r.fund_name, r.name, r.currency, r.sec_id,
    ...data.months.map((m) => panel.get(`${r.sec_id}/${m}`).amount_native_100m ?? 'n.a.'), source,
  ]];
  const fxRow = firstFx + currencies.indexOf(r.currency);
  inputs.getRange(`E${row}:AK${row}`).formulas = [data.months.map((m, i) => {
    const c = col(5 + i);
    return `=IF(ISNUMBER(${c}${rawRow}),${c}${rawRow}*${c}$${fxRow},"n.a.")`;
  })];
  inputs.getRange(`AL${row}`).values = [[source]];
}
inputs.getRange('A389').values = [['人民币换算汇率，每原币单位折人民币。CNH=1为建模假设。']];
inputs.getRange('A390:D390').values = [['币种', null, null, null]];
inputs.getRange('E390:AK390').values = [monthHeaders];
inputs.getRange('A400').values = [['币种']];
inputs.getRange('E400:AK400').values = [monthHeaders];
for (const [i, currency] of currencies.entries()) {
  inputs.getRange(`A${firstFx + i}`).values = [[currency]];
  inputs.getRange(`E${firstFx + i}:AK${firstFx + i}`).values = [data.months.map((m) => rates.get(`${currency}/${m}`).cny_per_unit)];
  inputs.getRange(`A${firstFxDate + i}`).values = [[currency]];
  inputs.getRange(`E${firstFxDate + i}:AK${firstFxDate + i}`).values = [data.months.map((m) => date(rates.get(`${currency}/${m}`).fx_date))];
}
inputs.getRange('A408').values = [['上方日期为各月汇率实际公布日。人民币本币和CNH名义换算无市场汇率日。']];
inputs.getRange('A409').values = [['SAFE历史中间价 ' + data.fx.find((r) => r.currency === 'USD' && r.month === '2024-01').source_url]];
inputs.getRange('A410').values = [['SAFE 2026年中间价 ' + data.fx.find((r) => r.currency === 'USD' && r.month === '2026-09').source_url]];
inputs.getRange('A411').values = [['CNH上下2%仅为折算压力情景，主组合最新合计为744.96至770.60亿元。']];
for (const range of ['A7:AL7', 'A201:AL201', 'A390:AK390', 'A400:AK400']) header(inputs, range);
inputs.getRange('E7:AK7').setNumberFormat('yyyy-mm');
inputs.getRange('E201:AK201').setNumberFormat('yyyy-mm');
inputs.getRange('E390:AK390').setNumberFormat('yyyy-mm');
inputs.getRange('E400:AK400').setNumberFormat('yyyy-mm');
inputs.getRange(`E8:AK${lastShare}`).setNumberFormat('#,##0.0000');
inputs.getRange(`E202:AK${firstRaw + data.shares.length - 1}`).setNumberFormat('#,##0.0000');
inputs.getRange('E391:AK397').setNumberFormat('0.000000');
inputs.getRange('E401:AK407').setNumberFormat('yyyy-mm-dd');

result.getRange('A2').values = [['MRF固定份额组合与外管局月度序列对照']];
result.getRange('A3:B3').values = [['目标产品数', 49]];
result.getRange('D3:E3').values = [['主组合覆盖产品', null]];
result.getRange('E3').formulas = [[`=COUNTIFS('份额组合'!R8:R56,">=1")`]];
result.getRange('G3:H3').values = [['尚未覆盖产品', null]];
result.getRange('H3').formulas = [['=B3-E3']];
result.getRange('A4').values = [['全49只产品的可计算组合尚无法构造。主试算为2025年3月至2026年9月完整披露的22只产品、98个份额。']];
result.getRange('A5').values = [['全部可用份额纳入后，各月仍低于参考序列。组合全期固定，减少正规模份额会继续扩大差额。']];
result.getRange('A6').values = [['CNH按人民币名义金额1:1假设。累计净汇出为跨境净流量，份额规模另含收益、分红及汇率等影响。']];
result.getRange('A8:H8').values = [[
  '固定窗口', '完整月数', '产品数', '份额数', '平均绝对相对误差', '2026年9月合计\n人民币亿元', '同期差额\n人民币亿元', '全49产品覆盖',
]];
const scenarioOrder = ['main', 'recent', 'long'];
for (const [i, key] of scenarioOrder.entries()) {
  const row = 9 + i;
  const scenario = windows.get(key);
  const selectionCol = { main: 'C', recent: 'D', long: 'E' }[key];
  const coverageCol = { main: 'R', recent: 'T', long: 'U' }[key];
  const outputCol = { main: 'C', recent: 'H', long: 'G' }[key];
  const absCol = { main: 'L', recent: 'N', long: 'M' }[key];
  const first = firstMonth + data.months.indexOf(scenario.start);
  result.getRange(`A${row}:H${row}`).values = [[`${scenario.start}至2026-09`, scenario.months, scenario.fund_count, null, null, null, null, '否']];
  result.getRange(`C${row}`).formulas = [[`=COUNTIFS('份额组合'!${coverageCol}8:${coverageCol}56,">=1")`]];
  result.getRange(`H${row}`).formulas = [[`=IF(C${row}=$B$3,"是","否")`]];
  result.getRange(`D${row}:G${row}`).formulas = [[
    `=SUM('份额组合'!${selectionCol}8:${selectionCol}${lastShare})`,
    `=IF(COUNT(${outputCol}${first}:${outputCol}${lastMonth})=B${row},AVERAGE(${absCol}${first}:${absCol}${lastMonth}),"n.a.")`,
    `=${outputCol}${lastMonth}`,
    `=IF(ISNUMBER(F${row}),F${row}-B${lastMonth},"n.a.")`,
  ]];
}
header(result, 'A8:H8');
result.getRange('E9:E11').setNumberFormat('0.00%');
result.getRange('F9:G11').setNumberFormat('#,##0.00');
result.getRange('A13').values = [['窗口按数据覆盖确定。主窗要求至少18个月，再优先连续披露产品数、窗口长度。']];
result.getRange('A14').values = [['主窗前13个月与后6个月固定组合误差分别为43.87%、36.51%，仍无法补足产品缺口。']];
result.getRange('A15').values = [['外管局原表 ' + data.monthly[0].source_url]];
result.getRange('A16').values = [['金额单位为人民币亿元。D列为主组合减外管局，E列为该差额除以外管局。']];
result.getRange('A17:N17').values = [[
  '月份', '外管局累计净汇出', '主组合\n22产品，98份额', '主组合差额', '主组合相对误差',
  '当月已披露份额小计\n份额随可得数据变化', '长组合\n17产品，84份额', '近期组合\n23产品，100份额',
  '当月披露产品数', '当月披露份额数', '主窗分段', '主组合绝对相对误差', '长组合绝对相对误差', '近期组合绝对相对误差',
]];
for (const [i, month] of data.months.entries()) {
  const row = firstMonth + i;
  const sourceCol = col(5 + i);
  const dataRange = `'月度底数'!${sourceCol}${firstShare}:${sourceCol}${lastShare}`;
  result.getRange(`A${row}:N${row}`).values = [[
    date(month + '-01'), data.monthly[i].target, null, null, null, null, null, null,
    data.monthly[i].observed_fund_count, data.monthly[i].observed_share_count,
    month < '2025-03' ? null : month >= '2026-04' ? '后6月对照' : '前13月选择', null, null, null,
  ]];
  result.getRange(`F${row}`).formulas = [[`=SUM(${dataRange})`]];
  for (const [key, choiceCol, outCol] of [['main', 'C', 'C'], ['long', 'E', 'G'], ['recent', 'D', 'H']]) {
    if (month < windows.get(key).start) continue;
    const choices = `'份额组合'!${choiceCol}${firstShare}:${choiceCol}${lastShare}`;
    result.getRange(`${outCol}${row}`).formulas = [[
      `=IF(COUNTIFS(${choices},1,${dataRange},"n.a.")>0,"n.a.",SUMPRODUCT(${choices},${dataRange}))`,
    ]];
  }
  if (month >= '2025-03') {
    result.getRange(`D${row}:E${row}`).formulas = [[`=IF(ISNUMBER(C${row}),C${row}-B${row},"n.a.")`, `=IF(ISNUMBER(D${row}),D${row}/B${row},"n.a.")`]];
    result.getRange(`L${row}`).formulas = [[`=IF(ISNUMBER(E${row}),ABS(E${row}),"n.a.")`]];
  }
  result.getRange(`M${row}`).formulas = [[`=IF(ISNUMBER(G${row}),ABS(G${row}/B${row}-1),"n.a.")`]];
  if (month >= '2026-04') result.getRange(`N${row}`).formulas = [[`=IF(ISNUMBER(H${row}),ABS(H${row}/B${row}-1),"n.a.")`]];
}
table(result, `A17:N${lastMonth}`, 'MonthlyComparison');
result.getRange(`A18:A${lastMonth}`).setNumberFormat('yyyy-mm');
result.getRange(`B18:D${lastMonth}`).setNumberFormat('#,##0.00');
result.getRange(`F18:H${lastMonth}`).setNumberFormat('#,##0.00');
result.getRange(`E18:E${lastMonth}`).setNumberFormat('0.00%');
result.getRange(`L18:N${lastMonth}`).setNumberFormat('0.00%');
result.getRange('A53').values = [['外管局2025年1月相邻月大幅增加已核对官方原表并保留，尚未取得专门调整说明。']];
result.getRange('A54').values = [['同一窗口内可得规模全纳入形成已知部分的最大值，不能把缺失产品贡献当作零或把差额认定为缺失产品资产。']];
result.getRange('A55').values = [['CNH±2%压力情景下，主组合2026年9月为744.96至770.60亿元，外管局同期1131.96亿元。']];

const firstPrimary = firstMonth + data.months.indexOf('2025-03');
result.getRange('Q18:S18').values = [['月份', '外管局累计净汇出', '主组合已知份额规模']];
const chartMonths = data.months.filter((m) => m >= '2025-03');
for (const [i, month] of chartMonths.entries()) {
  const row = 19 + i;
  const sourceRow = firstPrimary + i;
  result.getRange(`Q${row}`).values = [[month]];
  result.getRange(`R${row}:S${row}`).formulas = [[`=B${sourceRow}`, `=C${sourceRow}`]];
}
header(result, 'Q18:S18');
result.getRange('Q18:S37').format.columnWidth = 23;
result.getRange('R19:S37').setNumberFormat('#,##0.00');
const chart = result.charts.add('line', result.getRange('Q18:S37'));
chart.title = '外管局与主固定组合';
chart.titleTextStyle.fontSize = 12;
chart.titleTextStyle.typeface = 'Arial';
chart.legend = { position: 'bottom', textStyle: { typeface: 'Arial', fontSize: 10 } };
chart.xAxis = { axisType: 'textAxis', textStyle: { typeface: 'Arial', fontSize: 9 } };
chart.yAxis = { numberFormatCode: '#,##0', numberFormatSourceLinked: false, textStyle: { typeface: 'Arial', fontSize: 9 } };
chart.yAxis.title.text = '人民币亿元';
chart.setPosition('L2', 'X16');

for (const [column, width] of Object.entries({ A: 21, B: 22, C: 25, D: 21, E: 22, F: 28, G: 25, H: 28, I: 19, J: 19, K: 20, L: 24, M: 24, N: 25 })) {
  result.getRange(`${column}1:${column}56`).format.columnWidth = width;
}
for (const [column, width] of Object.entries({ A: 40, B: 72, C: 14, D: 14, E: 14, F: 13, G: 16, H: 15, I: 19, J: 16, K: 19, L: 19, M: 19, N: 49, O: 80, P: 3, Q: 44, R: 17, S: 20, T: 19, U: 18, V: 19, W: 40 })) {
  selection.getRange(`${column}1:${column}${lastShare}`).format.columnWidth = width;
}
inputs.getRange('A1:A412').format.columnWidth = 40;
inputs.getRange('B1:B412').format.columnWidth = 72;
inputs.getRange('C1:C412').format.columnWidth = 12;
inputs.getRange('D1:D412').format.columnWidth = 19;
inputs.getRange('E1:AK412').format.columnWidth = 16;
inputs.getRange('AL1:AL412').format.columnWidth = 80;
selection.getRange(`A8:B${lastShare}`).format.wrapText = true;
selection.getRange(`A8:O${lastShare}`).format.rowHeight = 32;
for (const range of [`C8:I${lastShare}`, 'R8:U56']) selection.getRange(range).format.horizontalAlignment = 'right';
inputs.getRange('E8:AK407').format.horizontalAlignment = 'right';
result.getRange(`B18:J${lastMonth}`).format.horizontalAlignment = 'right';

workbook.recalculate();
for (const [key, outputColumn] of [['main', 'C'], ['long', 'G'], ['recent', 'H']]) {
  const expected = windows.get(key).monthly.at(-1).total;
  assert(Math.abs(result.getRange(`${outputColumn}${lastMonth}`).values[0][0] - expected) < 1e-7);
}
assert.equal(result.getRange('E3').values[0][0], 22);
assert.equal(result.getRange('H3').values[0][0], 27);
assert(Math.abs(result.getRange('E9').values[0][0] - windows.get('main').result.mape) < 1e-9);

// Verify that missing selected inputs invalidate the total, while zero remains numeric.
const probeIndex = data.shares.findIndex((r) => r.selection_main && panel.get(`${r.sec_id}/2026-09`).amount_native_100m > 0);
const probeRaw = inputs.getRange(`AK${firstRaw + probeIndex}`);
const original = probeRaw.values[0][0];
probeRaw.values = [[null]];
workbook.recalculate();
assert.equal(result.getRange(`C${lastMonth}`).values[0][0], 'n.a.');
assert.equal(result.getRange('E9').values[0][0], 'n.a.');
probeRaw.values = [[0]];
workbook.recalculate();
assert.equal(typeof result.getRange(`C${lastMonth}`).values[0][0], 'number');
probeRaw.values = [[original]];
workbook.recalculate();
assert(Math.abs(result.getRange(`C${lastMonth}`).values[0][0] - windows.get('main').monthly.at(-1).total) < 1e-7);

const singleFund = data.funds.find((r) => r.main_selected === 1);
const singleShareIndex = data.shares.findIndex((r) => r.fund_id === singleFund.fund_id && r.selection_main === 1);
const choiceCell = selection.getRange(`C${firstShare + singleShareIndex}`);
choiceCell.values = [[0]];
workbook.recalculate();
assert.equal(result.getRange('C9').values[0][0], 21);
assert.equal(result.getRange('E3').values[0][0], 21);
choiceCell.values = [[1]];
workbook.recalculate();
assert.equal(result.getRange('C9').values[0][0], 22);

const errors = await workbook.inspect({ kind: 'match', searchTerm: '#REF!|#DIV/0!|#VALUE!|#NAME\\?|#N/A|#NUM!|#NULL!|#SPILL!|#CALC!', options: { useRegex: true, maxResults: 100 }, summary: 'final formula error scan' });
await fs.writeFile(path.join(work, 'fit_formula_check.ndjson'), errors.ndjson);
const inspection = await workbook.inspect({ kind: 'region', sheetId: result.name, range: 'A8:H11', maxChars: 5000 });
await fs.writeFile(path.join(work, 'fit_inspection.ndjson'), inspection.ndjson);
for (const [sheetName, range, filename] of [
  [result.name, 'A1:H11', 'fit_summary_preview.png'],
  [result.name, 'L2:X16', 'fit_chart_preview.png'],
  [result.name, 'A43:H50', 'fit_latest_preview.png'],
  [selection.name, 'A1:I15', 'fit_selection_preview.png'],
  [selection.name, 'Q7:W20', 'fit_fund_coverage_preview.png'],
  [inputs.name, 'A1:H14', 'fit_inputs_preview.png'],
]) {
  const existing = await fs.access(path.join(work, filename)).then(() => true, () => false);
  if (existing) continue;
  const preview = await workbook.render({ sheetName, range, scale: 1.2, format: 'png' });
  await fs.writeFile(path.join(work, filename), new Uint8Array(await preview.arrayBuffer()));
}
await fs.mkdir(output, { recursive: true });
const xlsx = await SpreadsheetFile.exportXlsx(workbook);
const filename = path.join(output, 'MRF固定份额组合_外管局跨期对照_20261109.xlsx');
await xlsx.save(filename);
console.log(JSON.stringify({ filename, primary_products: 22, primary_classes: 98, full_49_computable: false, latest_target: data.monthly.at(-1).target, recent_total: windows.get('recent').monthly.at(-1).total }));
