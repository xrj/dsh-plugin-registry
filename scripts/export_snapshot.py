#!/usr/bin/env python3
"""从 DSH 集市的公开目录 JSON 生成可复用的精简注册表快照。"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from urllib.parse import quote


SITE_BASE = "https://dsh-market.pages.dev"


def detail_url(item: dict) -> str:
    """根据目录条目的稳定 slug 生成站内详情地址。"""
    slug = item.get("detailSlug") or item.get("slug") or item.get("name")
    return f"{SITE_BASE}/plugins/{quote(str(slug).strip('/'))}/"


def normalize(item: dict) -> dict:
    """只保留公开目录消费所需字段，避免复制头像等无关资源。"""
    return {
        "name": item.get("name"),
        "fullName": item.get("fullName"),
        "description": item.get("description"),
        "url": item.get("url"),
        "homepage": item.get("homepage"),
        "detailUrl": detail_url(item),
        "topics": item.get("topics") or [],
        "language": item.get("language"),
        "license": item.get("license"),
        "stars": int(item.get("stars") or 0),
        "forks": int(item.get("forks") or 0),
        "projectType": item.get("projectType"),
        "category": item.get("category"),
        "updatedAt": item.get("updatedAt") or item.get("pushedAt"),
    }


def main() -> int:
    """读取输入目录并写出稳定排序的快照。"""
    parser = argparse.ArgumentParser(description="生成 DSH 插件注册表快照")
    parser.add_argument("--input", type=Path, required=True, help="site/data.json 路径")
    parser.add_argument("--output", type=Path, default=Path("catalog/plugins.json"), help="快照输出路径")
    args = parser.parse_args()
    data = json.loads(args.input.read_text(encoding="utf-8"))
    items = [normalize(item) for item in data.get("items", []) if item.get("url") and item.get("fullName")]
    items.sort(key=lambda item: (item.get("fullName") or "").lower())
    payload = {
        "schemaVersion": 1,
        "generatedAt": data.get("generatedAt"),
        "source": data.get("source") or "github-topic-dsh-plugin",
        "count": len(items),
        "items": items,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"已生成 {len(items)} 个公开项目条目：{args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
