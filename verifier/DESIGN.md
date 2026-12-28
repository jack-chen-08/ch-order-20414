# VERIFIER DESIGN · 20414（判分器怎么设计的、为什么这么判）

## 1. 判据分层

| 层 | 文件 | 作用 |
|:--|:--|:--|
| 规格 | `verifier/oracle/oracle_spec.json` | 端口 3100、通配地址编码、端点、种子数据、必填字段、5 条缺陷口径 —— **唯一阈值来源** |
| 纯函数 oracle | `verifier/oracle/deploy_oracle.py` | 只吃「规格 + 观测值」，不 import 被测代码、不解析被测源码 |
| 夹具 | `verifier/conftest.py` | 拷应用 → 软链 node_modules → `npm run build` → `npm run start`（带 `PERSIST_ROOT` 临时卷）→ 真 HTTP |
| 用例 | `verifier/test_deploy_troubleshoot.py` | 8 条：1 条回归 + 5 条缺陷 + 2 条回归（追加/隐藏夹具） |
| 自检 | `verifier/test_package.py` | 8 条包体检：结构、逐文件 SHA、rubric 自洽、oracle 与 TASK 同步、矩阵数字 |
| 变异 | `verifier/mutations/mutants.json` | 7 条定向回退（每条只留一处没修），验证器必须全部抓红 |
| 变体 | `verifier/variant/overlay/` | 另一套正确改法（`revalidate = 0`、`start` 不带 `-H`、返回体加字段、`status: 200` 而非 201），8 条必须全绿 |

## 2. 为什么这么判（防规避）

- **D1** 只看 `GET /api/inspections` 的行为（200 + 种子齐 + POST 能写），不看你有没有删 `rewrites` 这段代码。
- **D2** 用真浏览器开页面、等 `#inspection-list li` 渲出来、点筛选、收集 console 里含 `404` 的报错 —— 静态资源被带偏必然留 404 痕迹。
- **D3** 读 `/proc/net/tcp{,6}` 的 LISTEN 地址十六进制（`00000000` / 32 个 0），**不信**本机 `curl 127.0.0.1` 能不能通。
- **D4** 夹具把 `PERSIST_ROOT` 指到 pytest 临时目录，POST 后直接读卷内文件条数 —— 写死路径/内存假数组都过不了。
- **D5** 要求 `/api/health` 200 且 `status == "ok"`，但允许额外字段（`service` / `persistRoot` 只在 rubric C1 里按「非空」加分）。
- **回归**：连 POST 两条看条数 +2、种子不丢、id 不重复；隐藏夹具（`fixtures/hidden_cases.json`）4 条非法（含纯空格与空对象）+ 3 条合法。

## 3. 为什么不用源码断言

换一套写法（variant 覆盖）也必须满分。所以任何「`grep` 到某个函数名」都不做判据；
`scripts/static_precheck.py` 是**降级路径**（没浏览器/不想等构建时用），它明确标 `mode=static_precheck`，不能替代 8 条用例。

## 4. 已知不覆盖（诚实声明）

- 不判 HTTPS / 反向代理 / 多实例并发写。
- 不判 UI 美化、响应式、无障碍。
- `test_03` 需要 chromium（无浏览器机器上会错；此时只跑其余 7 条 + 静态校验，并如实标注）。
