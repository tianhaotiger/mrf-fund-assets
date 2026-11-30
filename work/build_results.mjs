import fs from 'node:fs/promises';
import path from 'node:path';
import { Workbook, SpreadsheetFile } from '@oai/artifact-tool';

const root = '/Users/tianhaotiger/Documents/Codex/2026-11-09/zai';
const readJson = async (name) => JSON.parse(await fs.readFile(path.join(root, 'work', name), 'utf8'));
const inputs = await readJson('input_rows.json');
const groups = await Promise.all(['jpm_hsbc_results.json', 'amundi_bea_boc_results.json', 'other_results.json'].map(readJson));
const results = groups.flat();
const byCode = new Map(results.map((record) => [record.code, record]));
if (results.length !== inputs.length || byCode.size !== inputs.length) throw new Error('Input/result coverage mismatch');
const numeric = (value) => typeof value === 'number' && Number.isFinite(value);
const excelDate = (value) => value ? new Date(value + 'T00:00:00Z') : null;
const statusOf = (record) => numeric(record.net_assets_cny) ? '已取得份额净资产' : record.morningstar_id ? '已匹配，规模字段缺失' : '未匹配到精确份额';
const normalized = inputs.map((input) => {
  const record = byCode.get(input.code);
  if (!record || record.row !== input.row || record.name !== input.name) throw new Error('Misaligned record ' + input.code);
  if (numeric(record.net_assets_cny) && (!record.net_assets_date || record.net_assets_date > '2026-11-09')) throw new Error('Invalid date ' + input.code);
  return {
    ...input, ...record,
    native_amount: record.net_assets_original ?? record.net_assets_native ?? null,
    native_currency: record.base_currency ?? record.morningstar_currency ?? null,
    status: statusOf(record),
  };
});
const ids = normalized.map((record) => record.morningstar_id).filter(Boolean);
if (new Set(ids).size !== ids.length) throw new Error('Repeated share class ID');
const stats = {
  total: normalized.length,
  matched: ids.length,
  values: normalized.filter((record) => numeric(record.net_assets_cny)).length,
  older: normalized.filter((record) => numeric(record.net_assets_cny) && record.net_assets_date < '2026-09-30').length,
  missing: normalized.filter((record) => record.status === '已匹配，规模字段缺失').length,
  unmatched: normalized.filter((record) => !record.morningstar_id).length,
};
await fs.writeFile(path.join(root, 'work', 'normalized_results.json'), JSON.stringify({stats, records: normalized}, null, 2));

const workbook = Workbook.create();
const output = workbook.worksheets.add('查询结果');
const source = workbook.worksheets.add('晨星底稿');
const start = 9;
const end = start + normalized.length - 1;
const font = { name: 'Arial', size: 10, color: '#202C3A' };
for (const sheet of [output, source]) {
  sheet.showGridLines = false;
  sheet.getRange(`A1:S${end}`).format.font = font;
  sheet.getRange(`A1:S${end}`).format.verticalAlignment = 'center';
  sheet.getRange(`A9:S${end}`).format.rowHeight = 25;
  sheet.freezePanes.freezeRows(8);
  sheet.freezePanes.freezeColumns(2);
}
output.tabColor = '#274567';
source.tabColor = '#D7E1EC';
output.getRange('A2').values = [['互认基金份额净资产查询']];
source.getRange('A2').values = [['晨星取数底稿']];
for (const sheet of [output, source]) {
  sheet.getRange('A2').format.font = { ...font, size: 15, bold: true };
  sheet.getRange('A2:J2').format.borders = { bottom: {style: 'thin', color: '#274567'} };
  sheet.getRange('A2:J2').format.rowHeight = 30;
}

