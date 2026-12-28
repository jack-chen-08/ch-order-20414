# CHANGES · 20414 参考解相对 starter 的改动清单

| 文件 | 改动 | 对应缺陷 |
|:--|:--|:--|
| `next.config.mjs` | 删掉 `rewrites()`（`beforeFiles` 原把 `/api/*` 强制转去 4100）；删掉 `assetPrefix: '/assets-cdn/'` | D1 / D2 |
| `package.json` | `start`: `next start -p 3000` → `next start -H 0.0.0.0 -p 3100` | D3 |
| `lib/storage.js` | 去掉写死的 `/var/lib/fieldcheck`；`root()` 现读 `process.env.PERSIST_ROOT`（缺省 `process.cwd()/data`）；补 `appendOne()` 与去重 `nextId()`；读盘容错（文件不存在返回 `[]`） | D4 / 回归 |
| `app/api/inspections/route.js` | `force-dynamic` + `revalidate = 0` + `no-store`；`POST` 做 `point`/`date` 必填校验（400）；写盘从 `writeAll([row])` 改追加 | 回归-1 / 回归-2 |
| `app/api/health/route.js` | 新增：`GET` 返回 `{status:'ok', service:'fieldcheck', persistRoot}` | D5 |
| `data/inspections.json` | 与 starter 相同的 3 条种子数据（未改） | — |
