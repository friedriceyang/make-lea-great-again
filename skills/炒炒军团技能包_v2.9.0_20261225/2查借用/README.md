# SKU 归属查询技能（京东借用视角）v2.9.0

> 发 SKU 给 AI 助手，几秒回你 **深色 HTML 归属表 + 可复制文本 + 加库存清单表格**：谁的主人、归我/归他、本人有没有借用单。
> 每次查询独立，不维护台账。

## 安装（4 步）
1. 装依赖：`pip install requests openpyxl`
2. 把 `config.example.json` 复制为 `config.json`，填 `my_name`（你的业务员名）和 G采通账号
3. 准备 cookie（见下方「登录 / cookie」），写入本包根目录 `.session.json`
4. `python install.py [Tango技能目录]` → 重启 Tango
   - 不传目录时自动查找 `%USERPROFILE%\.tango\<工作区>\skills`
   - 脚本会把 `SKILL.md` 中的 `<SCRIPTS>` 替换为本机 `scripts/` 的绝对路径

## 怎么用
对话框直接说：
- `查SKU 100313421812 100250356734`
- 直接贴 SKU 截图（AI 会 OCR）

也可以直接跑脚本：
```
python scripts\sku_query.py <SKU...>   # 深色 HTML 归属表 + 文字摘要
python scripts\sku_text.py  <SKU...>   # 可复制纯文本 TXT（客户直接粘贴）
python scripts\sku_xlsx.py  <SKU...>   # 加库存_SKU清单.xlsx
```

## 固定输出（HTML + 文本 + 表格，每次都给）
| 产物 | 文件名 | 说明 |
|---|---|---|
| HTML 归属表 | `SKU归属表_<n>个_<时间>.html` | 深色科技风单文件表格，含商品品牌列，行底色与状态同色 |
| 文本 | `SKU归属文本_<n>个_<时间>.txt` | 纯文本，按 SKU 分段（商品全名/店铺/挂网价/归属/状态），客户可直接复制转发 |
| 表格 | `加库存_SKU清单_<n>个_<时间>.xlsx` | `Sheet1`：SKU/数量/店铺/已借用无借用（数量留空待填）<br>`明细`：SKU/店铺/SKU主人/所属SI/挂网价/已借用无借用/分类 |

表格样式：深蓝表头(1A3A78)白字加粗 + 细边框，整行底色：
红 = 归属他人无借用 ｜ 黄 = 无正式报备仅本人借用 ｜ 绿 = 归属他人本人已借用 / 归属本人 ｜ 灰 = 无记录

默认输出到 `D:\MLGA`，可在脚本的 `out_dir` 参数或 `run(out_dir=...)` 改路径。

## 四种状态
| 状态 | 颜色 | 含义 |
|---|---|---|
| 归我·直接用 | 🟢 | 正式报备归你 |
| 归他·有借用 | 🟢 | 不是你的，但你发过 JDJY 借用单（单号+日期列出；审批是否通过请在企微确认） |
| 归他·无借用 | 🟡 | 不是你的，你也没借过 → 需申请借用 |
| 无记录 | ⚪ | G采通查不到，核对 SKU |

## 判定规则
- JDJY 开头 = 借用单，不参与主人判定；JD 开头 = 正式报备
- 主人 = 正式报备单上的业务员
- **脚本不判断审批是否通过**（G采通接口无此数据），只列出本人借用单号供你在企微核对
- 只报挂网价

## 登录 / cookie
G采通 CAS 登录对脚本有风控，优先用 cookie：浏览器登录 g3-manage.tlwok.com → F12 控制台 `copy(document.cookie)`，
把 token 写入本包根目录 `.session.json`：
```json
{"g3-manage.tlwok.com": {"token": "xxx", "xn_dvid_wo_1000": "xxx", "xn_sid_wo_1000": "xxx"}}
```
cookie 过期后接口返回非 JSON，重新取一次即可。

## 注意
- `config.json` 和 `.session.json` 含个人信息，**不要随包分发**；本压缩包已排除这两个文件
- 字体默认 `C:/Windows/Fonts/msyh.ttc`，非 Windows 环境请在 `config.json` 改 `font_path`
