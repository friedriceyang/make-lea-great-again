# -*- coding: utf-8 -*-
"""抓取 2026-12-25 晨扫候选公告原文，保存纯文本与索引。"""
import os, re, json, urllib.request, concurrent.futures
from html import unescape

WORK = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\work\20261225\01"
PAGES = os.path.join(WORK, "pages")
os.makedirs(PAGES, exist_ok=True)

ITEMS = [
 ("p01", "深圳外国语学校坪山学校教室与办公家具采购项目（A）", "深圳外国语学校坪山学校", "广东", "深圳", "http://www.ccgp.gov.cn/cggg/dfgg/gkzb/202612/t20261224_27943079.htm"),
 ("p02", "深圳外国语学校坪山学校教工宿舍和学校餐厅家具采购项目（A）", "深圳外国语学校坪山学校", "广东", "深圳", "http://www.ccgp.gov.cn/cggg/dfgg/gkzb/202612/t20261224_27943078.htm"),
 ("p03", "2026-2027年管委会各部门印刷耗材采购", "漳州招商局经济技术开发区管理委员会办公室", "福建", "漳州", "http://www.ccgp.gov.cn/cggg/dfgg/jzxtpgg/202612/t20261224_27942910.htm"),
 ("p04", "师宗县教育体育局各学校智慧黑板一体机及学生电脑采购项目（二次）", "师宗县教育体育局", "云南", "曲靖", "http://www.ccgp.gov.cn/cggg/dfgg/gkzb/202612/t20261224_27942841.htm"),
 ("p05", "大湾区大学（滨海湾校区）一期学生宿舍家具采购项目", "大湾区大学", "广东", "东莞", "http://www.ccgp.gov.cn/cggg/dfgg/gkzb/202612/t20261224_27942742.htm"),
 ("p06", "鹰潭市余江区看守所空调办公家具厨房设备采购项目", "鹰潭市公安局余江分局", "江西", "鹰潭", "http://www.ccgp.gov.cn/cggg/dfgg/jzxtpgg/202612/t20261224_27942083.htm"),
 ("p07", "四川省公安厅LED显示屏项目", "四川省公安厅", "四川", "成都", "http://www.ccgp.gov.cn/cggg/dfgg/gkzb/202612/t20261224_27942045.htm"),
 ("p08", "耀州区高级职业中学智慧图书馆建设（图书档案设备）", "铜川市耀州区高级职业中学", "陕西", "铜川", "http://www.ccgp.gov.cn/cggg/dfgg/gkzb/202612/t20261224_27942025.htm"),
 ("p09", "中国地质大学（武汉）学生宿舍家具更换（五期）（南望山校区学二组团家具采购）", "中国地质大学（武汉）", "湖北", "武汉", "http://www.ccgp.gov.cn/cggg/zygg/gkzb/202612/t20261224_27941902.htm"),
 ("p10", "GZ2026-X004宁都县人民检察院采购办公电脑", "宁都县人民检察院", "江西", "赣州", "http://www.ccgp.gov.cn/cggg/dfgg/xjgg/202612/t20261224_27941054.htm"),
 ("p11", "来凤县中医医院医养结合能力提升采购项目－家具", "来凤县中医医院", "湖北", "恩施", "http://www.ccgp.gov.cn/cggg/dfgg/xjgg/202612/t20261224_27941046.htm"),
 ("p12", "新郑市消防救援大队日杂、办公用品定点供应商项目", "新郑市消防救援大队", "河南", "郑州", "http://www.ccgp.gov.cn/cggg/zygg/jzxcs/202612/t20261224_27940859.htm"),
 ("p13", "贵州师大附中86寸电容教学触控一体机及配套设备采购项目（二次）", "贵州师范大学附属中学", "贵州", "贵阳", "http://www.ccgp.gov.cn/cggg/dfgg/jzxtpgg/202612/t20261224_27940945.htm"),
 ("p14", "重庆市荣昌中学校采购教学、实验用桌（RCQ26A00965）框架协议二次竞价", "重庆市荣昌中学校", "重庆", "重庆", "http://www.ccgp.gov.cn/cggg/dfgg/xjgg/202612/t20261224_27940388.htm"),
 ("p15", "王家学校改善办学条件办公设备购置（第二次）", "盘锦市大洼区王家街道办事处", "辽宁", "盘锦", "http://www.ccgp.gov.cn/cggg/dfgg/xjgg/202612/t20261224_27940178.htm"),
 ("p16", "雅安市人民医院办公耗材采购项目", "雅安市人民医院", "四川", "雅安", "http://www.ccgp.gov.cn/cggg/dfgg/xjgg/202612/t20261224_27940103.htm"),
 ("p17", "黔江区城南小学校计算机教室设备采购(QIJ26A00809)", "重庆市黔江区城南中心小学校", "重庆", "重庆", "http://www.ccgp.gov.cn/cggg/dfgg/xjgg/202612/t20261224_27939867.htm"),
 ("p18", "江西工业技工学校电脑采购项目", "江西工业技工学校", "江西", "南昌", "http://www.ccgp.gov.cn/cggg/dfgg/xjgg/202612/t20261224_27937377.htm"),
 ("p19", "平果市第十三小学学生架床采购项目", "平果市教育局", "广西", "百色", "http://www.ccgp.gov.cn/cggg/dfgg/jzxtpgg/202612/t20261224_27937276.htm"),
 ("p20", "中华人民共和国台山出入境边防检查站2027年生活用品集中采购项目", "中华人民共和国台山出入境边防检查站", "广东", "江门", "http://www.ccgp.gov.cn/cggg/zygg/jzxtpgg/202612/t20261224_27936814.htm"),
 ("p21", "重庆市公安局采购复印纸（CQS26A05656）框架协议二次竞价", "重庆市公安局", "重庆", "重庆", "http://www.ccgp.gov.cn/cggg/dfgg/xjgg/202612/t20261224_27936337.htm"),
]

def fetch(item):
    pid, title, buyer, prov, city, url = item
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"})
    h = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "ignore")
    h = re.sub(r"<script.*?</script>|<style.*?</style>", "", h, flags=re.S | re.I)
    t = re.sub(r"<[^>]+>", "\n", h)
    t = unescape(t)
    t = "\n".join(x.strip() for x in t.splitlines() if x.strip())
    open(os.path.join(PAGES, pid + ".txt"), "w", encoding="utf-8").write(url + "\n" + t)
    return {"page": pid, "url": url, "title": title, "buyer": buyer, "province": prov, "city": city, "text_len": len(t)}

with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:
    res = list(ex.map(fetch, ITEMS))
json.dump({x["page"]: x for x in res}, open(os.path.join(PAGES, "fetch_index.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("fetched", len(res), "pages")
for x in res:
    print(x["page"], x["text_len"], x["url"])