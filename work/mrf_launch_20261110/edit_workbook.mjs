import fs from 'node:fs/promises';
import path from 'node:path';
import { FileBlob, SpreadsheetFile } from '@oai/artifact-tool';

const base=process.env.MRF_BUILD_DIR?path.resolve(process.env.MRF_BUILD_DIR):path.dirname(new URL(import.meta.url).pathname);
const originalPath=process.env.MRF_INPUT_XLSX?path.resolve(process.env.MRF_INPUT_XLSX):path.resolve(base,'../../outputs/MRF历史规模统计_20261110/MRF基金2021年以来规模统计.xlsx');
const workbook=await SpreadsheetFile.importXlsx(await FileBlob.load(originalPath));
if(process.env.MRF_READ_ONLY==='1') {
  const overview=await workbook.inspect({kind:'workbook,sheet,table',maxChars:4000,tableMaxRows:2,tableMaxCols:6});
  await fs.writeFile(path.join(base,'original_structure.ndjson'),overview.ndjson);
  const preview=await workbook.render({sheetName:'基金汇总',range:'A1:K15',scale:1.3,format:'png'});
  await fs.writeFile(path.join(base,'original_preview.png'),new Uint8Array(await preview.arrayBuffer()));
  console.log(overview.ndjson);
  process.exit(0);
}
const data=JSON.parse(await fs.readFile(process.env.MRF_CANONICAL_PATH||path.join(base,'canonical.json'),'utf8'));
if(data.reports.some(r=>Math.abs(r.aggregate_deduction_native)>1e-8))throw new Error('A nonzero aggregate adjustment requires an explicit input column');
const summary=workbook.worksheets.getItem('基金汇总');
const reports=workbook.worksheets.getItem('定报底稿');
const detail=workbook.worksheets.getItem('份额底稿');
const fx=workbook.worksheets.getItem('期末汇率');
const start=8,reportEnd=start+data.reports.length-1,detailEnd=start+data.classes.length-1;
const font={name:'Arial',size:10,color:'#243247'};
const formatNumber='#,##0.00;(#,##0.00);0.00';
const formatBillions='#,##0.0000;(#,##0.0000);0.0000';
const date=value=>value?new Date(`${value}T00:00:00Z`):null;
const reportRows=new Map(data.reports.map((r,i)=>[r.report_id,start+i]));
const fxRows=new Map(data.fx.map((r,i)=>[`${r.period_end}|${r.currency}`,start+i]));
const classRows=new Map();
data.classes.forEach((c,i)=>{
  if(!classRows.has(c.report_id))classRows.set(c.report_id,[]);
  classRows.get(c.report_id).push(start+i);
});
function formulas(sheet,column,items) {
  sheet.getRange(`${column}${start}:${column}${start+items.length-1}`).formulas=items.map(x=>[x]);
}
function note(sheet,address,text,limit=130) {
  if(text.length<=limit)return text;
  workbook.notes.add({id:`${sheet.name}:${address}`,target:{cell:{sheetName:sheet.name,sheetId:sheet.sheetId,address}},authorId:'',createdAt:'',body:{plainText:text}});
  return `${text.slice(0,limit-18)}… 完整说明见单元格备注。`;
}
function resetTable(sheet,range,headers) {
  const old=sheet.tables.items[0];
  const settings={name:old.name,style:old.style,showTotals:old.showTotals,showBandedColumns:old.showBandedColumns};
  old.delete();
  sheet.getRangeByIndexes(6,0,1,headers.length).values=[headers];
  const table=sheet.tables.add(range,true,settings.name);
  table.style=settings.style;
  table.showTotals=settings.showTotals;
  table.showBandedColumns=settings.showBandedColumns;
  table.showFilterButton=true;
}
function addedColumns(sheet,from,to,end,widths) {
  sheet.getRange(`${from}7:${to}${end}`).format={font,verticalAlignment:'center'};
  sheet.getRange(`${from}7:${to}7`).format={fill:'#263F5E',font:{...font,color:'#FFFFFF',bold:true},wrapText:true,horizontalAlignment:'center',borders:{insideVertical:{style:'thin',color:'#FFFFFF'}}};
  widths.forEach(([column,width])=>sheet.getRange(`${column}1:${column}${end}`).format.columnWidth=width);
}

