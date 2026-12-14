# -*- coding: utf-8 -*-
import sqlite3
DB = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db"
NOW = "2026-11-29 14:10:00"
con = sqlite3.connect(DB); cur = con.cursor()

before_total = cur.execute("SELECT COUNT(*) FROM action_pool").fetchone()[0]
before_active = cur.execute("SELECT COUNT(*) FROM action_pool WHERE status='内部研究待验证'").fetchone()[0]

# 主记录：合并双批证据，保留关联来源；被合并记录：标记关联主记录，原始字段不覆盖
masters = [
    # 主记录 pool_id, 客户, 并入的关联 pool_id, 关联来源描述, 合并证据, 合并假设, 优先级
    ("POOL-V37-003","B3703-HLA462","POOL-V36-005",
     "V3.2首批10户行动卡 + V3.6历史采购复核批次",
     "【主库口径 V36】82笔/复购81/13.73万，G采通13.73，黑龙江/未知（名称推断待核）；【财年JD口径 V37】183单/564,032元，复印纸7行，居家92/3C数码90/工业品77；两口径数据源不同，金额差异待P-02/P-03核验",
     "头部客户品类深耕+防流失；纸品复购与规格补齐为具体切入点；代运营/军需/办公/撮合为泛交叉假设（内部假设，待客户确认）",
     "P1"),
    ("POOL-V37-005","B3797-YNA570","POOL-V36-001",
     "V3.2首批10户行动卡 + V3.6历史采购复核批次",
     "【主库口径 V36】87笔/复购86/39.04万，G采通38.41/后保办公0.63，云南/未知（名称推断待核）；【财年JD口径 V37】55单/166,726元，复印纸1行（得力珊瑚海A4 70g），居家36/户外11/3C数码11",
     "纸品复购承接与天章复印纸规格（A4/A3/克重/包箱）补齐；代运营/军需/撮合/资质授权为泛交叉假设（待客户确认与库存报价核验）",
     "P1"),
    ("POOL-V37-001","B4053-HNA467","POOL-V36-006",
     "V3.6战线一商品机会候选重筛批次",
     "【主库口径 V36】23笔/复购22/4.38万，G采通4.38，湖南长沙（名称推断待核），近期沉默；【财年JD口径 V37】30单/1,006,774元，复印纸0行，3C数码16/居家11/户外10；两口径金额差异显著，待数据源核验",
     "头部客户品类深耕+防流失；多品类分销维护粘性；无纸品历史，纸品交叉为待验证假设",
     "P1"),
]

for mid, cid, aid, asrc, ev, hyp, pri in masters:
    row = cur.execute("SELECT opp_source,evidence,hypothesis,priority,status FROM action_pool WHERE pool_id=?", (mid,)).fetchone()
    if row is None:
        print("MISSING master", mid); continue
    cur.execute("""UPDATE action_pool SET opp_source=?, evidence=?, hypothesis=?, priority=?, status='内部研究待验证', updated_at=? WHERE pool_id=?""",
                (f"V3.7 财年订单画像（主记录）；关联来源 {aid}（{asrc}）", ev, hyp, pri, NOW, mid))
    cur.execute("""INSERT INTO audit_log(record_id,table_name,change_type,before_summary,after_summary,role,task,changed_at,basis) VALUES(?,?,?,?,?,?,?,?,?)""",
                (mid,"action_pool","UPDATE",
                 f"source={row[0]};priority={row[3]};status={row[4]}",
                 f"主记录合并双批证据；关联{aid};priority={pri}",
                 "05杨炒锅","V5商机池治理",NOW,"同一客户同一存量机会双批次重复观察，合并主记录保留来源证据"))

    # 被合并记录
    arow = cur.execute("SELECT status,next_action FROM action_pool WHERE pool_id=?", (aid,)).fetchone()
    if arow and arow[0] != "已合并·关联主记录":
        cur.execute("""UPDATE action_pool SET status='已合并·关联主记录', next_action=?, updated_at=? WHERE pool_id=?""",
                    (f"已并入主记录 {mid}（{cid}）；原始记录与审计信息保留，不计入活跃商机数量；不重复创建任务卡", NOW, aid))
        cur.execute("""INSERT INTO audit_log(record_id,table_name,change_type,before_summary,after_summary,role,task,changed_at,basis) VALUES(?,?,?,?,?,?,?,?,?)""",
                    (aid,"action_pool","UPDATE",
                     f"status={arow[0]};next_action={arow[1]}",
                     f"已合并关联主记录 {mid}；物理保留原始行",
                     "05杨炒锅","V5商机池治理",NOW,"重复观察记录关联化，不删除原始记录与历史状态"))

con.commit()

after_total = cur.execute("SELECT COUNT(*) FROM action_pool").fetchone()[0]
after_active = cur.execute("SELECT COUNT(*) FROM action_pool WHERE status='内部研究待验证'").fetchone()[0]
after_merged = cur.execute("SELECT COUNT(*) FROM action_pool WHERE status='已合并·关联主记录'").fetchone()[0]
print(f"before total={before_total} active={before_active}")
print(f"after  total={after_total} active={after_active} merged={after_merged}")
print("\n== 治理后相关记录 ==")
for r in cur.execute("SELECT pool_id,cust_id,priority,status,opp_source FROM action_pool WHERE cust_id IN ('B3703-HLA462','B3797-YNA570','B4053-HNA467') ORDER BY cust_id,pool_id").fetchall():
    print(tuple(r))
con.close()
