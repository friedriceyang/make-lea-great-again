import io, sys, os
from playwright.sync_api import sync_playwright
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
URL = 'http://127.0.0.1:8899/nightcity/dist/index.html'
SHOT = r'D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\nightcity\verify'
CHROME = r'C:\Users\LEA\AppData\Local\ms-playwright\chromium-1255\chrome-win64\chrome.exe'
with sync_playwright() as p:
    br = p.chromium.launch(headless=True, executable_path=CHROME)
    pg = br.new_page(viewport={'width': 1440, 'height': 1000})
    pg.goto(URL, wait_until='networkidle')
    pg.wait_for_timeout(800)
    pg.eval_on_selector('#msvg', 'el=>el.scrollIntoView({block:"center"})')
    pg.wait_for_timeout(300)
    pg.screenshot(path=os.path.join(SHOT, 'map_before.png'))
    # 取地图上实际 fill 颜色分布
    fills = pg.eval_on_selector_all('#msvg path', 'els=>els.map(e=>e.getAttribute("fill"))')
    from collections import Counter
    print(Counter(fills))
    br.close()
