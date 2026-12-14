# -*- coding: utf-8 -*-
"""05 空主体 645 行地址归一化与聚类；同地址/同电话多主体穷举。
归一化规则：
  1) 剥离括号内联系人：（...）/(...)；去除首尾引号、空白；
  2) 去标点：· ， 。 、 ' " 空格 换行；
  3) 去除重复的省/市/区前缀片段（如“吉林吉林市船营区吉林·吉林市·船营区”→“吉林吉林市船营区”）；
聚类：归一化指纹完全相同归为一簇；再用已知主体（v37 有名称订单）的地址指纹做精确匹配归集。
"""
import sys, io, re, json, os
from collections import defaultdict
import pandas as pd
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
from common import load_db, OUT_DIR, wan

customers, profile, orders, v37 = load_db()
v37["amount"] = pd.to_numeric(v37["amount"], errors="coerce").fillna(0)

PROV = ["黑龙江", "吉林", "辽宁", "内蒙古", "北京", "天津", "河北", "山西", "山东", "河南", "湖北", "湖南",
        "广东", "广西", "海南", "四川", "贵州", "云南", "陕西", "甘肃", "青海", "宁夏", "新疆", "西藏",
        "江苏", "浙江", "安徽", "福建", "江西", "上海", "重庆"]

def norm_address(a):
    if pd.isna(a):
        return ""
    s = str(a)
    s = re.sub(r"[（(][^（）()]*[）)]", "", s)          # 括号联系人
    s = re.sub(r"[\s·，。、'\"“”‘’\-\_/\\]", "", s)
    # 去重复前缀：若串中出现两次同一省名，截到第二次之前
    for p in PROV:
        if s.count(p) >= 2:
            idx = s.find(p, s.find(p) + 1)
            if idx > 0:
                s = s[:idx] + s[idx + len(p):]
    return s

def norm_phone(p):
    if pd.isna(p):
        return ""
    s = str(p).strip()
    return s.split("-")[0]

v37["addr_fp"] = v37["address"].map(norm_address)
v37["phone_base"] = v37["phone"].map(norm_phone)

empty = v37[v37["customer_name"].isna()].copy()
named = v37[v37["customer_name"].notna()].copy()

# 已知主体地址指纹 → 主体名集合
fp2names = defaultdict(set)
for _, r in named.iterrows():
    if r["addr_fp"]:
        fp2names[r["addr_fp"]].add(r["customer_name"])

# 空主体聚类
clusters = defaultdict(lambda: {"rows": 0, "amt": 0.0, "addrs": set(), "matched": set()})
for _, r in empty.iterrows():
    fp = r["addr_fp"]
    c = clusters[fp]
    c["rows"] += 1
    c["amt"] += r["amount"]
    c["addrs"].add(str(r["address"]))
    if fp in fp2names:
        c["matched"] |= fp2names[fp]

total_rows, total_amt = len(empty), empty["amount"].sum()
matched_rows = sum(c["rows"] for c in clusters.values() if c["matched"])
matched_amt = sum(c["amt"] for c in clusters.values() if c["matched"])
unmatched_rows = total_rows - matched_rows
unmatched_amt = total_amt - matched_amt

print("=== 645 空主体地址聚类 ===")
print(f"空主体总行数 {total_rows}，总金额 {wan(total_amt)} 万元")
print(f"归一化后簇数: {len(clusters)}")
print(f"可归集到已知主体: {matched_rows} 行 / {wan(matched_amt)} 万元")
print(f"不可归集: {unmatched_rows} 行 / {wan(unmatched_amt)} 万元")

# 归集明细
match_detail = []
for fp, c in sorted(clusters.items(), key=lambda kv: -kv[1]["amt"]):
    if c["matched"]:
        match_detail.append({"指纹": fp[:60], "行数": c["rows"], "金额_万元": wan(c["amt"]),
                             "匹配主体": " / ".join(sorted(c["matched"]))})
print("\n归集簇(前20):")
for m in match_detail[:20]:
    print(m)

# 同地址多主体（v37 全量，按指纹分组，distinct 名称 ≥2）
addr_groups = named.groupby("addr_fp")["customer_name"].nunique()
multi_addr = addr_groups[addr_groups >= 2]
print("\n=== 同地址多主体组(v37 有名称) ===")
print("组数:", len(multi_addr))
addr_multi_rows = []
for fp, n in multi_addr.items():
    sub = named[named["addr_fp"] == fp]
    names = sorted(sub["customer_name"].unique())
    ids = sorted(sub["cust_id"].dropna().unique().tolist())
    addr_multi_rows.append({"地址指纹": fp, "主体数": n, "主体": " / ".join(names),
                            "cust_id": " / ".join(ids), "行数": len(sub), "金额_万元": wan(sub["amount"].sum())})
for m in addr_multi_rows:
    print(m)

# 同电话多主体
phone_groups = named[named["phone_base"] != ""].groupby("phone_base")["customer_name"].nunique()
multi_phone = phone_groups[phone_groups >= 2]
print("\n=== 同电话多主体组(v37 有名称) ===")
print("组数:", len(multi_phone))
for ph, n in multi_phone.items():
    sub = named[named["phone_base"] == ph]
    print(ph, n, sorted(sub["customer_name"].unique()), len(sub))

# 空主体电话是否与已知主体同号
empty_phone = set(empty["phone_base"]) - {""}
named_phone = set(named["phone_base"]) - {""}
print("\n空主体电话与已知主体重合号码数:", len(empty_phone & named_phone))

out = {
    "empty_cluster": {
        "总行数": total_rows, "总金额_万元": wan(total_amt),
        "簇数": len(clusters),
        "可归集_行数": matched_rows, "可归集_金额_万元": wan(matched_amt),
        "不可归集_行数": unmatched_rows, "不可归集_金额_万元": wan(unmatched_amt),
        "归集簇明细": match_detail,
    },
    "same_addr_multi": addr_multi_rows,
    "same_phone_multi_count": len(multi_phone),
}
with open(os.path.join(OUT_DIR, "address_cluster.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2, default=str)
