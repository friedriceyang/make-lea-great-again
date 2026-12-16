import json, os
m=r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
for f in ["inquiry_collect_20261216.json","public_bid_ledger_20261216.json","cust_inq_match_20261216.json","hot_20261216.json"]:
    p=os.path.join(m,"data",f)
    print("---",f,os.path.exists(p))
    if os.path.exists(p):
        d=json.load(open(p,encoding="utf-8")); print(type(d), list(d.keys())[:15] if isinstance(d,dict) else len(d))
        if isinstance(d,dict):
            for k,v in d.items():
                if isinstance(v,list): print("  list key",k,len(v))
