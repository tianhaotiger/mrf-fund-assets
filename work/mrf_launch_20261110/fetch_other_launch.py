from pathlib import Path
import sys
sys.path.insert(0,'work/mrf_history_20261110')
import fetch_other_history as h
h.B=Path('work/mrf_launch_20261110/sources/other');h.B.mkdir(parents=True,exist_ok=True)
fetch=h.fetch;batch=h.batch
if __name__=='__main__':
 batch([('chinaamc_rmbig_launch','https://www.chinaamc.com/upload/resources/file/2026/05/06/7944ba609f854177930bfa1857d77acb.pdf'),('income_launch2021','https://www.fsfund.com/webimages/upload2012/2021/07/01/弘收高收益波幅管理债券基金-基金份额发售公告_Llinks clean 20210630.pdf'),('income_usdlaunch2021','https://www.fsfund.com/webimages/upload2012/2021/07/01/弘收高收益波幅管理债券基金-2XA类(累积)份额(美元)及2XG类(累积)份额(美元对冲)基金份额发售公告_Llinks clean 20210....pdf')])
