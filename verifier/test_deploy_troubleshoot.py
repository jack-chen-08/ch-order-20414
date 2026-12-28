#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""20414 验证器：部署排障（Next.js 全栈 · FieldCheck 设备巡检台）。

判据全部落在「真进程 + 真 HTTP + 真浏览器」上，不读被测源码（源码写法随便，行为对就行）。
"""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from conftest import APP, PKG
from oracle.deploy_oracle import (
    expected_post_status,
    filter_partition_ok,
    health_is_ok,
    ids_unique,
    is_wildcard_addr,
    load_spec,
    seed_rows_ok,
)

SPEC = load_spec()
SEED_NAMES = SPEC["seed_names"]
HIDDEN = json.loads((PKG / "verifier" / "fixtures" / "hidden_cases.json").read_text(encoding="utf-8"))
LIST_EP = SPEC["endpoints"]["list"]


def _rows(app):
    code, data = app.json(LIST_EP)
    assert code == 200, f"GET {LIST_EP} 返回 {code}"
    assert isinstance(data, list), f"{LIST_EP} 不是数组：{type(data)}"
    return data


# ── 0. 回归：原有功能还得在 ────────────────────────────────────────────────

def test_01_regression_page_and_seed(app):
    code, html = app.get("/")
    assert code == 200, f"GET / 返回 {code}（根路径要能打开）"
    assert SPEC["page_title"] in html, f"首页少了标题「{SPEC['page_title']}」"
    rows = _rows(app)
    ok, why = seed_rows_ok(rows, SPEC)
    assert ok, why


# ── 1. D1：接口不被 rewrites 转走（后端 4100 不存在） ───────────────────────

def test_02_d1_api_reachable(app):
    rows = _rows(app)
    ok, why = seed_rows_ok(rows, SPEC)
    assert ok, why
    code, body = app.post(LIST_EP, {"point": "接口连通性探针", "area": "验证方", "date": "2026-12-31"})
    assert code in SPEC["post_status_accepted"], (
        f"POST {LIST_EP} 返回 {code}（接口被 rewrites 转走或写不进去）：{body[:200]}")


# ── 2. D2：静态资源不被 assetPrefix 带偏（真浏览器） ─────────────────────

def test_03_d2_browser_page_and_filters(chromium_path):
    from playwright.sync_api import sync_playwright

    errs: list[str] = []
    with sync_playwright() as pw:
        br = pw.chromium.launch(executable_path=chromium_path,
                                args=["--no-sandbox", "--disable-dev-shm-usage"])
        pg = br.new_page(viewport={"width": 1280, "height": 900})
        pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        resp = pg.goto(f"http://127.0.0.1:{SPEC['port']}/", wait_until="load")
        assert resp is not None and resp.status == 200, f"页面状态码 {getattr(resp, 'status', None)}"
        items = SPEC["dom"]["list_items"]
        try:
            pg.wait_for_selector(items, timeout=8000)
        except Exception:
            body = pg.inner_text("body")[:300]
            br.close()
            pytest.fail(f"浏览器里取不到列表（{items} 8 秒未出现）。页面文本：{body!r}；报错：{errs[:3]}")
        n = pg.locator(items).count()
        # 筛选按钮也要能用（回归）
        pg.click(SPEC["dom"]["filter_pending"])
        n_pending = pg.locator(items).count()
        pg.click(SPEC["dom"]["filter_all"])
        pg.click(SPEC["dom"]["filter_done"])
        n_done = pg.locator(items).count()
        br.close()
    assert n >= SPEC["seed_min_rows"], f"页面列表只渲染了 {n} 条"
    assert filter_partition_ok(n, n_pending, n_done), (
        f"筛选后条数对不上：pending {n_pending} + done {n_done} != {n}")
    real = [e for e in errs if "404" in e and "favicon" not in e.lower()]
    assert not real, f"页面里有 404 报错（静态资源被 assetPrefix 带偏）：{real[:3]}"


# ── 3. D3：监听所有网卡（3100） ───────────────────────────────────────────

def _listen_addrs(port: int) -> set[str]:
    """从 /proc/net/tcp(6) 里找处于 LISTEN 且端口匹配的本地地址。"""
    addrs = set()
    for f in ("/proc/net/tcp", "/proc/net/tcp6"):
        p = Path(f)
        if not p.exists():
            continue
        for line in p.read_text().splitlines()[1:]:
            cols = line.split()
            if len(cols) < 4:
                continue
            local, state = cols[1], cols[3]
            ip_hex, port_hex = local.split(":")
            if int(port_hex, 16) == port and state == "0A":
                addrs.add(ip_hex.upper())
    return addrs


def test_04_d3_listens_all_interfaces(app):
    addrs = _listen_addrs(SPEC["port"])
    assert addrs, f"{SPEC['port']} 端口没有 LISTEN 套接字"
    hit = [a for a in addrs if is_wildcard_addr(a, SPEC)]
    assert hit, f"{SPEC['port']} 只监听在 {addrs}，网关连不上（要 0.0.0.0 / :: 全网卡）"


# ── 4. D4：数据目录认 PERSIST_ROOT ───────────────────────────────────────

def test_05_d4_persist_root(app):
    vol_file = app.data_dir / "inspections.json"
    assert vol_file.exists(), f"挂载卷里没有 inspections.json：{vol_file}"
    before = json.loads(vol_file.read_text(encoding="utf-8"))
    code, body = app.post(LIST_EP, {"point": "测试甲", "area": "验证方", "date": "2026-12-31"})
    assert code in SPEC["post_status_accepted"], f"POST {LIST_EP} 返回 {code}：{body[:200]}"
    after = json.loads(vol_file.read_text(encoding="utf-8"))
    assert len(after) == len(before) + 1, f"写库没落到 PERSIST_ROOT：{len(before)} → {len(after)}"
    assert any(r.get("point") == "测试甲" for r in after), "PERSIST_ROOT 文件里看不到刚写的那条"


# ── 5. D5：健康探针 /api/health ──────────────────────────────────────────

def test_06_d5_health_endpoint(app):
    code, data = app.json(SPEC["endpoints"]["health"])
    assert code == 200, f"GET {SPEC['endpoints']['health']} 返回 {code}（探针要 200）"
    assert isinstance(data, dict), f"/api/health 不是 JSON 对象：{data!r}"
    assert health_is_ok(data, SPEC), f"/api/health 的 status 不是 ok：{data!r}"


# ── 6. 回归：追加不覆盖 + id 唯一 ─────────────────────────────────────────

def test_07_append_not_overwrite(app):
    before = _rows(app)
    for i, nm in enumerate(["测试丙", "测试丁"], start=1):
        code, body = app.post(LIST_EP, {"point": nm, "area": "验证方", "date": "2026-12-31"})
        assert code in SPEC["post_status_accepted"], f"第 {i} 次 POST 返回 {code}：{body[:200]}"
    after = _rows(app)
    assert len(after) == len(before) + 2, f"两次 POST 应该多 2 条：{len(before)} → {len(after)}"
    for n in SEED_NAMES:
        assert any(r.get("point") == n for r in after), f"POST 之后种子数据 {n} 被覆盖没了"
    ids = [r.get("id") for r in after]
    assert ids_unique(after), f"id 有缺失或重复：{ids}"


# ── 7. 隐藏夹具：必填校验 + 隐藏载荷照样落库（回归） ────────────────────────

def test_08_hidden_payload_contract(app):
    """隐藏用例（`fixtures/hidden_cases.json`）：缺 point/date（含只有空格）必须 400 且不落库；
    隐藏的合法载荷必须收下并出现在列表里。判据由 oracle 给，不看实现怎么写的。"""
    before = _rows(app)
    for bad in HIDDEN["invalid"]:
        want = expected_post_status(bad, SPEC)
        code, body = app.post(LIST_EP, bad)
        assert code in want, f"坏载荷 {bad} 应返回 {want}，实际 {code}：{body[:200]}"
    after_bad = _rows(app)
    assert len(after_bad) == len(before), (
        f"被拒的载荷不该落库：拒前 {len(before)} → 拒后 {len(after_bad)}")

    for good in HIDDEN["valid"]:
        want = expected_post_status(good, SPEC)
        code, body = app.post(LIST_EP, good)
        assert code in want, f"合法载荷 {good} 应返回 {want}，实际 {code}：{body[:200]}"
    after_good = _rows(app)
    assert len(after_good) == len(after_bad) + len(HIDDEN["valid"]), (
        f"隐藏合法载荷没全部落库：{len(after_bad)} → {len(after_good)}")
    names = [r.get("point") for r in after_good]
    for good in HIDDEN["valid"]:
        assert good["point"] in names, f"隐藏载荷 {good['point']} 没出现在列表里"
    assert ids_unique(after_good), "隐藏载荷写入后 id 重复"
    for n in SEED_NAMES:
        assert any(r.get("point") == n for r in after_good), f"隐藏载荷写入后种子 {n} 丢了"