output.getRange('A3:B3').values = [['查询日', excelDate('2026-11-09')]];
output.getRange('D3:E3').values = [['金额单位', '人民币亿元']];
output.getRange('F3:G3').values = [['时点参照日', excelDate('2026-09-30')]];
output.getRange('B3').setNumberFormat('yyyy-mm-dd');
output.getRange('G3').setNumberFormat('yyyy-mm-dd');
output.getRange('A4').values = [['原表份额数']];
output.getRange('B4').formulas = [[`=COUNTA(A${start}:A${end})`]];
output.getRange('D4').values = [['查到单独规模']];
output.getRange('E4').formulas = [[`=COUNT(D${start}:D${end})`]];
output.getRange('G4').values = [['日期早于三季度末']];
output.getRange('H4').formulas = [[`=COUNTIF(G${start}:G${end},"早于三季度末")`]];
output.getRange('A5').values = [['已匹配但规模缺失']];
output.getRange('B5').formulas = [[`=COUNTIF(F${start}:F${end},"已匹配，规模字段缺失")`]];
output.getRange('D5').values = [['未匹配精确份额']];
output.getRange('E5').formulas = [[`=COUNTIF(F${start}:F${end},"未匹配到精确份额")`]];
output.getRange('G5').values = [['三季度末及以后']];
output.getRange('H5').formulas = [[`=COUNTIF(G${start}:G${end},"三季度末及以后")`]];
output.getRange('A6').values = [['各份额采用晨星最新可得值，数据日期不同。2026-09-30仅用于标识与原表三季度末的时点关系。']];
output.getRange('A7').values = [['金额按晨星指定CNY返回值换算为亿元。缺失值显示n.a.，较早数据保留其原始日期。']];
output.getRange('A6:J7').format.font = { ...font, size: 10, color: '#637084', italic: true };
output.getRange('A8:J8').values = [[
  '证券代码','原表份额名称','原表交易币种','份额净资产\n人民币亿元','净资产日期','查询结果','与三季度末关系','晨星份额名称','晨星份额ID','备注'
]];

source.getRange('A3').values = [['数据源为Morningstar连接器。份额净资产使用OS013（Net Assets - Share Class），日期使用OF00S（Net Assets Date）。']];
source.getRange('A4').values = [['人民币金额由晨星data_tool指定currency=CNY返回。隐含系数为人民币金额÷原币金额，接口未单列汇率日期。']];
source.getRange('A5').values = [['全基金规模OF009及其日期OF010供核对字段层级。同FundId跨币种记录可能存在差异，表内按实际返回值保留。']];
source.getRange('A6').values = [['查询日为2026-11-09。英文份额名与内地销售代码用于匹配，晨星来源链接逐行列示。']];
source.getRange('A7').values = [['OS99B（份额净资产美元字段）补查未增加覆盖。原币中CNH与CNY分别保留，空白表示接口缺失或未匹配。']];
source.getRange('A3:S7').format.font = { ...font, color: '#637084', italic: true };
source.getRange('A8:S8').values = [[
  '原表行号','证券代码','原表份额名称','晨星份额ID','晨星份额名称','晨星基础币种','原币份额净资产\n原币元','人民币份额净资产\n人民币元','份额净资产日期','返回值隐含\n折算系数','全基金规模\n人民币元','全基金规模日期','晨星FundId','Virtual Class','查询结果','匹配说明','晨星来源链接','原表交易币种','补充说明'
]];
const sourceRows = normalized.map((record) => [
  record.row, record.code, record.name, record.morningstar_id ?? null, record.matched_name ?? null,
  record.native_currency, record.native_amount, record.net_assets_cny ?? null, excelDate(record.net_assets_date),
  null, record.fund_size_cny ?? null, excelDate(record.fund_size_date), record.fund_id ?? null,
  record.virtual_class ?? null, record.status, record.match_note ?? null, record.source_url ?? null, record.currency,
  !record.morningstar_id ? '多路径查询未确认精确份额。' : !numeric(record.net_assets_cny) ? 'OS013未返回数值。' : record.net_assets_date < '2026-09-30' ? '晨星仅返回较早数据，参见份额净资产日期。' : null,
]);
source.getRange(`A${start}:S${end}`).values = sourceRows;
source.getRange(`J${start}:J${end}`).formulas = normalized.map((record, index) => {
  const row = start + index;
  return [`=IF(AND(ISNUMBER(G${row}),ISNUMBER(H${row})),IF(G${row}=0,"n.a.",H${row}/G${row}),"n.a.")`];
});
const outputRows = normalized.map((record) => [record.code,record.name,record.currency,null,null,null,null,null,null,
  !record.morningstar_id ? '晨星未确认精确份额。' : !numeric(record.net_assets_cny) ? '已匹配记录，净资产字段无数值。' : record.net_assets_date < '2026-09-30' ? '仅有较早日期的返回值。' : null]);
