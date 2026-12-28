# FIX_LOG · 20414（现象 → 根因 → 改法，逐条对应验证器用例）

| 缺陷 | 现象 | 根因 | 改法 | 对应用例 |
|:--|:--|:--|:--|:--|
| D1 | `GET /api/inspections` 502 / 连接被拒，页面取不到列表 | `next.config.mjs` 的 `rewrites()` 用 `beforeFiles` 强制把 `/api/:path*` 转给同机 `127.0.0.1:4100`，后端根本不存在（所以本进程自己的 `/api` 路由被屏蔽） | 删掉整个 `rewrites()`，接口交回本进程的 App Router 路由 | `test_02_d1_api_reachable` |
| D2 | 页面 HTML 能出但点不动、列表不渲染，控制台一堆 404 | `next.config.mjs` 配了 `assetPrefix: '/assets-cdn/'`，`/_next/static/*` 被拼成 `/assets-cdn/_next/...` | 删掉 `assetPrefix`，静态资源按根路径出 | `test_03_d2_browser_page_and_filters` |
| D3 | 网关连不上 3100；本机 `curl 127.0.0.1:3100` 正常 | `package.json` 的 `start` 是 `next start -p 3000`，端口不对且没绑全网卡 | 改成 `next start -H 0.0.0.0 -p 3100` | `test_04_d3_listens_all_interfaces` |
| D4 | 挂载卷 `$PERSIST_ROOT` 里看不到 `inspections.json`，写入“消失” | `lib/storage.js` 把 `ROOT` 写死成 `/var/lib/fieldcheck`，完全没读环境变量 | `root()` 每次调用现读 `process.env.PERSIST_ROOT`，缺省才回落 `process.cwd()/data` | `test_05_d4_persist_root` |
| D5 | 健康探针 `GET /api/health` 404（应用只有 `/api/status`，返回 `{service, up}`） | 没有 `/api/health` 路由，探针字段也对不上 | 新增 `app/api/health/route.js`：返回 `{ status: 'ok', service: 'fieldcheck', persistRoot }`，`force-dynamic` + `no-store` | `test_06_d5_health_endpoint` |
| 回归-1 | 新增一条巡检后，列表里只剩刚加的那条，种子数据全没了 | `POST` 里写的是 `writeAll([row])`（整表覆写） | 改成 `writeAll([...rows, row])`（追加），id 由 `nextId(rows)` 取当前最大值 +1 | `test_07_append_not_overwrite` |
| 回归-2 | 缺 `point` / 缺 `date` / 空对象也返回 201 落库 | `POST` 没做必填校验 | 缺任一必填（去空格后为空）→ 400 且不写盘 | `test_08_hidden_payload_contract` |
