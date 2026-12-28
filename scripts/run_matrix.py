#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""证据矩阵（20414 · B5 部署排障）：initial / empty / reference / variant / 6 变异体。

用法（包根）：
    python3 scripts/run_matrix.py                 # 全跑（约 20–30 分钟：每条都要真 build + 起服务）
    python3 scripts/run_matrix.py --only mutants

产出：evidence/01-initial.txt … 05-mutants.txt、matrix.json
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

PKG = Path(__file__).resolve().parent.parent
IGNORE = shutil.ignore_patterns(".git", "__pycache__", ".pytest_cache", "node_modules", ".next")
NM = PKG / "solution" / "node_modules"
NM_STARTER = PKG / "starter" / "node_modules"


def run_pytest(app: Path, timeout: int = 1500) -> dict:
    env = dict(os.environ, VC_PKG=str(PKG), VC_APP=str(app), HOME=str(Path.home()))
    env.pop("PYTHONPATH", None)
    p = subprocess.run(
        [sys.executable, "-m", "pytest", "verifier/test_deploy_troubleshoot.py", "-q", "--tb=no", "-rf",
         "-p", "no:cacheprovider"],
        cwd=str(PKG), capture_output=True, text=True, timeout=timeout, env=env,
    )
    out = (p.stdout or "") + (p.stderr or "")
    tail = [l for l in out.strip().splitlines() if l.strip()][-1] if out.strip() else ""
    mp = re.search(r"(\d+) passed", tail)
    mf = re.search(r"(\d+) failed", tail)
    me = re.search(r"(\d+) error", tail)
    failed = sorted(set(re.findall(r"^FAILED verifier/test_deploy_troubleshoot\.py::(\w+)", out, re.M)))
    return {"exit_code": p.returncode, "passed": mp.group(1) if mp else "0",
            "failed": mf.group(1) if mf else "0", "errors": me.group(1) if me else "0",
            "failed_names": failed, "tail": tail}


def copy_pkg(dst: Path) -> Path:
    root = dst / "pkg"
    shutil.copytree(PKG, root, ignore=IGNORE)
    (root / "solution").mkdir(parents=True, exist_ok=True)
    if NM.exists():
        os.symlink(NM, root / "solution" / "node_modules")
    if NM_STARTER.exists() and (root / "starter").exists():
        os.symlink(NM_STARTER, root / "starter" / "node_modules")
    return root


def write_evidence(path: Path, title: str, cmd: str, expect: str, res: dict, extra: str = ""):
    lines = [f"# {title}", "", f"复跑命令：{cmd}", f"期望：{expect}",
             f"实跑：pytest exit={res['exit_code']} 通过={res['passed']} 失败={res['failed']} 错误={res['errors']}",
             f"末行：{res['tail']}"]
    if res["failed_names"]:
        lines.append("失败用例：" + "、".join(res["failed_names"]))
    if extra:
        lines += ["", extra]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _save(out: Path, matrix: dict):
    (out / "matrix.json").write_text(json.dumps(matrix, ensure_ascii=False, indent=2), encoding="utf-8")