const summaryHeaders=summary.getRange('A7:L7').values[0];
summaryHeaders[4]='可得内地MRF资产\n人民币亿元';
summaryHeaders[5]='可得内地MRF占比';
summaryHeaders[7]='有统计值份额数';
summaryHeaders[8]='上市前记0份额数';
summaryHeaders[9]='待核份额数';
resetTable(summary,`A7:L${reportEnd}`,summaryHeaders);
summary.getRange('A5').values=[['按报告实际期末核对内地获批及各份额首售日期。内地首售前记0，上市后缺披露保留待核，已得部分采用小计。']];
summary.getRange('A6').values=[['人民币亿元，CNH名义1:1。原报告类别资产、内地首售日期及0值判断依据保存在份额底稿右侧。']];

const reportHeaders=reports.getRange('A7:AH7').values[0];
reportHeaders[9]='已得MRF统计小计\n人民币亿元';
reportHeaders[10]='采用内地MRF资产\n人民币亿元';
reportHeaders[11]='内地MRF占比';
reportHeaders[14]='有统计值份额数';
reportHeaders[15]='上市前记0份额数';
reportHeaders[16]='待核份额数';
reportHeaders[18]='原报MRF差额\n原币';
reportHeaders[20]='采用调整后差额法';
reportHeaders[33]='原始取数及日期说明';
resetTable(reports,`A7:AH${reportEnd}`,reportHeaders);
reports.getRange('A3').values=[['母基金总净资产沿用原报告。内地MRF采用值按各份额获批及首次销售日期判断，首售前统计0。']];
reports.getRange('A5').values=[['上市前采用0。原报类别资产在份额底稿AC至AE列保留，内地日期及判断见AF至AK列。上市后未披露金额保留待核。']];

const shareHeaders=detail.getRange('A7:AB7').values[0];
shareHeaders[8]='内地MRF统计采用值\n原币';
shareHeaders[9]='统计采用币种';
shareHeaders[12]='本次取数/归零方法';
shareHeaders[13]='本次统计状态';
shareHeaders[17]='内地MRF统计资产\n人民币亿元';
shareHeaders[22]='原始取数说明';
shareHeaders[26]='原报告估值口径';
shareHeaders[27]='原报份额资产日期';
shareHeaders.push('原报类别净资产\n原币','原报资产币种','原报类别净资产\n人民币亿元','内地互认获批日期','份额内地首售日期','内地日期及归零判断','日期证据来源','日期证据PDF页','本次统计判定日','原报人民币/1原币');
addedColumns(detail,'AC','AL',detailEnd,[['AC',24],['AD',12],['AE',24],['AF',17],['AG',17],['AH',110],['AI',100],['AJ',18],['AK',17],['AL',19]]);
resetTable(detail,`A7:AL${detailEnd}`,shareHeaders);
detail.getRange('A4').values=[['内地首售前或获批前的境内MRF采用值记0。报告明确无在外份额也记0，并与报告原始金额分列。']];
detail.getRange('A6').values=[['内地日期依据正式发售、注册及在售文件。获批日、香港类别成立日和内地首次发售日分别处理。']];
for(const column of ['AF','AG','AK'])detail.getRange(`${column}${start}:${column}${detailEnd}`).setNumberFormat('yyyy-mm-dd');
detail.getRange(`AC${start}:AC${detailEnd}`).setNumberFormat(formatNumber);
detail.getRange(`AE${start}:AE${detailEnd}`).setNumberFormat(formatBillions);
detail.getRange(`AL${start}:AL${detailEnd}`).setNumberFormat('0.000000');
detail.getRange(`AH${start}:AJ${detailEnd}`).format.wrapText=true;
detail.getRange(`AC${start}:AD${detailEnd}`).format.font={...font,color:'#185ABD'};
detail.getRange(`AE${start}:AE${detailEnd}`).format.font={...font,color:'#00804A'};

