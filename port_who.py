#!/usr/bin/env python3
"""看看本机哪个进程占着端口。只读。"""

from __future__ import annotations

import argparse
import subprocess
import sys


def listeners() -> list[tuple[str, str, str]]:
    script = (
        "Get-NetTCPConnection -State Listen -ErrorAction SilentlyContinue | "
        "Select-Object LocalAddress, LocalPort, OwningProcess | "
        "ForEach-Object { \"$($_.LocalAddress)`t$($_.LocalPort)`t$($_.OwningProcess)\" }"
    )
    result = subprocess.run(
        ["powershell", "-NoProfile", "-Command", script],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    rows = []
    for line in result.stdout.splitlines():
        parts = line.split("\t")
        if len(parts) != 3:
            continue
        addr, port, pid = parts
        if port.isdigit():
            rows.append((addr, port, pid))
    return rows


def process_name(pid: str) -> str:
    result = subprocess.run(
        ["powershell", "-NoProfile", "-Command", f"(Get-Process -Id {pid} -ErrorAction SilentlyContinue).ProcessName"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    name = result.stdout.strip()
    return name or "未知进程"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="查本机谁占着端口。不结束进程。")
    parser.add_argument("port", nargs="?", help="只看这一个端口")
    args = parser.parse_args(argv)
    rows = listeners()
    if args.port:
        rows = [row for row in rows if row[1] == args.port]
    sys.stdout.reconfigure(encoding="utf-8")
    if not rows:
        print("没有在监听的匹配端口。" if args.port else "没有看到监听中的端口。")
        return 0
    rows.sort(key=lambda item: int(item[1]))
    print(f"{'端口':>6}  {'地址':<16}  进程")
    seen = {}
    for addr, port, pid in rows:
        if pid not in seen:
            seen[pid] = process_name(pid)
        print(f"{port:>6}  {addr:<16}  {seen[pid]}  pid {pid}")
    print()
    print("只查询，不结束任何进程。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
