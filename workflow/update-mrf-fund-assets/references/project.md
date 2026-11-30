# 项目位置与已核资料

工作目录 `/Users/tianhaotiger/Documents/Codex/2026-11-09/zai`。

## 已有数据

- 晨星原清单 `work/mrf_rebuild/export_data.json`，records为完整185类别，按fund_id去重50只。funds字段只含49只活跃基金，不能用它丢掉终止历史。
- 原筛选证据 `work/mrf_rebuild/cn_mrf_evidence.json`、`cn_mrf_request.json`、`cn_mrf_response.json`。
- 2026-11-10实刷 `work/mrf_workflow_20261110/refresh_comparison.json`，185类，无增删。
- 2021—2025原报提取 `work/mrf_history_20261110/{root,amundi,jpm,other}_history.json`。
- 2026年中已选报告 `work/mrf_dates_20261110/{root,amundi,jpm,other}_selected.json`，target_period为2026-06-30。
- 2016—2020新增提取 `work/mrf_history_2016_20261110/{root,amundi,jpm,other}_history.json`。
- 185类内地日期证据 `work/mrf_launch_20261110/{root,amundi,jpm,other}_launch.json`，含精确首售、仅审批、在售上界和年度覆盖判断。
- SAFE完整1994—2025汇率 `work/mrf_fit/fx_safe_history_1994_2025.xlsx`。2026查询快照及参数在 `work/mrf_reports_20261110/fx_all_periods.json`。

## 数据与作者流程

- `work/mrf_history_20261110/normalize_history.py` 将原报统一为reports/classes，先检查脚本实际输入和范围。
- `work/mrf_history_20261110/build_fx_history.py` 按实际期末生成汇率，需涵盖本次所有年份。
- `work/mrf_launch_20261110/apply_mainland_dates.py` 把全球类别原报金额和境内统计采用额分开，继承日期证据。
- `work/mrf_history_20261110/build_workbook.mjs` 和 `work/mrf_launch_20261110/edit_workbook.mjs` 为既有作者入口。2016扩展版的入口以本工作区最新作者文件为准，先查outputs修改时间和相关work目录。
- `work/mrf_launch_20261110/verify_saved.py` 是独立只读QA，可参考但检查计数和范围，不能沿用过期300/1110常数。
- `_rmb_bn` 是项目历史字段名，实际单位人民币亿元，除1e8。

## 特别修订

- 博时PRC A/I人民币及美元四类均2020-04-09内地首售。美元类2021—2025未拆金额仍待核。
- 弘收2X/2XB累积2021-07-05首售，2XG累积2021-07-06，不能用晨星2024日期把它们归零。四个派息类2026-09-29首售。
- 惠理价值P美元2020-06-18、P港元2021-07-23首售。惠理高息P美元2020-06-18。
- 中银亚洲债A7内地首售2023-08-30，2021/22原香港类别资产保留，境内采用0。
- 中银亚洲债C3/C4仅有2025-01-10在售上界，2024香港类别资产不能自动视为境内资产，也不能自动归0。
- 恒生中国企业指数A港元968008，官方2026-04-30仍未内地发售，2021—2025采用0。2026-06-30超出该证据日期，待核。
- 海通H美元仅有2019-04-12审批和2021-12-31已售上界，2020需结合该期报告核实，不因单一上界一律归0。
- 海通2021-03-26新增类别公告明确H美元首售时间另行公告，已补zero_through_date=2021-03-26，足以确认2019/20境内0。
- 亚太新动力968014/15虽2017-12-18内地开售，2018年报PDF26附注9明确2018年初两类在外单位均为零，2017期末0按报告结转证据判断。

## 成果位置

`outputs/MRF历史规模统计_20261110/`。

最新已交付 `MRF基金2016年以来规模统计_内地首售口径.xlsx`。550个基金期间、2035条份额观察，2021以后数值与上版全量比对通过，原生Excel正常打开。初始已交付 `MRF基金2021年以来规模统计_内地首售口径.xlsx` 仍保留。后续选择已完成QA且最新的文件，不覆盖Excel正在打开的文件。

2016—2020新增250个基金期间、925条份额观察。母规模187个期间有值、21个母基金未成立、42个期间未取得有效数值。8条已首售份额金额仍待核，涉及2020惠理价值/高息美元、博时PRC两美元类、汇丰亚洲债/亚洲高收益CAD与EUR四类。11个基金年度暂用3月末，已注明更晚期末报告未取得。

恒生国企2019全类units×NAV合计与母规模差1,022,094.118港元，原报数字已视觉核实，保留近似MRF金额及勾稽待核。既有中银香港股票2022年报取12月30日最后估值日类资产，说明已恢复，金额保持原报。

## 当前扩展版重建入口

当前工作目录均采用 `work/mrf_history_2016_20261110`。以下为已跑通的重建顺序，未来更新先替换/新增经过核验的来源数据，不能只重建旧快照后声称已刷新。

1. `MRF_BUILD_DIR` 指向该目录，运行 `work/mrf_history_20261110/normalize_history.py`，生成原报canonical及完整SAFE期末汇率。
2. `MRF_CANONICAL_INPUT` 指向该目录canonical.json，`MRF_CANONICAL_OUTPUT` 指向canonical_mainland.json，运行 `work/mrf_launch_20261110/apply_mainland_dates.py`。
3. 电子表格作者前按当前要求标记一次操作。以 `MRF_BUILD_DIR` 和 `MRF_OUTPUT_PATH=<work目录>/base_workbook.xlsx` 运行 `work/mrf_history_20261110/build_workbook.mjs`，先重建全部原报公式。
4. 以 `MRF_CANONICAL_PATH=<work目录>/canonical_mainland.json`、`MRF_INPUT_XLSX=<work目录>/base_workbook.xlsx`、`MRF_OUTPUT_PATH=<新交付文件>`，运行 `work/mrf_launch_20261110/edit_workbook.mjs` 应用内地统计、原报保留和日期证据。`MRF_BUILD_DIR` 仍指同一目录。
5. 保存后复核 `work/mrf_history_2016_20261110/verify_saved.py`，独立数据复核 `independent_qa.py`。当前保存后QA为550报告、2035份额，300旧报告及1110旧份额数值保留、公式错误0。更改cohort或年份时检查验证范围。
6. 逐表视觉检查，必要时在原生Excel打开新文件核实。附带inspect.ndjson移回work，仅交付最终xlsx。

最终本次数据SHA256和来源抽核记录在 `independent_qa.json`，保存后文件核对在 `saved_file_qa.json`。原报告组最后一次来源变更后应重跑这些检查。
