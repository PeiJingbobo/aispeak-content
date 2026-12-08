#!/usr/bin/env python3
"""校验词条 JSONL：格式、必填字段、分类 key、重复词条。"""
import json
import sys
from pathlib import Path

CATEGORIES = {
    "arch", "stability", "contract", "test", "trace", "boundary",
    "idem", "data", "release", "observe", "agent",
}
REQUIRED = ("t", "c", "d", "u")

errors = []
seen = {}
total = 0

for path in sorted(Path(".").glob("*.jsonl")):
    for lineno, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        line = raw.strip()
        if not line:
            continue
        total += 1
        where = f"{path.name}:{lineno}"
        try:
            row = json.loads(line)
        except json.JSONDecodeError as exc:
            errors.append(f"{where} JSON 解析失败: {exc}")
            continue
        if not isinstance(row, dict):
            errors.append(f"{where} 不是 JSON 对象")
            continue
        for key in REQUIRED:
            if not str(row.get(key, "")).strip():
                errors.append(f"{where} 缺少必填字段 {key}")
        if row.get("c") and row["c"] not in CATEGORIES:
            errors.append(f"{where} 未知分类 {row['c']!r}")
        if "a" in row and not isinstance(row["a"], list):
            errors.append(f"{where} 字段 a 必须是数组")
        term = str(row.get("t", "")).strip()
        if term:
            if term in seen:
                errors.append(f"{where} 词条重复: {term}（首次出现在 {seen[term]}）")
            else:
                seen[term] = where

print(f"共检查 {total} 条，唯一词条 {len(seen)} 条")
if errors:
    print(f"\n发现 {len(errors)} 个问题：")
    for item in errors:
        print("  -", item)
    sys.exit(1)
print("校验通过")