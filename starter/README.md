# FieldCheck 设备巡检台（初始态 · 部署后报障版本）

```bash
npm install
npm run dev      # 本地开发：http://127.0.0.1:3100
npm run build && npm run start   # 生产构建 + 启动（按下面运维口径部署到内网）
```

- 页面：`/` → 设备巡检点列表（3 条种子数据，`data/inspections.json`）
- 接口：`GET /api/inspections`（列表）、`POST /api/inspections`（登记，`point` 与 `date` 必填）、`GET /api/status`（应用自带探针）
- 功能本地 `npm run dev` 能跑；**按运维口径部署到内网后报障**（见下表）。

## 运维口径（部署后必须满足，逐条对）

| 编号 | 要求 | 初始态现象 |
|:--|:--|:--|
| D1 | 接口由本进程自己出，不许把 `/api/*` 转给不存在的同机后端（4100） | `GET /api/inspections` 502 / 连接被拒 |
| D2 | 静态资源按本站根路径出，不许挂到 `/assets-cdn/` 前缀 | 页面点不动、列表不渲染（资源 404） |
| D3 | 对外监听所有网卡，端口 3100 | 网关连不上 3100 |
| D4 | 数据目录由 `PERSIST_ROOT` 给（挂载卷），缺省才落 `./data` | 挂载卷里看不到数据 |
| D5 | 健康探针打 `GET /api/health`，要 200 且 `status == "ok"` | 探针 404 |

红线与验收细则见 `../task/TASK.md`。**不要改 `../verifier/`**。
