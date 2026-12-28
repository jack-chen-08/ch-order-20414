# 素材来源与许可（20414）

## 全部内容为本包自撰（脱敏虚拟）

| 素材 | 来源 | 许可 | 说明 |
|:--|:--|:--|:--|
| `starter/`（Next.js 15 骨架 + 5 处部署缺陷 + 2 处回归诱导） | 本包自撰 | 随包免费使用 | 应用名 `fieldcheck`、系统名「FieldCheck 设备巡检台」、种子数据（空压机 A-01 / 冷却塔 B-02 / 配电柜 C-03）**全部虚构**，不对应任何真实工厂 / 真实设备 / 真实人员 |
| `solution/`（参考实现 + `FIX_LOG.md` + `CHANGES.md`） | 本包自撰 | 随包免费使用 | 修复点 D1–D5 + 回归项，见 `solution/FIX_LOG.md` |
| `verifier/`（8 条用例 + oracle + 隐藏夹具 + 7 变异体 + 变体） | 本包自撰 | 随包免费使用 | 判定口径见 `verifier/DESIGN.md` |
| `task/TASK.md`、`task/需求原文.md`、`task/AC原文.md` | 平台委托原文（脱敏后随包） | 按平台条款 | 用于对齐验收口径 |
| `evidence/`（逐条原始输出 + matrix.json） | 本包 2026-12-28 实跑 | 随包免费使用 | 复跑命令写在每个文件首行 |

## 代码许可

- `starter/`、`solution/`、`verifier/`、`scripts/` 全部为本包原创，随包许可（见 `05_license/授权说明.md`）。
- **本包全部素材与代码的授权覆盖 AI 模型训练与评测，并允许改写加工**（来源可追溯，无第三方权利负担）。
- 运行时依赖只有 npm 公开包：`next@15.5.31`、`react@19.1.0`、`react-dom@19.1.0`（MIT），
  lockfile `solution/package-lock.json` 随包；`node_modules/` 本地留档、打包排除（`sha256sum -c` 与 `SHA256SUMS.txt` 均不含它）。
- 验证侧用到 pytest（本机已装工具），不随包分发、不进入交付物。

## 第三方权利检查

- 页面文案、种子数据、字段名全部本包自撰；无第三方截图、无商标图样、无外部字体文件、无 CDN 引用
  （`grep -rn "http" solution/app solution/lib solution/next.config.mjs` 0 命中）。
- 未截取任何真实平台页面的网络请求/响应。

## 对外分发注意

- 本包不写真人姓名、真实单位、真实联系方式、平台凭据；种子点「空压机 A-01 / 冷却塔 B-02 / 配电柜 C-03」为占位虚构。
- 若替换成真实设备数据：只改 `data/inspections.json` 里的种子数据（`starter/` 与 `solution/` 各一份），
  代码侧不硬编码（判据读环境变量 `PERSIST_ROOT` 与 API 返回，见 `test_05_d4_persist_root`）。
