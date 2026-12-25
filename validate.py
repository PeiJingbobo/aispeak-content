#!/usr/bin/env python3
"""校验分类元数据与词条 JSONL：格式、必填字段、分类 key、重复词条。"""
import json
import sys
from pathlib import Path

# 站点展示用的分类 key 以 categories.json 为准（真源在仓库，不在代码里）；
# 只有这个文件缺失时才用下面这份兜底，避免校验脚本变成第二个真源。
FALLBACK_CATEGORIES = {
    "arch", "stability", "contract", "test", "trace", "boundary",
    "idem", "data", "release", "observe", "agent",
}
# u（使用场景）非必填：允许只写释义；字段存在时原样展示。
REQUIRED = ("t", "c", "d")
CATEGORY_FIELDS = ("key", "name", "en", "desc", "icon")

errors = []

# ---------- 1. 分类元数据 ----------
categories = []
cat_path = Path("categories.json")
if cat_path.exists():
    try:
        raw = json.loads(cat_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        errors.append(f"categories.json JSON 解析失败: {exc}")
        raw = []
    if isinstance(raw, dict):
        raw = raw.get("items") or raw.get("categories") or []
    if not isinstance(raw, list):
        errors.append("categories.json 顶层必须是数组")
        raw = []
    seen_keys = set()
    for idx, item in enumerate(raw, 1):
        where = f"categories.json[{idx}]"
        if not isinstance(item, dict):
            errors.append(f"{where} 不是 JSON 对象")
            continue
        for field in CATEGORY_FIELDS:
            if not str(item.get(field, "")).strip():
                errors.append(f"{where} 缺少字段 {field}")
        key = str(item.get("key", "")).strip()
        if key and key in seen_keys:
            errors.append(f"{where} 分类 key 重复: {key}")
        seen_keys.add(key)
        categories.append(item)
    if not categories:
        errors.append("categories.json 里没有分类")

CATEGORIES = {str(c.get("key", "")).strip() for c in categories if c.get("key")} or FALLBACK_CATEGORIES

# 文件名前缀里的 key 必须能在 categories.json 里找到
for path in sorted(Path(".").glob("*.jsonl")):
    file_key = path.stem.split("-", 1)[-1]
    if file_key not in CATEGORIES:
        errors.append(f"{path.name} 的分类 key {file_key!r} 不在 categories.json 里")

# ---------- 2. 词条 ----------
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

print(f"共检查 {len(categories) or len(FALLBACK_CATEGORIES)} 个分类、{total} 条词条（唯一词条 {len(seen)} 条）")
if errors:
    print(f"\n发现 {len(errors)} 个问题：")
    for item in errors:
        print("  -", item)
    sys.exit(1)
print("校验通过")