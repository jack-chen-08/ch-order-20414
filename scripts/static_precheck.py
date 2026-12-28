#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""降级路径 · 静态校验（20414 · FieldCheck）：不 build、不起服务、不开浏览器。

在有 node + node_modules 但**没有 chromium / 不想等 2.5 分钟构建**的机器上，
把 D1–D5 + 必填校验的「源码层痕迹」逐条查一遍 —— 只能证明改了代码，
不能证明部署行为对（行为对要靠 verifier 8 条用例），如实标 mode=static_precheck。
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

PKG = Path(__file__).resolve().parent.parent
SOL = PKG / "solution"
STARTER = PKG / "starter"


def read(p: Path) -> str:
    return p.read_text(encoding="utf-8") if p.exists() else ""


def main() -> int:
    checks = []

    cfg = read(SOL / "next.config.mjs")
    checks.append(("D1 参考解无 rewrites（接口不被转走）", "rewrites" not in cfg))
    checks.append(("D1 对照：starter 确有 rewrites 到 4100", "4100" in read(STARTER / "next.config.mjs")))

    checks.append(("D2 参考解无 assetPrefix", "assetPrefix" not in cfg))
    checks.append(("D2 对照：starter 确有 assetPrefix", "assetPrefix" in read(STARTER / "next.config.mjs")))

    pj = json.loads(read(SOL / "package.json"))
    start = pj.get("scripts", {}).get("start", "")
    checks.append(("D3 start 监听全网卡且端口 3100",
                   "3100" in start and (("-H 0.0.0.0" in start) or ("-H ::" in start)
                                        or not re.search(r"-H\s", start))))
    checks.append(("D3 对照：starter 端口 3000", "3000" in json.loads(read(STARTER / "package.json"))["scripts"]["start"]))

    storage = read(SOL / "lib" / "storage.js")
    checks.append(("D4 storage 读 PERSIST_ROOT", "process.env.PERSIST_ROOT" in storage))
    checks.append(("D4 对照：starter 写死 /var/lib/fieldcheck",
                   "/var/lib/fieldcheck" in read(STARTER / "lib" / "storage.js")))

    health = read(SOL / "app" / "api" / "health" / "route.js")
    checks.append(("D5 存在 /api/health 路由且 status ok",
                   "export async function GET" in health and "'ok'" in health))
    checks.append(("D5 对照：starter 只有 /api/status（没有 health 路由）",
                   not (STARTER / "app" / "api" / "health" / "route.js").exists()
                   and (STARTER / "app" / "api" / "status" / "route.js").exists()))

    route = read(SOL / "app" / "api" / "inspections" / "route.js")
    checks.append(("B6 参考解 POST 追加而非覆写",
                   ("[...rows, row]" in route or "appendOne(" in route) and "writeAll([row])" not in route))
    checks.append(("B7 参考解有必填校验（缺 point/date 返回 400）", "400" in route and "point" in route))

    bad = [n for n, ok in checks if not ok]
    for n, ok in checks:
        print(f"[{'PASS' if ok else 'FAIL'}] {n}")
    print("mode=static_precheck")
    print("RESULT: " + ("PASS" if not bad else "FAIL"))
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())