detail.getRange(`AC${start}:AL${detailEnd}`).values=data.classes.map((c,i)=>[
  c.original_assets_native,c.original_asset_currency,null,date(c.mainland_approval_date),date(c.mainland_launch_date),
  note(detail,`AH${start+i}`,c.listing_note),c.listing_source_url,c.listing_source_page,date(c.listing_evaluation_date),null,
]);
detail.getRange(`I${start}:J${detailEnd}`).values=data.classes.map(c=>[c.assets_native,c.asset_currency]);
detail.getRange(`M${start}:N${detailEnd}`).values=data.classes.map(c=>[c.method,c.status]);
data.classes.forEach((c,i)=>{
  const row=start+i;
  if(c.kind==='近似测算'&&c.assets_native!==null&&c.units!==null&&c.nav!==null)detail.getRange(`I${row}`).formulas=[[`=K${row}*L${row}`]];
});
formulas(detail,'Q',data.classes.map(c=>{const fr=fxRows.get(`${c.period_end}|${c.asset_currency}`);return c.statistical_zero?'=1':fr?`='期末汇率'!D${fr}`:'="n.a."';}));
formulas(detail,'R',data.classes.map((c,i)=>{const row=start+i;return`=IF(AND(ISNUMBER(I${row}),ISNUMBER(Q${row})),I${row}*Q${row}/100000000,"n.a.")`;}));
formulas(detail,'AL',data.classes.map(c=>{const fr=fxRows.get(`${c.period_end}|${c.original_asset_currency}`);return fr?`='期末汇率'!D${fr}`:'="n.a."';}));
formulas(detail,'AE',data.classes.map((c,i)=>{const row=start+i;return`=IF(AND(ISNUMBER(AC${row}),ISNUMBER(AL${row})),AC${row}*AL${row}/100000000,"n.a.")`;}));
formulas(detail,'T',data.classes.map((c,i)=>{const row=start+i;return`=IF(AND(ISNUMBER(S${row}),ISNUMBER(AL${row})),S${row}*AL${row}/100000000,"n.a.")`;}));

