#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""一键复跑证据（20414）：参考解验证器 + 静态体检 + 包体检。

用法（包根）：
    python3 scripts/run_evidence.py

产出：
    evidence/07-verifier-reference.txt   参考解 8 条用例原始输出
    evidence/08-static-precheck.txt      降级路径（无浏览器/不构建）静态校验
    evidence/包体检.txt                   包体检 8 条原始输出
"""
from __future__ import annotations

import hashlib
import os
import re
import subprocess
import sys
from pathlib import Path

PKG = Path(__file__).resolve().parent.parent
EV = PKG / "evidence"
SKIP = {"node_modules", ".next", "__pycache__", ".pytest_cache", ".git"}


def sh(cmd, cwd, timeout=1800):
    p = subprocess.run(cmd, cwd=str(cwd), capture_output=True, text=True, timeout=timeout,
                       env=dict(os.environ, HOME=str(Path.home())))
    return p.returncode, p.stdout + p.stderr


def refresh_sha():
    files = [p for p in PKG.rglob("*") if p.is_file() and p.name != "SHA256SUMS.txt"
             and not (set(p.parts) & SKIP)]
    files.sort(key=lambda p: p.relative_to(PKG).as_posix())
    (PKG / "SHA256SUMS.txt").write_text(
        "\n".join(f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.relative_to(PKG).as_posix()}"
                  for p in files) + "\n", encoding="utf-8")
    return len(files)


def main():
    EV.mkdir(parents=True, exist_ok=True)

    rc2, out2 = sh([sys.executable, "scripts/static_precheck.py"], PKG)
    (EV / "08-static-precheck.txt").write_text(
        "复跑命令：python3 scripts/static_precheck.py\n"
        "期望末行：RESULT: PASS\n"
        f"实跑 exit={rc2}\n\n" + out2, encoding="utf-8")

    rc3, out3 = sh([sys.executable, "-m", "pytest", "verifier/test_deploy_troubleshoot.py",
                    "-q", "--tb=short", "-p", "no:cacheprovider"], PKG)
    out3 = re.sub(r" in \d+\.\d+s", "", out3)
    (EV / "07-verifier-reference.txt").write_text(
        "复跑命令：python3 -m pytest verifier/test_deploy_troubleshoot.py -q\n"
        "期望末行：8 passed\n"
        f"实跑 exit={rc3}\n\n" + out3, encoding="utf-8")

    n = refresh_sha()
    rc4, out4 = sh([sys.executable, "-m", "pytest", "verifier/test_package.py",
                    "-q", "--tb=short", "-p", "no:cacheprovider"], PKG)
    out4 = re.sub(r" in \d+\.\d+s", "", out4)
    (EV / "包体检.txt").write_text(
        "复跑命令：python3 -m pytest verifier/test_package.py -q\n"
        "期望末行：8 passed\n"
        f"实跑 exit={rc4}\n刷新文件数={n}\n\n" + out4, encoding="utf-8")

    print(f"static={rc2} verifier={rc3} package={rc4} files_hashed={n}")
    sys.exit(0 if (rc2 == rc3 == rc4 == 0) else 1)


if __name__ == "__main__":
    main()
