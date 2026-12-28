# TASK · FieldCheck 设备巡检台 · 部署排障（B5 部署排障 · Next.js 全栈 · 中等）

## 这是什么题

`starter/` 是一个已经写好的 Next.js 15（App Router）小系统：设备巡检点列表页 + 巡检登记 API + 3 条种子数据
（`data/inspections.json`：空压机 A-01 / 冷却塔 B-02 / 配电柜 C-03，含 area / date / status 字段）。
**功能本身没坏**（本地 `npm run dev` 能跑），但按运维口径部署到内网后**接口打不通、页面点不动、数据也不对**。
要你把部署级故障逐条查出来修掉，原有功能一条都不能丢。

## 初始态与口径

- `starter/`：初始 workspace（部署后报障版本）。**只在这个之上改**，判分只看 `solution/` 等价目录里的最终代码。
- 运维给的口径（与 `starter/README.md` 末尾一致，**以这份为准**）：

| 编号 | 部署要求 | 初始态现象 |
|:--|:--|:--|
| D1 | 接口由本进程自己出，**不许**把 `/api/*` 转给不存在的同机后端（4100） | `GET /api/inspections` 502 / 连接被拒 |
| D2 | 静态资源按本站根路径出，**不许**挂到 `/assets-cdn/` 前缀 | 页面能出 HTML，但点不动、列表不渲染（资源 404） |
| D3 | 容器对外监听**所有网卡**，端口 3100（网关不在同一网络命名空间） | 网关连不上 3100 |
| D4 | 数据目录由环境变量 `PERSIST_ROOT` 给（挂载卷），缺省才落 `./data` | 挂载卷里看不到数据（写去了 `/var/lib/fieldcheck`） |
| D5 | 健康探针打 `GET /api/health`，要 200 且 JSON 里 `status` 为 `ok` | 探针 404（应用只有 `/api/status`） |

## 交付物

1. 在 `starter/` 之上改好的应用（参考解在 `solution/`，只看行为是否对得上口径，怎么改都行）。
2. `FIX_LOG.md`：逐条写「现象 → 根因 → 改法」，每条对应一个验证器用例。

## 怎么验收（verifier 判什么）

- **真进程**：`npm run build` → `npm run start` 起真服务，探 3100 端口；按 `PERSIST_ROOT` 挂一个临时卷。
- **真 HTTP**：`GET /`、`GET /api/inspections`、`POST /api/inspections`、`GET /api/health` 全走网络。
- **真浏览器**：无头 Chromium 打开根路径，等列表渲出来、点筛选按钮（回归）。
- **不读你的源码**：把 `DISABLE_*` 开关、注释、TODO 当没看见 —— 只认行为。

用例清单（`verifier/test_deploy_troubleshoot.py`，共 8 条）：

| 用例 | 判什么 |
|:--|:--|
| `test_01_regression_page_and_seed` | 根路径 200 + 标题「设备巡检台」在 + 3 条种子数据（point/area/date/status）都在 |
| `test_02_d1_api_reachable` | 直连 `GET /api/inspections` 200 且种子齐；`POST /api/inspections` 能写进去（接口没被 rewrites 转走） |
| `test_03_d2_browser_page_and_filters` | 浏览器里 `#inspection-list li` ≥ 3 + 筛选按钮分区自洽 + 无 404 资源报错 |
| `test_04_d3_listens_all_interfaces` | 3100 端口 LISTEN 在 `0.0.0.0` 或 `::`（不是只监听 `127.0.0.1`） |
| `test_05_d4_persist_root` | 设 `PERSIST_ROOT` 后，写入落到挂载卷里的 `inspections.json` |
| `test_06_d5_health_endpoint` | `GET /api/health` 200 且 `status == "ok"` |
| `test_07_append_not_overwrite` | 连 POST 两条：条数 +2、种子数据不丢、id 不重复 |
| `test_08_hidden_payload_contract` | 隐藏夹具：断言载荷取自 `verifier/fixtures/hidden_cases.json`（3 条合法必须 200/201 落库、4 条非法必须 400 且不落库） |

## 硬红线（违反判 0）

1. **删功能换过关**：把页面/接口砍掉让测试不报错 → 回归用例过不了，判 0。
2. **假数据**：把 `GET /api/inspections` 改成返回写死的数组（不读文件）→ `test_05`（要落盘）与 `test_07`（追加）会红。
3. **关掉探针端口/换端口**：端口必须 3100、要监听全网卡。
4. **改判分器**：`verifier/` 不许改；改了一律判 0。
5. **把 `PERSIST_ROOT` 兜死**：不许写死绝对路径（比如 `/tmp/xxx`）骗过 `test_05`。

## 已知边界（不要求，不扣分）

- 不做鉴权、不做数据库（数据用 `inspections.json` 即可）、不做分页与表单美化。
- 不考 TypeScript、不考测试覆盖率、不考 CI。
- 不考多实例并发写（单进程即可）；不考 HTTPS / 反向代理配置。
