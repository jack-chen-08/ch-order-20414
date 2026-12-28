# rubric · FieldCheck 设备巡检台 · 部署排障（20414）

共 16 条，每条**只有「通过 / 不通过」两态**；判定方法一栏给出可复跑命令或可搜索字符串。
权重口径：A 段部署排障 5 条 × 2、B 段回归 6 条 × 1、C 段定量与边界 5 条 × 2（合计 26 分）。
**一条要断言的命门：A 段任一条不过 → 该单判「未修完」，不进 B/C 段。**

| 编号 | 判据（是/否） | 判定方法（命令或可搜索字符串） | 权重 |
|:--|:--|:--|--:|
| A1 | D1：`/api` 不再被 rewrites 转给 4100 —— `GET /api/inspections` 返回 200 且 3 条种子齐 | `pytest verifier/test_deploy_troubleshoot.py -k d1_api_reachable` | 2 |
| A2 | D2：`assetPrefix` 已去掉 —— 浏览器打开 `/` 后 `#inspection-list li` ≥ 3，控制台无 404 | `pytest verifier/test_deploy_troubleshoot.py -k d2_browser_page_and_filters` | 2 |
| A3 | D3：3100 端口 LISTEN 地址是通配地址（IPv4 `00000000` 或 IPv6 32 个 0） | `pytest verifier/test_deploy_troubleshoot.py -k d3_listens_all_interfaces` | 2 |
| A4 | D4：数据落 `PERSIST_ROOT` 指的卷（`$PERSIST_ROOT/inspections.json`），不是 `/var/lib/fieldcheck` | `pytest verifier/test_deploy_troubleshoot.py -k d4_persist_root` | 2 |
| A5 | D5：`GET /api/health` 返回 200 且 JSON 里 `status == "ok"` | `pytest verifier/test_deploy_troubleshoot.py -k d5_health_endpoint` | 2 |
| B1 | 回归：根路径可开（不 404），标题「设备巡检台」在 | `pytest verifier/test_deploy_troubleshoot.py -k regression_page_and_seed` | 1 |
| B2 | 回归：3 条种子数据（空压机 A-01 / 冷却塔 B-02 / 配电柜 C-03）在列表里 | 同上 | 1 |
| B3 | 回归：筛选按钮 `pending` + `done` 条数之和恰等于全部行数 | `pytest verifier/test_deploy_troubleshoot.py -k d2_browser_page_and_filters` | 1 |
| B4 | 回归：连 POST 两条，条数 +2 且种子数据不丢（追加不是覆写） | `pytest verifier/test_deploy_troubleshoot.py -k append_not_overwrite` | 1 |
| B5 | 回归：id 唯一、无重复、无空值 | 同上 | 1 |
| B6 | 回归：缺 `point` / 缺 `date` / 空对象 / 纯空格 → 400 且不落库 | `pytest verifier/test_deploy_troubleshoot.py -k hidden_payload_contract` | 1 |
| C1 | 定量：探针响应体含 `service` 字段与非空 `persistRoot` | `pytest verifier/test_deploy_troubleshoot.py -k d5_health_endpoint` | 2 |
| C2 | 定量：POST 一条后卷内 `inspections.json` 条数恰 +1，且能读回该条 `point` | `pytest verifier/test_deploy_troubleshoot.py -k d4_persist_root` | 2 |
| C3 | 定量：隐藏夹具 3 条合法载荷必须 200/201 且全部落库（条数恰 +3） | `pytest verifier/test_deploy_troubleshoot.py -k hidden_payload_contract` | 2 |
| C4 | 定量：隐藏夹具 4 条非法载荷必须 400 且条数不变（不落库） | `pytest verifier/test_deploy_troubleshoot.py -k hidden_payload_contract` | 2 |
| C5 | 定量：写路径连通 —— 直接 `POST /api/inspections` 能写进去（不被 rewrites 吞掉） | `pytest verifier/test_deploy_troubleshoot.py -k d1_api_reachable` | 2 |