reports.getRange(`U${start}:U${reportEnd}`).values=data.reports.map(r=>[r.aggregate_override_native===null?0:1]);
formulas(reports,'S',data.reports.map((r,i)=>{const row=start+i;return`=IF(AND(ISNUMBER(F${row}),ISNUMBER(R${row})),F${row}-R${row},"n.a.")`;}));
formulas(reports,'O',data.reports.map(r=>{const rows=classRows.get(r.report_id);return`=COUNT('份额底稿'!I${rows[0]}:I${rows.at(-1)})`;}));
formulas(reports,'P',data.reports.map(r=>{const rows=classRows.get(r.report_id);return`=COUNTIF('份额底稿'!N${rows[0]}:N${rows.at(-1)},"内地首售前，统计0")+COUNTIF('份额底稿'!N${rows[0]}:N${rows.at(-1)},"内地获批前，统计0")+COUNTIF('份额底稿'!N${rows[0]}:N${rows.at(-1)},"内地尚未发售，统计0")+COUNTIF('份额底稿'!N${rows[0]}:N${rows.at(-1)},"公告确认尚未内地发售，统计0")+COUNTIF('份额底稿'!N${rows[0]}:N${rows.at(-1)},"母基金尚未成立，内地统计0")`;}));
formulas(reports,'Q',data.reports.map((r,i)=>{const row=start+i;const rows=classRows.get(r.report_id);return`=N${row}-O${row}-COUNTIF('份额底稿'!N${rows[0]}:N${rows.at(-1)},"基金终止，不适用")`;}));
formulas(reports,'J',data.reports.map((r,i)=>{const row=start+i;const rows=classRows.get(r.report_id),lo=rows[0],hi=rows.at(-1);return`=IF(O${row}>0,IF(COUNT('份额底稿'!R${lo}:R${hi})=O${row},SUM('份额底稿'!R${lo}:R${hi}),"n.a."),"n.a.")`;}));
formulas(reports,'K',data.reports.map((r,i)=>{const row=start+i;return`=IF(U${row}=1,IF(AND(ISNUMBER(S${row}),ISNUMBER(V${row})),S${row}*V${row}/100000000,"n.a."),J${row})`;}));
formulas(reports,'M',data.reports.map((r,i)=>{
  const row=start+i,rows=classRows.get(r.report_id),lo=rows[0],hi=rows.at(-1);
  const completeLabel=r.coverage.replaceAll('"','');
  const zeroAndEstimate=r.coverage.includes('近似')?'完整，含首售前0及近似测算':'完整，含首售前统计0';
  const coverage=r.terminated||r.pre_fund?`"${completeLabel}"`:`IF(U${row}=1,"差额法合计完整，已按内地首售调整",IF(O${row}=N${row},IF(P${row}=N${row},"全部内地首售前，统计0",IF(P${row}>0,"${zeroAndEstimate}","${r.uses_partial_subtotal?'完整可得':completeLabel}")),IF(O${row}>0,"已得"&O${row}&"/"&N${row}&"类统计值，含"&P${row}&"类上市前0，另"&Q${row}&"类待核","内地已首售或日期待核，规模未取得")))`;
  return`=IF(AND(O${row}>0,COUNT('份额底稿'!R${lo}:R${hi})<O${row}),"换算汇率缺失",${coverage})`;
}));

formulas(summary,'K',data.reports.map(r=>{
  const rr=reportRows.get(r.report_id);
  const fallback=r.year===2026&&r.period_end&&r.period_end!=='2026-06-30'?(r.all_pre_mainland_zero?'日期回退，实际期末仍在首售前。':'日期回退。'):'';
  const noReport=!r.period_end&&r.mrf_selected_rmb_bn===0?'。原财报未取得，0由未上市/未成立证据确认':'';
  const totalGap=r.total_native===null&&!r.terminated?'。母基金总额未取得':'';
  const reconIssue=r.reconciliation.status==='outside_rounding_bound'||String(r.reconciliation.status||'').includes('差额保留');
  const recon=reconIssue&&r.mrf_selected_rmb_bn>0?'。原报全类勾稽待核，采用近似值':'';
  const indexed=r.source_notes.includes('搜索索引')?'。母总仅官网索引核验':'';
  const laterReport=r.latest_within_year_verified===false?'。当年更晚期末报告未取得':'';
  const assetDates=[...new Set(data.classes.filter(c=>c.report_id===r.report_id&&c.assets_native!==null&&c.assets_date&&c.assets_date!==r.period_end).map(c=>c.assets_date))];
  const assetDateNote=assetDates.length?`。部分份额资产日${assetDates.join('、')}，详见底稿`:'';
  return`="${fallback}"&'定报底稿'!M${rr}&"${noReport}${totalGap}${recon}${indexed}${laterReport}${assetDateNote}"`;
}));

