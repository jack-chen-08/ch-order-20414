#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""包体检（20414）：交付包结构 + 逐文件 SHA256 + 禁用词 + 数字自洽（不依赖浏览器 / 不起服务）。"""
from __future__ import annotations

import hashlib
import json
import os
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PKG = Path(os.environ.get("VC_PKG", HERE.parent))
sys.path.insert(0, str(HERE))
from oracle.deploy_oracle import load_spec  # noqa: E402

SKIP_DIRS = {"node_modules", ".next", "__pycache__", ".pytest_cache", ".git"}

REQUIRED = [
    "README.md", "task/TASK.md", "rubric.md", "ENVIRONMENT.md", "SHA256SUMS.txt",
    "solution/app/api/inspections/route.js", "solution/app/api/health/route.js", "solution/lib/storage.js",
    "solution/CHANGES.md", "solution/FIX_LOG.md",
    "starter/README.md", "starter/app/page.js", "starter/lib/storage.js",
    "verifier/conftest.py", "verifier/test_deploy_troubleshoot.py", "verifier/test_package.py",
    "verifier/DESIGN.md", "verifier/oracle/oracle_spec.json", "verifier/oracle/deploy_oracle.py",
    "verifier/fixtures/hidden_cases.json", "verifier/mutations/mutants.json",
    "verifier/variant/overlay/app/api/inspections/route.js",
    "scripts/run_matrix.py", "scripts/run_evidence.py", "scripts/static_precheck.py",
    "evidence/INDEX.md", "evidence/matrix.json",
    "docs/orders/20414.md", "docs/RUBRIC.md", "docs/BLOCKING_CRITERIA.md",
    "docs/SOURCES_AND_LICENSES.md", "docs/VERIFIER_REVIEW.md",
    "05_license/授权说明.md", "05_license/verify_log.txt",
]


def _pack_files() -> list[Path]:
    out = []
    for p in PKG.rglob("*"):
        if not p.is_file():
            continue
        if any(part in SKIP_DIRS for part in p.parts):
            continue
        if p.name in {"SHA256SUMS.txt", ".DS_Store"}:
            continue
        out.append(p)
    return sorted(out, key=lambda p: p.relative_to(PKG).as_posix())


def test_package_files_present():
    missing = [p for p in REQUIRED if not (PKG / p).exists()]
    assert not missing, f"缺文件：{missing}"


def test_sha256sums_per_file():
    sums = PKG / "SHA256SUMS.txt"
    lines = [l for l in sums.read_text(encoding="utf-8").splitlines() if l.strip()]
    entries = {}
    for l in lines:
        m = re.match(r"^([0-9a-f]{64})\s+\*?(.+)$", l.strip())
        assert m, f"SHA256SUMS 行格式不对：{l[:80]}"
        entries[re.sub(r"^\./", "", m.group(2).strip())] = m.group(1)
    rel = [p.relative_to(PKG).as_posix() for p in _pack_files()]
    bad = [r for r in rel if r not in entries]
    assert not bad, f"这些文件没进 SHA256SUMS：{bad[:10]}"
    wrong = []
    for r, h in entries.items():
        fp = PKG / r
        if not fp.exists():
            wrong.append(f"{r} 清单里有、磁盘上没有")
            continue
        if hashlib.sha256(fp.read_bytes()).hexdigest() != h:
            wrong.append(f"{r} 哈希不符")
    assert not wrong, "；".join(wrong[:10])


def test_no_forbidden_words_in_deliverables():
    bad_words = ["✓", "✔", "￥", "详见", "略。"]
    hits = []
    for p in [PKG / "README.md", PKG / "rubric.md", PKG / "docs" / "orders" / "20414.md",
              PKG / "ENVIRONMENT.md", PKG / "solution" / "FIX_LOG.md", PKG / "starter" / "README.md"]:
        if not p.exists():
            continue
        text = p.read_text(encoding="utf-8")
        for w in bad_words:
            if w in text:
                hits.append(f"{p.name} 含禁用词 {w!r}")
    assert not hits, "；".join(hits)


def test_rubric_counts_self_consistent():
    text = (PKG / "rubric.md").read_text(encoding="utf-8")
    rows = [l for l in text.splitlines() if re.match(r"^\|\s*(A|B|C)\d", l)]
    m = re.search(r"共\s*(\d+)\s*条", text)
    assert m and int(m.group(1)) == len(rows), "rubric 声明条数与实际行数不一致"
    weights = sum(int(l.strip("|").split("|")[-1]) for l in rows)
    m2 = re.search(r"合计\s*(\d+)\s*分", text)
    assert m2 and int(m2.group(1)) == weights, f"rubric 合计分 {m2.group(1)} 与逐条权重和 {weights} 不一致"


def test_oracle_spec_matches_task():
    task = (PKG / "task" / "TASK.md").read_text(encoding="utf-8")
    spec = load_spec(PKG / "verifier" / "oracle" / "oracle_spec.json")
    assert str(spec["port"]) in task, "oracle 端口与 TASK 不同步"
    for n in spec["seed_names"]:
        assert n in task, f"oracle 种子名 {n} 不在 TASK 里"
    for d in spec["defects"]:
        assert d["id"] in task, f"oracle 缺陷 {d['id']} 不在 TASK 里"
    for ep in spec["endpoints"].values():
        assert ep in task, f"oracle 端点 {ep} 不在 TASK 里"


def test_docs_declare_model_trial_and_limits():
    text = (PKG / "docs" / "orders" / "20414.md").read_text(encoding="utf-8")
    assert "模型试做" in text, "交付说明缺「模型试做」段"
    assert "已知边界" in text, "交付说明缺「已知边界」段"


def test_license_docs_present():
    a = (PKG / "docs" / "SOURCES_AND_LICENSES.md").read_text(encoding="utf-8")
    b = (PKG / "05_license" / "授权说明.md").read_text(encoding="utf-8")
    assert "训练" in a and "改写" in a, "来源与许可缺「训练 / 改写」授权表述"
    assert "训练" in b and "改写" in b, "授权说明缺「训练 / 改写」授权表述"
    assert "虚构" in a, "来源文档要写明素材为虚构脱敏"


def test_recorded_numbers_match_matrix():
    m = json.loads((PKG / "evidence" / "matrix.json").read_text(encoding="utf-8"))
    assert m["reference"]["verdict"] == "PASS"
    assert m["variant"]["verdict"] == "PASS"
    assert m["initial"]["verdict"] == "FAIL"
    assert m["empty"]["verdict"] == "FAIL"
    caught = sum(1 for r in m["mutants"] if r["caught"])
    assert caught == len(m["mutants"]) == 7, f"变异体抓 {caught}/{len(m['mutants'])}"
