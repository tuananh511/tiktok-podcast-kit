#!/usr/bin/env python3
"""Kiểm tra từng skill rồi đóng gói thành dist/<tên>.skill. Chỉ cần Python, không cần cài gì."""
import re
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def check(folder):
    """Các luật claude.ai áp dụng khi tải skill lên."""
    errs, md = [], folder / "SKILL.md"
    if not md.is_file():
        return ["thiếu SKILL.md"]
    m = re.match(r"---\n(.*?)\n---\n", md.read_text("utf-8"), re.S)
    if not m:
        return ["SKILL.md phải mở đầu bằng khối --- name, description ---"]
    meta = dict(re.findall(r"^(\w[\w-]*):[ ]*(.+)$", m[1], re.M))
    name, desc = meta.get("name", ""), meta.get("description", "")
    if name != folder.name:
        errs.append(f"name '{name}' phải trùng tên thư mục")
    if not re.fullmatch(r"[a-z0-9-]{1,64}", name) or re.search("claude|anthropic", name):
        errs.append("name chỉ gồm chữ thường, số, gạch nối, tối đa 64 ký tự, không chứa claude hay anthropic")
    if not 1 <= len(desc) <= 1024:
        errs.append(f"description dài {len(desc)} ký tự, cho phép 1-1024")
    if re.search("[<>]", desc):
        errs.append("description không được có dấu < >")
    if ": " in desc and desc[0] not in "\"'":
        errs.append("description có dấu hai chấm: đổi thành gạch nối, không thì YAML đọc sai")
    return errs


def pack(folder, out):
    target = out / f"{folder.name}.skill"
    files = sorted(p for p in folder.rglob("*") if p.is_file() and "__pycache__" not in p.parts)
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as z:
        for p in files:
            info = zipfile.ZipInfo(p.relative_to(folder.parent).as_posix(), (2026, 1, 1, 0, 0, 0))
            info.compress_type, info.external_attr = zipfile.ZIP_DEFLATED, 0o644 << 16
            z.writestr(info, p.read_bytes())
    return target


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    out, bad = ROOT / "dist", False
    out.mkdir(exist_ok=True)
    for folder in sorted(p for p in (ROOT / "skills").iterdir() if p.is_dir()):
        errs = check(folder)
        for e in errs:
            bad = True
            print(f"LỖI {folder.name}: {e}")
        if not errs:
            print("OK", pack(folder, out))
    sys.exit(bad)


if __name__ == "__main__":
    main()
