# ENVIRONMENT · 20414 交付包运行环境

## 版本实测（2026-12-28 本机实跑）

| 项 | 版本 | 获取路径 | 离线降级 |
|:--|:--|:--|:--|
| 系统 | Linux 6.6.87.2-microsoft-standard-WSL2 | WSL2（Ubuntu 22.04 用户态） | — |
| Node | v22.24.0 | 系统 node | 需 `npm ci`（用随包 `package-lock.json`）；装好后离线可跑 |
| Next.js | 15.5.31（App Router） | `solution/package.json` + `package-lock.json` | 离线 `npm run build` 可跑（不拉外网） |
| React | 19.1.0 / react-dom 19.1.0 | 同上 | 同上 |
| Python | 3.12.13 | 系统 python3 | 纯标准库 + 已装 pytest |
| pytest | 9.1.1 | 已装 | 离线可用 |
| Chromium（无头，仅 `test_03` 用） | 161.0.8219.4 | `~/.cache/ms-playwright/chromium-1260/chrome-linux64/chrome` | 可用 `VC_CHROME` 指到别的 chromium 可执行文件 |

> `node_modules/` **不进包、不进仓库、不进 `SHA256SUMS.txt`**（体积原因）。首次跑前先装：
> `cd solution && npm ci`（以及 `cd starter && npm ci`，若要跑 initial 态）。

## 无外网也能跑

```bash
# ① 构建并起真服务（期望末行：Ready in ... / started server on 0.0.0.0:3100）
cd <包根>/solution && npm run build && PERSIST_ROOT=/tmp/fc_data npm run start

# ② 验证器 8 条（自己会复制待测应用 / 构建 / 起服务 / 挂临时 PERSIST_ROOT / 跑浏览器）
cd <包根> && python3 -m pytest verifier/test_deploy_troubleshoot.py -q --tb=short

# ③ 降级路径：不构建、不起服务、不开浏览器（只查源码层痕迹，mode=static_precheck）
cd <包根> && python3 scripts/static_precheck.py

# ④ 包体检（结构 + 逐文件 SHA + 禁用词 + 文档声明 + 矩阵数字）
cd <包根> && python3 -m pytest verifier/test_package.py -q
```

**没有 chromium 的机器怎么办**：`test_03_d2_browser_page_and_filters` 会错（它要真浏览器渲列表）。
可跑 `pytest verifier/test_deploy_troubleshoot.py -q -k "not d2_browser"`（7 条，真构建 + 真 HTTP）+
`python3 scripts/static_precheck.py`（12 条静态检查）—— 浏览器层不可验，**如实标 `mode=static_precheck`**，不要冒充全绿。

## 环境变量

| 变量 | 作用 | 默认 |
|:--|:--|:--|
| `PERSIST_ROOT` | 数据目录（挂载卷） | 未设时回落 `process.cwd()/data`（题面口径允许） |
| `VC_PKG` | 包根目录（矩阵跑临时副本时指过去） | verifier 的上一级 |
| `VC_APP` | 待测应用目录（默认 `<VC_PKG>/solution`；矩阵跑 starter / 变体 / 变异体时指过去） | `<VC_PKG>/solution` |
| `VC_CHROME` | chromium 可执行文件路径 | `~/.cache/ms-playwright/chromium-1260/chrome-linux64/chrome` |

## 目录约定

- 验证器**不直接起包内 `solution/`**：`conftest.py` 每次 `app` 夹具都把待测应用拷一份到 pytest 临时目录、
  软链 `node_modules`、再 `npm run build` + `npm run start`，跑完杀进程 —— 所以复跑不会在包内留下 `.next/`。
- 端口固定 3100（`conftest.py` 起服务前会先清掉该端口上的旧监听）。
- `__pycache__` / `.pytest_cache` 不入包（`evidence/` 之外仓库里不得出现）。
