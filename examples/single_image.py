#!/usr/bin/env python3
"""单图预检最小示例：调用 skill 统一入口并打印关键字段。

用法：
    python single_image.py <image>
    python single_image.py --help

只读 stdout JSON；不执行 downstream_command、不调用任何云端。
退出码沿用入口：0=PASS/WARN，1=FAIL，2=输入/环境错误。
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Any

DEFAULT_SKILL = Path(os.path.expanduser("~")) / ".workbuddy" / "skills" / "art-ref-preflight"


def entry_script() -> Path:
    base = Path(os.environ.get("ART_REF_SKILL_DIR", str(DEFAULT_SKILL)))
    path = base / "scripts" / "workbuddy_art_preflight.py"
    if not path.is_file():
        raise FileNotFoundError(f"入口不存在：{path}（可设置 ART_REF_SKILL_DIR 覆盖）")
    return path


def main() -> int:
    ap = argparse.ArgumentParser(description="art-ref-preflight 单图预检示例")
    ap.add_argument("image", help="参考图路径")
    args = ap.parse_args()

    image = Path(args.image)
    if not image.is_file():
        print(f"[示例] 图片不存在：{image}", file=sys.stderr)
        return 2

    try:
        entry = entry_script()
    except FileNotFoundError as exc:
        print(f"[示例] {exc}", file=sys.stderr)
        return 2

    proc = subprocess.run(
        [sys.executable, str(entry), "--image", str(image)],
        capture_output=True,
        text=True,
        timeout=180,
    )
    if not proc.stdout.strip():
        print(f"[示例] 入口未产出 JSON，stderr：{proc.stderr[:400]}", file=sys.stderr)
        return 2
    payload: dict[str, Any] = json.loads(proc.stdout)

    pre = payload["preflight"]["images"][0]
    plan = payload["view_plan"]
    chk = payload["human_checklist"]
    info = pre["info"]
    gates = pre["gates"]
    sharp = pre["sharpness"]
    alpha = pre["alpha"]
    hint = plan["images"][0]["view_hint_from_filename"]["hint"]

    print(f"图：{image.name}")
    print(f"格式/尺寸：{info['format']} {info['width']}x{info['height']}  {info['size_bytes']} B")
    print(f"门槛：{'通过' if gates['pass'] else '未通过'}（format={gates['format_supported']}, size={gates['size_ok']}）")
    print(f"清晰度：{sharp['level']}（score={sharp.get('score')}）— 非自动结论")
    if alpha.get("available"):
        print(f"内部洞占比：{alpha['internal_hole_ratio']}（{alpha.get('method', '-')}，软警告）")
    print(f"has_alpha：{pre['has_alpha']}（{pre['has_alpha_source']}）")
    print(f"文件名视图提示：{hint}（低置信，非视图分类）")
    print(f"缺视图：{plan['view_plan_summary']['missing']}")
    print(f"人工确认项：{len(chk['images'][0]['items'])} 条（不输出类别/姿态/风格结论）")
    print(f"verification={payload['verification']}  exit_code={payload['exit_code']}")
    return payload["exit_code"]


if __name__ == "__main__":
    raise SystemExit(main())
