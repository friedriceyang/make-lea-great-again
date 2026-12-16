# -*- coding: utf-8 -*-
# 只读核查本机技能配置是否齐备；不打印用户名/密码/token/cookie 任何敏感值。
import json, os, sys, socket

CFG = r"D:\MLGA\extracted_package\user_skills\g3-sale-order-export\config\account.json"
out = {}
out["config_exists"] = os.path.exists(CFG)
if out["config_exists"]:
    with open(CFG, "r", encoding="utf-8") as f:
        cfg = json.load(f)
    out["keys"] = sorted(cfg.keys())
    for k, v in cfg.items():
        if isinstance(v, str):
            out[k + "_present"] = bool(v.strip())
        else:
            out[k + "_type"] = type(v).__name__
    # 站点主机（非敏感）
    host = None
    for k in ("site", "url", "baseUrl", "host"):
        if k in cfg and isinstance(cfg[k], str):
            host = cfg[k]
            break
    out["site_raw_present"] = bool(host)

# 网络可达性（仅 TCP/HTTPS 连通性探测，不带凭据、不登录）
for host in ("g3-manage.tlwok.com",):
    try:
        ip = socket.gethostbyname(host)
        out["dns_" + host] = ip
    except Exception as e:
        out["dns_" + host] = "FAIL:" + type(e).__name__
    try:
        s = socket.create_connection((host, 443), timeout=6)
        s.close()
        out["tcp443_" + host] = "open"
    except Exception as e:
        out["tcp443_" + host] = "FAIL:" + type(e).__name__

print(json.dumps(out, ensure_ascii=False, indent=2))
