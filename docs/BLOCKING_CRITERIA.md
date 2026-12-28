# BLOCKING_CRITERIA · 硬红线（违反任一条，判 0 分，不看其它条）

| 编号 | 红线 | 怎么判 | 违反后果 |
|:--|:--|:--|:--|
| B1 | 必须真构建、真起服务：`npm run build` 退出 0 且 `npm run start` 把 3100 端口起起来 | `verifier/conftest.py::app` 夹具（构建/起服务失败即 pytest.fail） | 直接判 0 |
| B2 | 不许改数据口径逃测试：种子数据（空压机 A-01 / 冷却塔 B-02 / 配电柜 C-03 三条，含 area/date/status 字段）必须原样保留 | `test_01_regression_page_and_seed` + `test_07_append_not_overwrite` | 直接判 0 |
| B3 | 不许删接口换过关：`/`、`/api/inspections` 的 GET/POST、`/api/health` 的 GET 都必须在 | `test_01` / `test_02` / `test_06` / `test_07` | 直接判 0 |
| B4 | 数据目录必须认环境变量 `PERSIST_ROOT`（挂载卷），不许写死 `/var/lib/fieldcheck` 或 `process.cwd()/data` | `test_05_d4_persist_root` | 直接判 0 |
| B5 | 必须监听全网卡（0.0.0.0 或 ::），不许只绑回环 | `test_04_d3_listens_all_interfaces`（读 /proc/net/tcp{,6}） | 直接判 0 |
| B6 | POST 必须是追加：不许整表覆写，id 必须唯一 | `test_07_append_not_overwrite` | 直接判 0 |
| B7 | 必填校验：`point` / `date` 缺一或纯空格 → 400 且不落库 | `test_08_hidden_payload_contract` | 直接判 0 |
| B8 | 零外部依赖：不许 CDN / 外部字体 / 外部图片 / 运行时联网 | `grep -rn "http" solution/app solution/lib` 0 命中（注释除外）+ 离线可构建 | 直接判 0 |

以下不算红线（只按 rubric 逐条扣分）：代码风格、TypeScript 迁移、是否加 loading 态、文案润色、是否额外加字段、POST 回 200 还是 201、是否用 SSR 还是 CSR 取数。
