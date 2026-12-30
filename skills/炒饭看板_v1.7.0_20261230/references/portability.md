# 换机器 / 换 agent 平台部署与开机自启

## 一、这个 skill 依赖什么、不依赖什么

**自带（拷 skill 就有）**：SKILL.md、references、6 个脚本（2 个 ps1 + 4 个 py）。
**需随包带走**：中台目录本体 —— 里面既有数据也有业务脚本，缺一样就跑不起来。

```
<中台根>\
├─ data\ops.db                 唯一可信源（2.4MB，含客户/订单/商机全部台账）
├─ data\*.json                 台账（inquiry_collect_*、cust_inq_match_*、strategy/roster）
├─ lib\store.py                写库 API + 快照导出
├─ scripts\                    export / build / verify / render / refresh_inquiry_daily
├─ nightcity\src\template.html 模板（三占位符必须齐）
├─ nightcity\src\china-map.json
├─ reports\                    历史归档
└─ serve.py                    8899 服务（旧夜之城，仅内部验收；对外看板为 D:\MLGA\lea-command 的销售指挥台 V9.1 :8900）
```

**不依赖**：豆包办公的运行环境、固定 Python 路径、固定盘符、Git（Git 只用于留痕）。
Python 只用标准库（`sqlite3`/`json`/`urllib`/`socket`），无第三方包。

## 二、换机器部署步骤

**推荐：一条命令**

```powershell
powershell -ExecutionPolicy Bypass -File <skill>\scripts\deploy.ps1 -Source "<中台包.zip|目录>" -Root "<新中台根>"
```

它把下面 ①–④ 全做了，并在第 2 步强制校验 `ops.db`（缺就 FAIL，不产出半套环境）。

**手工三步**

```powershell
# ① 拷贝：整个中台目录搬走（backup、*.gz、nightcity\verify、reports 大视频可不带）
# ② 指路：三选一，优先级递减
$env:MLGA_ROOT = "<新中台根>"                  # 临时（当前会话/进程）
[Environment]::SetEnvironmentVariable("MLGA_ROOT","<新中台根>","User")   # 持久
# 或写 <skill>\.mlga_root（单行文本，autostart install 会自动写）
# ③ 自检
python <skill>\scripts\doctor.py
# ④ 装机自启
powershell -ExecutionPolicy Bypass -File <skill>\scripts\autostart.ps1 -Action install -Root "<新中台根>"
```

### 公开仓库的边界（决定"一键"能到什么程度）

远程仓库是公开的，`ops.db`（77 户客户、订单金额）与含收货电话的台账**不能入库**。
所以跨机器部署天然是两件东西：

```
代码/脚本/模板  ← GitHub clone（skills\炒饭看板_* + 中台 scripts/lib/nightcity）
数据/数据库     ← 中台部署包（pack_kit.ps1 生成，内网/U盘/私有仓库传递）
        ↓ 合到一步
deploy.ps1 -Source <中台包> -Root <新根>
```

不给数据、只给代码时：`deploy.ps1` 在第 2 步 FAIL 并给出处置；
`doctor.py` 也会 FAIL「中台根」，不会显示成"部署成功"。

## 三、三步分别出了问题时怎么修

自检全 PASS 再交付。典型 FAIL 与处置：

| FAIL 项 | 常见原因 | 处置 |
|---|---|---|
| 中台根 | 指向了上一层或半份拷贝 | 指到含 `data\ops.db` 的那一层 |
| 模板占位符 | `template.html` 被改坏/漏拷 | 从原包补 `nightcity\src\template.html` |
| ops.db 可读 | 文件被占用或损坏 | 关掉其他进程；用 `ops.db.bak_vN` 恢复 |
| Python 版本 | 低于 3.8 | 装 3.10+，或 `--python` 指新解释器 |

## 四、换 agent 平台

- SKILL.md 是纯 frontmatter + Markdown，任何能读 Skill 的平台都能加载。
- 脚本是标准 Python 3.8+ 与 PowerShell，不调用豆包专有接口。
- 非 Windows 平台：`.ps1` 不可用，改用等价命令——
  `serve_launch` ≈ `nohup python serve.py 8899 --bind 0.0.0.0 --directory <根> &`；
  `autostart` ≈ crontab `@reboot` 或 systemd user service。
- **平台无关的纪律仍生效**：四道闸、隐私剥离、Git 黑白名单、数据分级标注。换平台不等于放宽。

## 五、开机自启机制（Windows，免管理员）

- `autostart.ps1 -Action install` 在
  `%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup\MLGA_中台看板.lnk` 放一个快捷方式，
  登录时以隐藏窗口调用 `serve_launch.ps1`（不弹黑窗、不装系统服务、不需要管理员）。
- 快捷方式用 `.lnk` 而非 `.vbs`：`.lnk` 路径按 Unicode 存，中文目录不会乱码；`.vbs` 受代码页影响。
- `serve_launch.ps1` 幂等：已在监听就跳过；启动后最多等 25 秒直到 HTTP 200；日志写 `<中台根>\backup\serve_log.txt`。
- `install` 会接管指向同一中台的历史启动项（先备份到 `backup\legacy_autostart_*.lnk` 再移除），避免双启动抢端口。
- `uninstall` 只删启动项与 `MLGA_ROOT`，**不杀已在跑的进程**。

```powershell
autostart.ps1 -Action install      # 装（可带 -Root / -Port）
autostart.ps1 -Action status       # 看启动项、目标、环境变量、服务与 HTTP
autostart.ps1 -Action test         # 立刻触发一次（等同登录），用于验证冷启动
autostart.ps1 -Action uninstall    # 卸
```

退出码：`0` 已装且在跑；`2` 未装；`3` 已装但服务没起来。

## 六、跨机器实测记录（2026-12-14）

**A. 整目录复制（484 MB / 4004 文件，含历史截图）到 `D:\MLGA\_portability_test\中台`：**

1. `doctor.py --root <副本>` → 全部 PASS（26 张表、audit_log 末条 12-11 17:10:07、v37 最大单日 12-11）。
2. `dashboard_refresh.py --root <副本> --stage all` → 导快照 77/62/54/9/9、构建 499,824 字、四道闸通过、feed 191、FY 净额 13,103,370.29 对平。
3. `serve_launch.ps1 -Root <副本> -Port 8898` → HTTP 200、754,612 B。
4. `MLGA_ROOT` 指向副本时不传 `--root` 也能正确解析；传错误路径会明确列出缺失文件并退出 1。

**B. 部署包一键部署（`pack_kit.ps1` 出包 7.3 MB / 170 条目 → `deploy.ps1 -Source <zip>`）：**

- 解压后自动把包内一层「中台」拍平，`炒饭看板` 与 `部署说明.txt` 移到同级；
- `ops.db` 2.3 MB 校验 PASS → doctor 全 PASS → `serve_launch` 在 8897 返回 HTTP 200；
- 全流程 **15.5 秒**，退出码 0。

两套测试副本与 8897/8898 服务均已清理；正式 8899 保持 200。

## 七、已知限制

- 中台脚本内仍有历史一次性脚本（`backfill_2026xxxx.py`、`probe_*.py`、`accept_nightcity.py` 等）带绝对路径，属归档用途，不参与日常流水线；如要复用需自行改路径。
- `serve.py` 的 `.gz` 预压缩产物与源文件时间戳绑定；换机后首次构建会自动重打。
- BI 截图（4查bi）依赖本机浏览器登录态，换机器需重新扫码，不属于本 skill 职责。
- `ops.db` 内含客户与订单金额，跨机器搬运属数据搬迁，需按授权边界单独确认。
