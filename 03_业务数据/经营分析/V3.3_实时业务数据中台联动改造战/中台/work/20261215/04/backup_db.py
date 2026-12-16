# -*- coding: utf-8 -*-
# 备份 ops.db 到 data/backups（字节级副本），记录大小与 SHA256；备份不入库、不进 git。
import os, shutil, hashlib, json, datetime, sqlite3

ZT = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
src = os.path.join(ZT, "data", "ops.db")
bak_dir = os.path.join(ZT, "data", "backups")
os.makedirs(bak_dir, exist_ok=True)
ts = datetime.datetime.now().strftime("%H%M%S")
dst = os.path.join(bak_dir, "ops.db.bak_20261215_" + ts)

def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()

shutil.copy2(src, dst)

def db_stats(path):
    con = sqlite3.connect(path)
    cur = con.cursor()
    n = cur.execute("select count(*) from v37_orders").fetchone()[0]
    s = cur.execute("select round(sum(amount),2) from v37_orders").fetchone()[0]
    m = cur.execute("select max(order_date) from v37_orders").fetchone()[0]
    ns = cur.execute("select count(*) from audit_log").fetchone()[0]
    con.close()
    return {"orders": n, "amount_sum": round(s, 2), "max_date": m, "audit": ns}

src_stat = db_stats(src)
dst_stat = db_stats(dst)
size = os.path.getsize(dst)
src_size = os.path.getsize(src)
src_hash = sha256_file(src)
dst_hash = sha256_file(dst)
manifest = {
    "source": src,
    "backup": dst,
    "source_size": src_size,
    "backup_size": size,
    "source_sha256": src_hash,
    "backup_sha256": dst_hash,
    "hash_match": src_hash == dst_hash,
    "content_check": {"source": src_stat, "backup": dst_stat, "match": src_stat == dst_stat},
    "backed_up_at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
}
out = os.path.join(ZT, "work", "20261215", "04", "backup_manifest_20261215.json")
json.dump(manifest, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(json.dumps(manifest, ensure_ascii=False, indent=2))
