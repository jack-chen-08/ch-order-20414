#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""重跑 evidence 之后刷新 SHA256SUMS.txt：逐文件 sha256（排除 SHA256SUMS.txt / 缓存）。"""
from __future__ import annotations
import hashlib, pathlib, sys

PKG = pathlib.Path(__file__).resolve().parent.parent


def main():
    files = [p for p in PKG.rglob("*") if p.is_file() and p.name != "SHA256SUMS.txt"
             and not ({"node_modules", ".next", ".git", "__pycache__", ".pytest_cache"} & set(p.parts))]
    files.sort(key=lambda p: p.relative_to(PKG).as_posix())
    (PKG / "SHA256SUMS.txt").write_text(
        "\n".join(f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.relative_to(PKG).as_posix()}" for p in files) + "\n",
        encoding="utf-8")
    print(f"SHA256SUMS.txt 已刷新：{len(files)} 个文件")
    sys.exit(0)


if __name__ == "__main__":
    main()
