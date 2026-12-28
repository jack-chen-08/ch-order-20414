#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""pytest 夹具（20414）：把待测应用拷进临时目录 → 构建 → 起服务 → 真打 HTTP。

环境变量：
    VC_PKG   包根（默认 verifier 的上一级）
    VC_APP   待测应用目录（默认 PKG/solution；matrix 会把 starter / 变异体指进来）
"""
from __future__ import annotations

import json
import os
import re
import shutil
import signal
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
PKG = Path(os.environ.get("VC_PKG", str(HERE.parent))).resolve()
APP = Path(os.environ.get("VC_APP", str(PKG / "solution"))).resolve()


class AppServer:
    def __init__(self, work: Path, data_dir: Path, port: int, proc: subprocess.Popen, log: Path):
        self.work = work
        self.data_dir = data_dir
        self.port = port
        self.proc = proc
        self.log = log
        self.base = f"http://127.0.0.1:{port}"

    def get(self, path: str):
        try:
            with urllib.request.urlopen(self.base + path, timeout=20) as r:
                return r.status, r.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            return e.code, e.read().decode("utf-8", "replace")

    def post(self, path: str, payload: dict):
        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(self.base + path, data=data, method="POST",
                                     headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=20) as r:
                return r.status, r.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            return e.code, e.read().decode("utf-8", "replace")

    def json(self, path: str):
        code, body = self.get(path)
        try:
            return code, json.loads(body)
        except Exception:
            return code, None


def _listen_pids(port: int) -> list[int]:
    """用 ss 找出监听该端口的 pid（只杀自己人，不误伤别的实例）。"""
    try:
        out = subprocess.run(["ss", "-ltnp"], capture_output=True, text=True, timeout=10).stdout
    except Exception:
        return []
    pids = []
    for line in out.splitlines():
        if f":{port} " in line and "LISTEN" in line:
            pids += [int(m) for m in re.findall(r"pid=(\d+)", line)]
    return pids


def _free_port(port: int, wait: float = 15.0) -> None:
    """起服前把 3100 清干净（上一次跑留下的孤儿 next-server 必须弄掉，否则测的会打到旧服务）。"""
    for pid in _listen_pids(port):
        try:
            os.kill(pid, signal.SIGTERM)
        except Exception:
            pass
    end = time.time() + wait
    while time.time() < end:
        if not _listen_pids(port):
            return
        time.sleep(0.3)


def _stop_proc(proc: subprocess.Popen) -> None:
    """杀整个进程组：npm run start 会 fork 出 next-server，只 kill npm 会留孤儿。"""
    try:
        os.killpg(os.getpgid(proc.pid), signal.SIGTERM)
    except Exception:
        pass
    try:
        proc.wait(timeout=10)
    except Exception:
        try:
            os.killpg(os.getpgid(proc.pid), signal.SIGKILL)
        except Exception:
            pass


def _wait_port(port: int, timeout: float = 90.0) -> bool:
    end = time.time() + timeout
    while time.time() < end:
        with socket.socket() as s:
            s.settimeout(1.0)
            if s.connect_ex(("127.0.0.1", port)) == 0:
                return True
        time.sleep(0.5)
    return False


@pytest.fixture(scope="session")
def app(tmp_path_factory):
    """拷一份应用 → 软链 node_modules → 构建 → 用 PERSIST_ROOT 指向临时挂载卷起服务。"""
    work = tmp_path_factory.mktemp("app") / "app"
    shutil.copytree(APP, work, ignore=shutil.ignore_patterns("node_modules", ".next", "__pycache__"))
    nm = APP / "node_modules"
    if nm.exists():
        os.symlink(nm, work / "node_modules")
    data_dir = tmp_path_factory.mktemp("vol") / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    # 把种子数据搬进“挂载卷”，模拟线上 PERSIST_ROOT 挂载
    seed = work / "data" / "inspections.json"
    if seed.exists():
        shutil.copyfile(seed, data_dir / "inspections.json")

    env = dict(os.environ, HOME=str(Path.home()), PERSIST_ROOT=str(data_dir), NEXT_TELEMETRY_DISABLED="1")
    log = work / "_build.log"
    build = subprocess.run(["npm", "run", "build"], cwd=str(work), capture_output=True, text=True,
                           timeout=600, env=env)
    log.write_text((build.stdout or "") + (build.stderr or ""), encoding="utf-8")
    if build.returncode != 0:
        pytest.fail("npm run build 失败（exit %d）：\n%s" % (build.returncode, ((build.stdout or "") + (build.stderr or ""))[-1500:]))

    _free_port(3100)
    proc = subprocess.Popen(["npm", "run", "start"], cwd=str(work), env=env,
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                            start_new_session=True)
    if not _wait_port(3100, 90):
        out = ""
        try:
            proc.terminate()
            out = proc.communicate(timeout=10)[0] or ""
        except Exception:
            pass
        pytest.fail("服务 90 秒内没起来（3100 端口不通）：\n" + out[-1500:])
    srv = AppServer(work, data_dir, 3100, proc, log)
    yield srv
    _stop_proc(proc)
    _free_port(3100, wait=5)


@pytest.fixture(scope="session")
def chromium_path():
    env = os.environ.get("VC_CHROME")
    if env and Path(env).exists():
        return env
    cands = sorted(Path.home().glob(".cache/ms-playwright/chromium-*/chrome-linux64/chrome"))
    if not cands:
        cands = sorted(Path.home().glob(".cache/ms-playwright/chromium-*/chrome-linux/chrome"))
    if not cands:
        raise RuntimeError("找不到 playwright chromium")
    return str(cands[-1])
