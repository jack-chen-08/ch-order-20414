# 20414 交付包 · FieldCheck 设备巡检台 · 部署排障（B5 部署排障 · Next.js 全栈 · 中等）

| 订单 | 标题 | 分支 | 交付说明 |
|:--|:--|:--|:--|
| **#20414** | [客户代发] B5 部署排障·Next.js 全栈·中等·#11400（平台托管 $80） | `order-20414` | [docs/orders/20414.md](docs/orders/20414.md) |

- 交付期：2026-12-28 ｜ 截止时刻：2026-12-31 06:30
- 交付根：`20414/`（本目录）｜ 状态：可交付（四态矩阵 + 7 变异体全按预期）

## 一眼看懂这是什么

给一个**已经能 `npm run dev`、但按运维口径部署到内网就连不上**的 Next.js 15（App Router）小系统
「FieldCheck 设备巡检台」（设备巡检点列表页 + 巡检登记 API + 3 条种子数据：空压机 A-01 / 冷却塔 B-02 / 配电柜 C-03），
要作答方把 **5 处部署级故障逐条查出修掉**（`/api` 被 rewrites 转去 4100、`assetPrefix` 带偏静态资源、
`start` 端口 3000 且只绑回环、数据目录写死 `/var/lib/fieldcheck` 不认 `PERSIST_ROOT`、缺 `/api/health` 探针），
且原有功能（列表 / 登记 / 筛选 / 追加不覆盖 / 必填校验 / 种子数据）一条不丢。
包内交齐「原始需求 / 初始缺陷版本 / 参考成品 / 验收 rubric」四部分，外加独立判分器（8 条用例）与全套实跑证据。

## 包根四件（先看这四件）

| 文件 | 是什么 |
|:--|:--|
| `README.md` | 本文件（索引 + 快速开始 + 复算数字） |
| `docs/orders/20414.md` | 交付说明十节（AC 逐条对应、实测数字、无硬编码证明、四态矩阵、模型试做） |
| `SHA256SUMS.txt` | **逐文件** sha256（`cd 20414 && sha256sum -c SHA256SUMS.txt`） |
| `ENVIRONMENT.md` | 版本 + 获取路径 + 离线降级 |
| `rubric.md` | 判分原件：16 条（A 部署 5 / B 回归 6 / C 定量 5），逐条两态 + 判定命令 |

## 目录树

```
20414/
├── README.md  ENVIRONMENT.md  rubric.md  SHA256SUMS.txt
├── task/         TASK.md（D1–D5 口径 + 用例清单 + 红线 + 已知边界）、需求原文、AC 原文
├── starter/      初始态（5 处部署缺陷 + 2 处回归诱导；应红）
├── solution/     参考实现（app/ + lib/ + data/）+ FIX_LOG.md（现象→根因→改法）+ CHANGES.md
├── verifier/     独立判分器：conftest.py、test_deploy_troubleshoot.py（8 条）、test_package.py（8 条）、
│                 oracle/（spec + 纯函数）、fixtures/hidden_cases.json、mutations/mutants.json（7 条）、
│                 variant/overlay/（另一套正确改法）、DESIGN.md
├── scripts/      run_evidence.py（一键复跑）、run_matrix.py（四态+变异体）、static_precheck.py（降级路径）
├── evidence/     01–04 逐态原始输出 + 05-mutants + 07/08 + 包体检 + matrix.json + INDEX.md
├── docs/         orders/20414.md、RUBRIC.md、BLOCKING_CRITERIA.md、SOURCES_AND_LICENSES.md、VERIFIER_REVIEW.md
└── 05_license/   授权说明.md、verify_log.txt（干净目录复跑留痕）
```

## 快速开始（四条命令）

```bash
cd 20414

# ① 降级路径：静态校验（不构建 / 不开浏览器，期望末行：RESULT: PASS）
python3 scripts/static_precheck.py | tail -3

# ② 主路径：验证器 8 条（真 build + 真起服务 + 真 HTTP + 真浏览器，约 2.5 分钟；期望末行：8 passed）
python3 -m pytest verifier/test_deploy_troubleshoot.py -q --tb=short

# ③ 全证据矩阵（四态 + 7 变异体，约 30 分钟；期望末行：all_as_expected = True）
python3 scripts/run_matrix.py | tail -3

# ④ 包体检 + 复算哈希（期望末行：8 passed；哈希全 OK）
python3 -m pytest verifier/test_package.py -q
sha256sum -c SHA256SUMS.txt | tail -3
```

## 复算数字（2026-12-28 本机实跑，原始输出在 `evidence/`）

| 项 | 实测 | 文件 |
|:--|:--|:--|
| reference（`solution/`）8 条验证器用例 | 8 passed / exit 0 | `evidence/03-reference.txt`、`evidence/07-verifier-reference.txt` |
| variant（`verifier/variant/overlay/`） | PASS（8 passed） | `evidence/04-variant.txt`、`evidence/matrix.json` |
| initial（`starter/`） | FAIL（按预期红） | `evidence/01-initial.txt` |
| empty（空应用） | FAIL（按预期红） | `evidence/02-empty.txt` |
| 7 条变异体 | 全被抓（caught 7/7） | `evidence/05-mutants.txt`、`evidence/matrix.json` |
| 静态校验（降级路径） | RESULT: PASS | `evidence/08-static-precheck.txt` |
| 包体检 | 8 passed | `evidence/包体检.txt` |

## 判据在哪（不用翻源码）

- 口径表：`task/TASK.md` §初始态与口径（D1–D5）+ §用例清单（8 条）+ §硬红线
- 阈值与编码：`verifier/oracle/oracle_spec.json`（端口 3100、通配编码 `00000000` / 32 个 0、种子点名、必填字段）
- 怎么判的、为什么这么判：`verifier/DESIGN.md`
- 什么算 0 分：`docs/BLOCKING_CRITERIA.md`
- 分数怎么算：`rubric.md` + `docs/RUBRIC.md`
