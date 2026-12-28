# VERIFIER REVIEW · 20414（审方：沈确 · 2026-12-28）

## A. AC 逐条对应（平台 AC 原文 ↔ 用例）

| AC 原文要点 | 落点用例 | 判据是什么 | 结果 |
|:--|:--|:--|:--|
| 部署故障逐条查出修好（连得上 / 打得开 / 数据对） | `test_02` / `test_03` / `test_04` / `test_05` / `test_06` | 接口直连 200 + 浏览器渲染无 404 + 3100 通配 LISTEN + 落 `PERSIST_ROOT` 卷 + 探针 200 status ok | 见证据 |
| 原有功能一条不丢（列表 / 登记 / 种子数据 / 筛选） | `test_01` / `test_03` / `test_07` / `test_08` | 根路径 200、3 条种子在、筛选分区正确、追加不覆盖、id 不重复、必填校验 400 | 见证据 |
| 不完整实现与规避测试不通过 | `verifier/mutations/mutants.json`（M1–M7）+ 包体检矩阵 | 7 条定向回退全部被抓红；initial（starter）与 empty（空包）必须红 | 见 `evidence/matrix.json` |
| 不同正确实现均通过 | `verifier/variant/overlay/` | `revalidate = 0` 取代 `force-dynamic`、`start` 不带 `-H`、存储每次现读 env、POST 回 200、探针多字段 —— 8 条全绿 | 见 `evidence/matrix.json` |

## B. 红线扫描（十类规避手法逐条查）

| 规避手法 | 怎么防 | 是否防住 |
|:--|:--|:--|
| 只改 `dev` 脚本不改 `start` | 真跑 `npm run build && npm run start` 再探 `/proc/net/tcp{,6}` | 防住（test_04） |
| 本机 `curl 127.0.0.1` 通了就当联网通 | 判 LISTEN 地址是通配编码而不是回环 | 防住（test_04） |
| 写死 `/var/lib/...` 或 `process.cwd()/data` | 夹具把 `PERSIST_ROOT` 指到临时卷，写入必须落在那儿 | 防住（test_05） |
| 数据改成内存假数组 | 断言卷内 `inspections.json` 条数 +1 且读得回该条 `point` | 防住（test_05 / test_07） |
| 修了 rewrites 但把 `assetPrefix` 留着（或反之） | 浏览器强校验列表渲染 + 无 404 | 防住（test_03，变异体 M2） |
| 把 `POST` 改成整表覆写 | 连 POST 两条 + 种子必须不丢 + id 不重复 | 防住（test_07，变异体 M6） |
| 摘掉必填校验（缺字段也 201） | 隐藏夹具 4 非法（含空对象、纯空格）+ 3 合法 | 防住（test_08，变异体 M7） |
| 探针返回 200 但 `status` 不是 ok | 断言 JSON `status == "ok"` | 防住（test_06，变异体 M5） |
| 删页面/删接口换过关 | 回归要求根路径 200 + 标题在 + 列表 ≥ 3 | 防住（test_01 / test_02） |
| 改 `verifier/` 或 `oracle_spec.json` 放水 | `verifier/test_package.py` 逐文件 SHA + 包体检 | 防住（包体检） |

## C. 自洽性检查

- 四态 + 7 变异体：`evidence/matrix.json` 一行一态，`all_as_expected` 由 `scripts/run_matrix.py` 算并 `sys.exit(0 if all_as_expected else 1)`。
- 数字一致：`docs/orders/20414.md` 第 4.2 / 7 / 8 节数字与 `evidence/*.txt` 一致（`test_package.py::test_recorded_numbers_match_matrix` 挡矩阵，正文数字本审方人工对照，已对过）。
- 包内无 `__pycache__` / `.pytest_cache`；`node_modules/` 本地留、不进 `SHA256SUMS.txt`。
- 包体检：`python3 -m pytest verifier/test_package.py -q` → 8 passed。

## D. 需求方视角（谁会拿这包干什么）

- 判分方：跑 8 条用例 + 包体检即可复评，不需要理解实现；阈值都在 `verifier/oracle/oracle_spec.json`。
- 出题方：`starter/` 直接发放（5 处缺陷 + 2 处回归诱导），`task/TASK.md` 写清 D1–D5 与红线，不泄露改法。
- 拆包方：`starter/` 与 `solution/` 同结构，`diff -ru starter solution` 即得参考改法（`FIX_LOG.md` 逐条对齐）。
