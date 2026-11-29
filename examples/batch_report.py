#!/usr/bin/env python3
"""批量预检示例：调用 skill 统一入口，输出 CSV 摘要供人工复核。

用法：
    python batch_report.py <path> [<path> ...] [--out report.csv]
    python batch_report.py --help

<path> 可为单图、目录（递归取常见图片后缀）或 glob 模式。
零第三方依赖；不执行 downstream_command；verification 恒 unverified。
"""

from __future__ import annotations

import argparse
import csv
import glob
import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Any

DEFAULT_SKILL = Path(os.path.expanduser("~")) / ".workbuddy" / "skills" / "art-ref-preflight"
SUFFIXES = {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".gif"}
COLUMNS = [
    "label", "format", "width", "height", "size_bytes",
    "gate_pass", "format_supported", "size_ok",
    "sharpness_level", "has_alpha", "internal_hole_ratio",
    "view_hint", "missing_views", "manual_items", "verification",
]


def entry_script() -> Path:
    base = Path(os.environ.get("ART_REF_SKILL_DIR", str(DEFAULT_SKILL)))
    path = base / "scripts" / "workbuddy_art_preflight.py"
    if not path.is_file():
        raise FileNotFoundError(f"入口不存在：{path}（可设置 ART_REF_SKILL_DIR 覆盖）")
    return path


def expand(paths: list[str]) -> list[Path]:
    found: list[Path] = []
    for raw in paths:
        p = Path(raw)
        if p.is_dir():
            found.extend(f for f in sorted(p.rglob("*")) if f.suffix.lower() in SUFFIXES)
        elif any(ch in raw for ch in "*?["):
            found.extend(Path(m) for m in sorted(glob.glob(raw, recursive=True)))
        elif p.is_file():
            found.append(p)
    seen: set[str] = set()
    out: list[Path] = []
    for f in found:
        key = str(f.resolve()).lower()
        if key not in seen:
            seen.add(key)
            out.append(f)
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description="art-ref-preflight 批量预检 CSV 示例")
    ap.add_argument("paths", nargs="+", help="图片 / 目录 / glob 模式")
    ap.add_argument("--out", default="batch_report.csv", help="CSV 输出路径（默认 batch_report.csv）")
    args = ap.parse_args()

    images = expand(args.paths)
    if not images:
        print("[示例] 未找到任何图片", file=sys.stderr)
        return 2
    try:
        entry = entry_script()
    except FileNotFoundError as exc:
        print(f"[示例] {exc}", file=sys.stderr)
        return 2

    cmd = [sys.executable, str(entry)]
    for image in images:
        cmd += ["--image", str(image)]
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
    if not proc.stdout.strip():
        print(f"[示例] 入口未产出 JSON，stderr：{proc.stderr[:400]}", file=sys.stderr)
        return 2
    payload: dict[str, Any] = json.loads(proc.stdout)

    pre_images = payload["preflight"]["images"]
    plan_images = payload["view_plan"]["images"]
    chk_images = payload["human_checklist"]["images"]
    rows: list[dict[str, Any]] = []
    for pre, plan, chk in zip(pre_images, plan_images, chk_images, strict=True):
        info, gates, sharp, alpha = pre["info"], pre["gates"], pre["sharpness"], pre["alpha"]
        rows.append({
            "label": pre["label"],
            "format": info["format"],
            "width": info["width"],
            "height": info["height"],
            "size_bytes": info["size_bytes"],
            "gate_pass": gates["pass"],
            "format_supported": gates["format_supported"],
            "size_ok": gates["size_ok"],
            "sharpness_level": sharp["level"],
            "has_alpha": pre["has_alpha"],
            "internal_hole_ratio": alpha.get("internal_hole_ratio", "") if alpha.get("available") else "",
            "view_hint": plan["view_hint_from_filename"]["hint"],
            "missing_views": "|".join(payload["view_plan"]["view_plan_summary"]["missing"]),
            "manual_items": len(chk["items"]),
            "verification": payload["verification"],
        })

    out = Path(args.out)
    with out.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(rows)

    print(f"[示例] 已写入 {len(rows)} 行 → {out}")
    print(f"[示例] verification={payload['verification']}（非自动判定结论）")
    return payload["exit_code"]


if __name__ == "__main__":
    raise SystemExit(main())
