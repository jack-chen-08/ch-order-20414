# evidence/INDEX.md · 20414 验收→用例→证据→复跑命令

| 验收项（rubric 条） | 用例（verifier/test_deploy_troubleshoot.py） | 证据文件 | 复跑命令 |
|:--|:--|:--|:--|
| A1 D1 接口不被 rewrites 转走；C5 写路径连通 | `test_02_d1_api_reachable` | `03-reference.txt` / `05-mutants.txt`（M1） | `python3 -m pytest verifier/test_deploy_troubleshoot.py -q -k d1_api_reachable` |
| A2 D2 静态资源不被 assetPrefix 带偏；B3 筛选分区 | `test_03_d2_browser_page_and_filters` | `03-reference.txt` / `05-mutants.txt`（M2） | `python3 -m pytest verifier/test_deploy_troubleshoot.py -q -k d2_browser` |
| A3 D3 3100 全通配监听 | `test_04_d3_listens_all_interfaces` | `03-reference.txt` / `05-mutants.txt`（M3） | `python3 -m pytest verifier/test_deploy_troubleshoot.py -q -k d3_listens` |
| A4 D4 数据落 PERSIST_ROOT；C2 卷内 +1 可读回 | `test_05_d4_persist_root` | `03-reference.txt` / `05-mutants.txt`（M4） | `python3 -m pytest verifier/test_deploy_troubleshoot.py -q -k d4_persist` |
| A5 D5 探针 200 status=ok；C1 探针字段 | `test_06_d5_health_endpoint` | `03-reference.txt` / `05-mutants.txt`（M5） | `python3 -m pytest verifier/test_deploy_troubleshoot.py -q -k d5_health` |
| B1/B2 根路径 200 + 标题 + 3 条种子 | `test_01_regression_page_and_seed` | `03-reference.txt` / `01-initial.txt` | `python3 -m pytest verifier/test_deploy_troubleshoot.py -q -k regression` |
| B4/B5 追加不覆盖 + id 唯一 | `test_07_append_not_overwrite` | `03-reference.txt` / `05-mutants.txt`（M6） | `python3 -m pytest verifier/test_deploy_troubleshoot.py -q -k append_not_overwrite` |
| B6/C3/C4 隐藏夹具必填校验 | `test_08_hidden_payload_contract` | `03-reference.txt` / `05-mutants.txt`（M7） | `python3 -m pytest verifier/test_deploy_troubleshoot.py -q -k hidden_payload` |
| 四态矩阵（reference/variant/initial/empty） | 全 8 条 | `matrix.json`、`01`–`04` | `python3 scripts/run_matrix.py` |
| 降级路径静态校验 | `scripts/static_precheck.py` | `08-static-precheck.txt` | `python3 scripts/static_precheck.py` |
| 包体检（结构/哈希/文档/矩阵） | `verifier/test_package.py` | `包体检.txt` | `python3 -m pytest verifier/test_package.py -q` |
