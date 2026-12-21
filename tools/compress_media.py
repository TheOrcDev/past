#!/usr/bin/env python3
"""Shrink Git LFS painterly PNGs to WebP q90 without touching pixel-art.

Converts large non-sprite paintings (art-source raws/style/reveal sources,
docs/reference, room/closeup/cutscene backgrounds) from PNG to WebP q90.
Sprite sheets, depth maps, occluder/prop cutouts, item icons, fonts, QA
screenshots and the vendor blend stay as they are.

  python3 tools/compress_media.py            convert + rewrite path references
  python3 tools/compress_media.py --dry-run  report only
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WEBP_Q = "90"
WEBP_MAX = 16383
TEXT_SUFFIXES = {
    ".md",
    ".json",
    ".py",
    ".ts",
    ".gd",
    ".tscn",
    ".sh",
    ".import",
    ".tres",
    ".txt",
    ".csv",
    ".yml",
    ".yaml",
    ".html",
}
SKIP_REWRITE_PARTS = (
    "/.git/",
    "/node_modules/",
    "/.godot/",
    "/build/",
    "/tools/images/test/",
    "/tools/images/src/",
    "/tools/compress_media.py",
)
SKIP_REWRITE_NAMES = {".gitattributes", ".gitignore"}


def is_pointer(path: Path) -> bool:
    try:
        if path.stat().st_size > 400:
            return False
        return path.read_bytes().startswith(b"version https://git-lfs")
    except OSError:
        return False


def run(cmd: list[str]) -> None:
    subprocess.check_call(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def png_size(path: Path) -> tuple[int, int] | None:
    with path.open("rb") as f:
        sig = f.read(8)
        if sig != b"\x89PNG\r\n\x1a\n":
            return None
        length = int.from_bytes(f.read(4), "big")
        kind = f.read(4)
        if kind != b"IHDR" or length < 8:
            return None
        data = f.read(8)
        return int.from_bytes(data[0:4], "big"), int.from_bytes(data[4:8], "big")


def convert_png(src: str) -> tuple[str, int, int, str]:
    path = Path(src)
    dest = path.with_suffix(".webp")
    before = path.stat().st_size
    size = png_size(path)
    if size is None:
        return src, before, before, "not png"
    w, h = size
    if w > WEBP_MAX or h > WEBP_MAX:
        return src, before, before, f"too large for webp {w}x{h}"
    fd, tmp = tempfile.mkstemp(suffix=".webp", dir=str(path.parent))
    os.close(fd)
    tmp_path = Path(tmp)
    try:
        run(["cwebp", "-q", WEBP_Q, "-m", "6", "-alpha_q", "100", "-quiet", "-o", str(tmp_path), str(path)])
        after = tmp_path.stat().st_size
        if after < 24:
            tmp_path.unlink(missing_ok=True)
            return src, before, before, "empty webp"
        if after >= before:
            tmp_path.unlink(missing_ok=True)
            return src, before, before, "webp not smaller"
        tmp_path.replace(dest)
    except Exception as err:
        tmp_path.unlink(missing_ok=True)
        return src, before, before, f"cwebp failed: {err}"
    _rewrite_texture_import(path, dest)
    path.unlink()
    return src, before, after, "ok"


def _rewrite_texture_import(png: Path, webp: Path) -> None:
    old = Path(str(png) + ".import")
    if not old.exists():
        return
    text = old.read_text().replace(png.name, webp.name)
    Path(str(webp) + ".import").write_text(text)
    old.unlink()


def _tracked_pngs() -> set[Path]:
    out = subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT)
    paths = set()
    for raw in out.split(b"\0"):
        if not raw:
            continue
        rel = raw.decode()
        if rel.endswith(".png"):
            paths.add(ROOT / rel)
    return paths


def collect_pngs() -> list[Path]:
    tracked = _tracked_pngs()
    out: list[Path] = []

    def add(path: Path) -> None:
        if path in tracked and path.exists() and not is_pointer(path):
            out.append(path)

    for folder in (
        ROOT / "art-source/raw",
        ROOT / "art-source/style",
        ROOT / "docs/reference",
    ):
        for path in folder.rglob("*.png"):
            add(path)

    reveal = ROOT / "art-source/work/reveal"
    if reveal.is_dir():
        for path in reveal.rglob("*.png"):
            add(path)

    for path in (ROOT / "content/rooms").rglob("bg_now.png"):
        add(path)
    for path in (ROOT / "content/rooms").rglob("bg_then.png"):
        add(path)
    for path in (ROOT / "content/closeups").rglob("bg.png"):
        add(path)
    for path in (ROOT / "content/cutscenes").rglob("ring*.png"):
        add(path)

    return sorted(set(out))


def _should_rewrite(path: Path) -> bool:
    rel = "/" + path.relative_to(ROOT).as_posix()
    if path.name in SKIP_REWRITE_NAMES:
        return False
    for part in SKIP_REWRITE_PARTS:
        if part in rel or rel.endswith(part.rstrip("/")):
            return False
    return path.suffix.lower() in TEXT_SUFFIXES


def rewrite_references(converted: list[Path]) -> int:
    """Replace converted .png paths with .webp in text files that point at them."""
    mapping: list[tuple[str, str]] = []
    seen_old: set[str] = set()
    for png in converted:
        old = png.relative_to(ROOT).as_posix()
        new = Path(old).with_suffix(".webp").as_posix()
        if old not in seen_old:
            mapping.append((old, new))
            seen_old.add(old)
        base_old = png.name
        base_new = png.with_suffix(".webp").name
        if base_old not in seen_old:
            mapping.append((base_old, base_new))
            seen_old.add(base_old)
    # Longest first so IMG-0001-v1.png is not a prefix issue (there isn't one, but
    # directory paths should win over basenames when both appear).
    mapping.sort(key=lambda pair: len(pair[0]), reverse=True)

    changed_files = 0
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [
            name
            for name in dirnames
            if name not in {".git", "node_modules", ".godot"} and not (name == "build" and Path(dirpath) == ROOT)
        ]
        for name in filenames:
            path = Path(dirpath) / name
            if not _should_rewrite(path):
                continue
            try:
                text = path.read_text(encoding="utf-8")
            except (UnicodeDecodeError, OSError):
                continue
            original = text
            for old, new in mapping:
                if old in text:
                    text = text.replace(old, new)
            if text != original:
                path.write_text(text, encoding="utf-8")
                changed_files += 1
    return changed_files


def update_receipts() -> int:
    """Point receipt file names, media types and hashes at the WebP on disk."""
    updated = 0
    for receipt in (ROOT / "art-source/raw").glob("IMG-*/receipt.json"):
        data = json.loads(receipt.read_text())
        changed = False
        for round_row in data.get("rounds", []):
            for file_row in round_row.get("files", []):
                name = file_row.get("file", "")
                webp = receipt.parent / Path(name).with_suffix(".webp")
                if not webp.exists():
                    continue
                digest = hashlib.sha256(webp.read_bytes()).hexdigest()
                if (
                    file_row.get("file") != webp.name
                    or file_row.get("mediaType") != "image/webp"
                    or file_row.get("sha256") != digest
                ):
                    file_row["file"] = webp.name
                    file_row["mediaType"] = "image/webp"
                    file_row["sha256"] = digest
                    file_row["compressed"] = {"from": "image/png", "quality": 90}
                    changed = True
            for ref in round_row.get("references", []):
                path = ref.get("path", "")
                if not path.endswith(".png"):
                    webp_path = ROOT / path
                else:
                    webp_path = ROOT / Path(path).with_suffix(".webp")
                if webp_path.exists() and webp_path.suffix == ".webp":
                    new_path = Path(path).with_suffix(".webp").as_posix() if path.endswith(".png") else path
                    digest = hashlib.sha256(webp_path.read_bytes()).hexdigest()
                    if ref.get("path") != new_path or ref.get("sha256") != digest:
                        ref["path"] = new_path
                        ref["sha256"] = digest
                        changed = True
        if changed:
            receipt.write_text(json.dumps(data, indent=2) + "\n")
            updated += 1
    return updated


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--jobs", type=int, default=os.cpu_count() or 4)
    parser.add_argument("--skip-rewrite", action="store_true", help="convert files only, leave path strings")
    args = parser.parse_args()
    pngs = collect_pngs()
    total_bytes = sum(path.stat().st_size for path in pngs)
    print(f"{len(pngs)} painterly PNGs  {total_bytes / 1024**2:.1f} MiB")
    if args.dry_run:
        by: dict[str, list[int]] = {}
        for path in pngs:
            key = "/".join(path.relative_to(ROOT).parts[:2])
            row = by.setdefault(key, [0, 0])
            row[0] += 1
            row[1] += path.stat().st_size
        for key, (count, size) in sorted(by.items(), key=lambda item: -item[1][1]):
            print(f"  {size / 1024**2:8.1f} MiB  {count:4d}  {key}")
        return 0

    jobs = max(1, args.jobs)
    before_total = after_total = 0
    failed = 0
    converted: list[Path] = []
    with ProcessPoolExecutor(max_workers=jobs) as pool:
        futs = [pool.submit(convert_png, str(path)) for path in pngs]
        done = 0
        total = len(futs)
        for fut in as_completed(futs):
            src, before, after, note = fut.result()
            before_total += before
            after_total += after
            done += 1
            if note != "ok":
                failed += 1
                print(f"FAIL {src}: {note}", file=sys.stderr)
            else:
                converted.append(Path(src))
            if done % 50 == 0 or done == total:
                saved = 1.0 - after_total / max(before_total, 1)
                print(f"{done}/{total}  {before_total / 1024**2:.0f} -> {after_total / 1024**2:.0f} MiB  ({saved:.0%} so far)")
    print(
        f"converted: {before_total / 1024**2:.1f} -> {after_total / 1024**2:.1f} MiB "
        f"({1.0 - after_total / max(before_total, 1):.1%} saved), {failed} failed"
    )
    if failed:
        return 1
    if not args.skip_rewrite:
        n_text = rewrite_references(converted)
        n_receipts = update_receipts()
        print(f"rewrote {n_text} text files, updated {n_receipts} receipts")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
