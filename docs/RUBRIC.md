# RUBRIC · 评分口径（20414，收敛自包根 rubric.md）

包根 `rubric.md` 是**判分原件**（16 条、每条两态、附可复跑命令）；本文件只做口径说明与争议处理，不另立判据。

## 分段与权重

| 段 | 条数 | 权重/条 | 小计 | 全过 | 一条不过 |
|:--|--:|--:|--:|--:|--:|
| A 部署排障（D1–D5 本体） | 5 | 2 | 10 | 满分 | 扣该条分值 |
| B 回归（原有功能不许弄坏） | 6 | 1 | 6 | 满分 | 扣该条分值 |
| C 定量与边界（探针字段 / 落盘计数 / 隐藏夹具 / 写路径连通） | 5 | 2 | 10 | 满分 | 扣该条分值 |
| 合计 | 16 | — | 26 | 26/26 | 逐条扣 |

## 分数怎么来

1. 主判据只有一条命令：`python3 -m pytest verifier/test_deploy_troubleshoot.py -q`（8 条用例，真 build + 真起服务 + 真 HTTP + 真浏览器）。
2. 每条 rubric 判据都能在这 8 条用例里找到对应断言（见 rubric.md「判定方法」列），**不许由人工目测替代**。
3. 计分唯一口径：`passed_weight / 26`；参考解与另一套正确实现（`verifier/variant/overlay/`）都必须 8 passed。
4. 包结构 / 逐文件哈希 / 文档声明另跑 `python3 -m pytest verifier/test_package.py -q`（8 条，不占 rubric 分，是交付质量闸）。

## 争议处理

- 阈值争议（通配编码、种子数据、必填字段）：以 `verifier/oracle/oracle_spec.json` 为准，改阈值必须同改包根 rubric.md 与本文件。
- 多解争议：`verifier/variant/overlay/` 提供另一套正确实现（`revalidate = 0` 取代 `force-dynamic`、`start` 不带 `-H` 默认全网卡、
  存储每次现读 env、`POST` 返回 200 而非 201、探针多带 `uptimeSec`），两套都必须满分。
- 规避争议：`verifier/mutations/mutants.json` 7 条定向回退，每条必须被抓红；漏网一条即判验证器不合格。