output.getRange(`A${start}:J${end}`).values = outputRows;
output.getRange(`D${start}:I${end}`).formulas = normalized.map((record, index) => {
  const row = start + index;
  return [
    `=IF(ISNUMBER('晨星底稿'!H${row}),'晨星底稿'!H${row}/100000000,"n.a.")`,
    `=IF(ISNUMBER('晨星底稿'!I${row}),'晨星底稿'!I${row},"n.a.")`,
    `='晨星底稿'!O${row}`,
    `=IF(ISNUMBER(E${row}),IF(E${row}<$G$3,"早于三季度末","三季度末及以后"),"n.a.")`,
    `=IF('晨星底稿'!E${row}="","n.a.",'晨星底稿'!E${row})`,
    `=IF('晨星底稿'!D${row}="","n.a.",'晨星底稿'!D${row})`,
  ];
});
for (const [sheet, lastColumn] of [[output,'J'],[source,'S']]) {
  sheet.getRange(`A8:${lastColumn}8`).format = {
    fill: '#274567', font: { ...font, bold: true, color: '#FFFFFF' },
    horizontalAlignment: 'center', verticalAlignment: 'center', wrapText: true,
    rowHeight: 38,
    borders: { insideVertical: {style: 'thin', color: '#FFFFFF'} },
  };
  const table = sheet.tables.add(`A8:${lastColumn}${end}`, true, sheet === output ? 'ShareClassResults' : 'MorningstarInputs');
  table.style = 'TableStyleMedium2';
  table.showFilterButton = true;
}
output.getRange(`D${start}:D${end}`).setNumberFormat('0.0000;[Red](0.0000);0.0000');
output.getRange(`D${start}:E${end}`).format.horizontalAlignment = 'right';
output.getRange(`E${start}:E${end}`).setNumberFormat('yyyy-mm-dd');
source.getRange(`G${start}:H${end}`).setNumberFormat('#,##0.00;[Red](#,##0.00);0.00');
source.getRange(`K${start}:K${end}`).setNumberFormat('#,##0.00;[Red](#,##0.00);0.00');
source.getRange(`J${start}:J${end}`).setNumberFormat('0.00000000');
source.getRange(`I${start}:I${end}`).setNumberFormat('yyyy-mm-dd');
source.getRange(`L${start}:L${end}`).setNumberFormat('yyyy-mm-dd');
output.getRange(`F${start}:F${end}`).conditionalFormats.add('containsText', {text: '缺失',format: {fill:'#FFF0DD',font:{color:'#8A4D0F'}}});
output.getRange(`F${start}:F${end}`).conditionalFormats.add('containsText', {text: '未匹配',format: {fill:'#FFF0DD',font:{color:'#8A4D0F'}}});
output.getRange(`G${start}:G${end}`).conditionalFormats.add('containsText', {text: '早于',format: {fill:'#FBE8E6',font:{color:'#9A3329'}}});
const outputWidths = {A:18,B:57,C:15,D:21,E:16,F:26,G:25,H:62,I:21,J:50};
const sourceWidths = {A:12,B:18,C:57,D:21,E:62,F:18,G:26,H:26,I:18,J:20,K:27,L:20,M:21,N:17,O:26,P:90,Q:100,R:18,S:65};
for (const [column,width] of Object.entries(outputWidths)) output.getRange(`${column}1:${column}${end}`).format.columnWidth = width;
for (const [column,width] of Object.entries(sourceWidths)) source.getRange(`${column}1:${column}${end}`).format.columnWidth = width;

const savedFirstAmount = source.getRange('H9').values[0][0];
source.getRange('H9').values = [[0]];
workbook.recalculate();
if (output.getRange('D9').values[0][0] !== 0) throw new Error('Zero amount lost in conversion');
source.getRange('H9').values = [[null]];
workbook.recalculate();
if (output.getRange('D9').values[0][0] !== 'n.a.' || output.getRange('E4').values[0][0] !== stats.values - 1) throw new Error('Missing amount/count handling failed');
source.getRange('H9').values = [[savedFirstAmount]];
workbook.recalculate();
console.log('COUNTS', JSON.stringify(stats));
console.log((await workbook.inspect({kind:'table',range:'查询结果!A3:J12',include:'values,formulas',tableMaxRows:10,tableMaxCols:10,maxChars:5500})).ndjson);
console.log((await workbook.inspect({kind:'match',searchTerm:'#REF!|#DIV/0!|#VALUE!|#NAME\\?|#N/A|#NUM!|#NULL!|#SPILL!|#CALC!',options:{useRegex:true,maxResults:30},summary:'Final formula error scan',maxChars:2000})).ndjson);
const outputDir = path.join(root,'outputs','互认基金份额规模_20261109');
await fs.mkdir(outputDir,{recursive:true});
const preview = await workbook.render({sheetName:'查询结果',range:'A1:G17',scale:1.5,format:'png'});
await fs.writeFile(path.join(root,'work','results_preview.png'),new Uint8Array(await preview.arrayBuffer()));
const sourcePreview = await workbook.render({sheetName:'晨星底稿',range:'F8:L17',scale:1.5,format:'png'});
await fs.writeFile(path.join(root,'work','source_preview.png'),new Uint8Array(await sourcePreview.arrayBuffer()));
const xlsx = await SpreadsheetFile.exportXlsx(workbook);
const outputPath = path.join(outputDir,'互认基金_晨星份额净资产_人民币亿元.xlsx');
await xlsx.save(outputPath);
console.log('SAVED',outputPath);
