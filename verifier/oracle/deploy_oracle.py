#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""20414 独立 oracle：把 TASK.md 的部署口径（D1–D5 + 回归）重写成可调用的纯函数。

铁律：本模块只吃「规格 + HTTP/文件观测值」，**不 import** `solution/` 或 `starter/` 的任何代码，
也不解析被测源码文本。换一套改法，判据不变。
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
SPEC_PATH = HERE / "oracle_spec.json"


def load_spec(path: Path | None = None) -> dict:
    return json.loads((path or SPEC_PATH).read_text(encoding="utf-8"))


def is_wildcard_addr(addr_hex: str, spec: dict) -> bool:
    """十进制的 /proc/net/tcp 地址十六进制串是否落在通配地址（0.0.0.0 / ::）上。"""
    return addr_hex.upper() in {a.upper() for a in spec["listen_wildcard_hex"]}


def health_is_ok(data: Any, spec: dict) -> bool:
    """探针要求：JSON 对象且 status == ok（其它字段随便加）。"""
    return isinstance(data, dict) and data.get("status") == spec["health_ok"]["status"]


def row_has_fields(row: Any, spec: dict) -> bool:
    return isinstance(row, dict) and all(k in row for k in spec["row_required_fields"])


def seed_rows_ok(rows: Any, spec: dict) -> tuple[bool, str]:
    """种子数据：条数 ≥ 3、3 个种子姓名都在、每行字段齐。"""
    if not isinstance(rows, list):
        return False, f"/api/inspections 不是数组（{type(rows).__name__}）"
    if len(rows) < spec["seed_min_rows"]:
        return False, f"种子行只 {len(rows)} 条，要求 ≥ {spec['seed_min_rows']}"
    names = [r.get(spec["seed_field"]) if isinstance(r, dict) else None for r in rows]
    missing = [n for n in spec["seed_names"] if n not in names]
    if missing:
        return False, f"种子数据丢了 {'、'.join(missing)}"
    bad = [r for r in rows if not row_has_fields(r, spec)]
    if bad:
        return False, f"{len(bad)} 行缺字段（需 {'/'.join(spec['row_required_fields'])}）"
    return True, "ok"


def payload_is_valid(payload: dict, spec: dict) -> bool:
    """POST 必填口径：spec.post_required_fields（point 与 date）去空格后非空。"""
    for k in spec["post_required_fields"]:
        v = payload.get(k)
        if v is None or str(v).strip() == "":
            return False
    return True


def expected_post_status(payload: dict, spec: dict):
    """缺必填 → (400,)；齐全 → (200, 201) 两种都算对（口径见 oracle_spec.post_status_accepted）。"""
    if payload_is_valid(payload, spec):
        return tuple(spec["post_status_accepted"])
    return (spec["post_status_rejected"],)


def ids_unique(rows: list) -> bool:
    ids = [r.get("id") for r in rows if isinstance(r, dict)]
    return len(set(ids)) == len(ids) and all(i is not None for i in ids)


def filter_partition_ok(n_all: int, n_pending: int, n_other: int) -> bool:
    """回归：pending + 另一态（done） 必须恰等于全部条数（列表各条要么 pending 要么 approved）。"""
    return n_all >= 3 and n_pending + n_other == n_all