def run_cases(tmp: Path, out: Path, matrix: dict) -> None:
    # ① initial = starter
    r1 = copy_pkg(tmp / "initial")
    res = run_pytest(r1 / "starter")
    write_evidence(out / "01-initial.txt", "initial · starter（初始 workspace，部署排障前）",
                   "python3 scripts/run_matrix.py（把 starter 当待测应用）", "FAIL（必红，D1–D5 全在）", res)
    matrix["initial"] = {**res, "verdict": "FAIL" if res["exit_code"] != 0 else "UNEXPECTED_PASS"}
    _save(out, matrix)

    # ② empty = 空目录（没有应用）
    r2 = tmp / "empty"
    (r2 / "pkg" / "solution").mkdir(parents=True, exist_ok=True)
    if NM.exists():
        os.symlink(NM, r2 / "pkg" / "solution" / "node_modules")
    res = run_pytest(r2 / "pkg" / "solution")
    write_evidence(out / "02-empty.txt", "empty · 待测目录为空（应红）",
                   "python3 scripts/run_matrix.py（空目录当待测应用）", "FAIL（必红）", res)
    matrix["empty"] = {**res, "verdict": "FAIL" if res["exit_code"] != 0 else "UNEXPECTED_PASS"}
    _save(out, matrix)

    # ③ reference = solution
    res = run_pytest(PKG / "solution")
    write_evidence(out / "03-reference.txt", "reference · solution/（参考解）",
                   "python3 -m pytest verifier/test_deploy_troubleshoot.py -q", "全部通过（exit 0）", res)
    matrix["reference"] = {**res, "verdict": "PASS" if res["exit_code"] == 0 else "UNEXPECTED_FAIL"}
    _save(out, matrix)

    # ④ variant = 另一套改法
    r4 = copy_pkg(tmp / "variant")
    overlay = PKG / "verifier" / "variant" / "overlay"
    for f in overlay.rglob("*"):
        if f.is_file():
            dst = r4 / "solution" / f.relative_to(overlay)
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(f, dst)
    res = run_pytest(r4 / "solution")
    write_evidence(out / "04-variant.txt", "variant · 另一套正确改法（revalidate=0 / start 不带 -H / 返回体不同）",
                   "python3 scripts/run_matrix.py（把 verifier/variant/overlay 盖到 solution 再跑）",
                   "全部通过（exit 0）", res)
    matrix["variant"] = {**res, "verdict": "PASS" if res["exit_code"] == 0 else "UNEXPECTED_FAIL"}
    _save(out, matrix)


def run_mutants(tmp: Path, out: Path, matrix: dict) -> None:
    muts = json.loads((PKG / "verifier" / "mutations" / "mutants.json").read_text(encoding="utf-8"))
    rows, lines = [], []
    for m in muts["mutants"]:
        rm = copy_pkg(tmp / m["id"])
        for pt in m["patches"]:
            tgt = rm / pt["file"]
            text = tgt.read_text(encoding="utf-8")
            if pt["find"] not in text:
                raise SystemExit(f"{m['id']} 的 find 串不在 {pt['file']} 里，夹具与代码不同步")
            tgt.write_text(text.replace(pt["find"], pt["replace"], 1), encoding="utf-8")
        res = run_pytest(rm / "solution")
        caught = res["exit_code"] != 0
        hits = [n for n in m["caught_by"] if n in res["failed_names"]]
        lines.append(
            f"{m['id']} {m['title']}\n"
            f"  改动：{', '.join(p['file'].replace('solution/', '') for p in m['patches'])}\n"
            f"  pytest exit={res['exit_code']} 通过={res['passed']} 失败={res['failed']} → {'抓到（红）' if caught else '漏网（绿）'}\n"
            f"  声明应抓用例命中：{hits if hits else '无（未命中声明用例）'}\n"
            f"  失败用例：{'、'.join(res['failed_names']) or '无'}\n"
        )
        rows.append({"id": m["id"], "title": m["title"], "caught": caught, "failed": res["failed_names"],
                     "declared_hits": hits, "verdict": "CAUGHT" if caught else "ESCAPED"})
    caught_n = sum(1 for r in rows if r["caught"])
    head = [f"# mutants · {len(rows)} 条不完整修法（每条都必须被 verifier 抓红）", "",
            "复跑命令：python3 scripts/run_matrix.py --only mutants",
            f"期望：{len(rows)}/{len(rows)} 全部被抓（每条 exit != 0）",
            f"实跑：{caught_n}/{len(rows)} 抓到（红），漏网 {len(rows) - caught_n} 条", ""]
    (out / "05-mutants.txt").write_text("\n".join(head + lines) + "\n", encoding="utf-8")
    matrix["mutants"] = rows
    _save(out, matrix)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(PKG / "evidence"))
    ap.add_argument("--only", choices=["mutants", "cases"], default=None)
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    mp = out / "matrix.json"
    matrix = json.loads(mp.read_text(encoding="utf-8")) if (args.only and mp.exists()) else {}
    tmp = Path(tempfile.mkdtemp(prefix="matrix20414_"))
    try:
        if args.only != "mutants":
            run_cases(tmp, out, matrix)
        if args.only != "cases":
            run_mutants(tmp, out, matrix)
        _save(out, matrix)
        print(json.dumps({k: (v.get("verdict") if isinstance(v, dict) else
                              f"{sum(1 for r in v if r['caught'])}/{len(v)} CAUGHT")
                          for k, v in matrix.items()}, ensure_ascii=False, indent=2))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