// Exercise zero, missing amount and missing FX paths in the edited workbook.
function close(actual,expected,label) {
  if(expected===null){if(actual!=='n.a.'&&actual!==null)throw new Error(`${label} expected unavailable, got ${actual}`);}
  else if(typeof actual!=='number'||Math.abs(actual-expected)>Math.max(1e-8,Math.abs(expected)*1e-10))throw new Error(`${label} expected ${expected}, got ${actual}`);
}
const testReport=data.reports.find(r=>r.fund_id==='FS0000D17Z'&&r.year===2025);
const testIndex=data.classes.findIndex(c=>c.report_id===testReport.report_id&&c.sec_id==='F0000186X9');
const input=start+testIndex,rr=reportRows.get(testReport.report_id),old=detail.getRange(`I${input}`).values[0][0];
detail.getRange(`I${input}`).values=[[null]];
close(reports.getRange(`K${rr}`).values[0][0],testReport.mrf_selected_rmb_bn-data.classes[testIndex].assets_rmb_bn,'blank amount subtotal');
detail.getRange(`I${input}`).values=[[0]];
close(detail.getRange(`R${input}`).values[0][0],0,'zero amount');
detail.getRange(`I${input}`).values=[[old]];
const fr=fxRows.get('2025-12-31|USD'),oldFx=fx.getRange(`E${fr}`).values[0][0];
fx.getRange(`E${fr}`).values=[[null]];
close(reports.getRange(`K${rr}`).values[0][0],null,'blank FX MRF');
fx.getRange(`E${fr}`).values=[[oldFx*1.01]];
close(reports.getRange(`K${rr}`).values[0][0],testReport.mrf_selected_rmb_bn*1.01,'FX live change');
fx.getRange(`E${fr}`).values=[[oldFx]];
workbook.recalculate();

for(const [i,r]of data.reports.entries()){
  const row=start+i;
  for(const[column,key]of[['I','total_rmb_bn'],['J','mrf_subtotal_rmb_bn'],['K','mrf_selected_rmb_bn'],['L','mrf_ratio'],['O','amount_count'],['P','not_issued_count'],['Q','unknown_count']])close(reports.getRange(`${column}${row}`).values[0][0],r[key],`${r.report_id} report ${column}`);
  for(const[column,key]of[['D','total_rmb_bn'],['E','mrf_selected_rmb_bn'],['F','mrf_ratio'],['H','amount_count'],['I','not_issued_count'],['J','unknown_count']])close(summary.getRange(`${column}${row}`).values[0][0],r[key],`${r.report_id} summary ${column}`);
}
for(const[i,c]of data.classes.entries()){
  close(detail.getRange(`R${start+i}`).values[0][0],c.assets_rmb_bn,`${c.report_id} ${c.sec_id}`);
  close(detail.getRange(`AE${start+i}`).values[0][0],c.original_assets_rmb_bn,`${c.report_id} ${c.sec_id} original`);
}
const errors=await workbook.inspect({kind:'match',searchTerm:'#REF!|#DIV/0!|#VALUE!|#NAME\\?|#N/A|#NUM!|#NULL!|#SPILL!|#CALC!',options:{useRegex:true,maxResults:40},maxChars:4000,summary:'post revision formula scan'});
await fs.writeFile(path.join(base,'formula_scan.ndjson'),errors.ndjson);
for(const[sheetName,range,name]of[
  ['基金汇总','A1:K15','summary_preview.png'],['定报底稿','I7:Q14','report_calculations_preview.png'],['定报底稿','R7:AH12','report_adjustments_preview.png'],['份额底稿','I7:T16','shares_preview.png'],['份额底稿','AC7:AL14','launch_evidence_preview.png'],
]){
  const preview=await workbook.render({sheetName,range,scale:1.3,format:'png'});
  await fs.writeFile(path.join(base,name),new Uint8Array(await preview.arrayBuffer()));
}
const outputPath=process.env.MRF_OUTPUT_PATH?path.resolve(process.env.MRF_OUTPUT_PATH):path.resolve(base,'../../outputs/MRF历史规模统计_20261110/MRF基金2021年以来规模统计_内地首售口径.xlsx');
const output=await SpreadsheetFile.exportXlsx(workbook);
await output.save(outputPath);
await fs.writeFile(path.join(base,'workbook_qa.json'),JSON.stringify({outputPath,reports:data.reports.length,classes:data.classes.length,stats:data.stats,formulaScan:errors.ndjson,inputTests:['zero amount','blank amount partial subtotal','blank FX unavailable','FX live change']},null,2));
console.log(JSON.stringify({outputPath,stats:data.stats,formulaScan:errors.ndjson},null,2));
