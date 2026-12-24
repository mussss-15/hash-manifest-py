#!/usr/bin/env python3
"""Create and verify SHA-256 checksum manifests for directories."""

import argparse
import hashlib
import sys
from pathlib import Path


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Create or verify SHA-256 checksum manifests for a directory."
    )
    sub = parser.add_subparsers(dest="cmd", required=True)
    p_gen = sub.add_parser("generate", help="Generate manifest lines for a directory.")
    p_gen.add_argument("directory", nargs="?", default=".", help="Target directory.")
    p_ver = sub.add_parser("verify", help="Verify files against a manifest file.")
    p_ver.add_argument("manifest", help="Path to manifest file.")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    if args.cmd == "generate":
        root = Path(args.directory)
        files = sorted(p for p in root.rglob("*") if p.is_file() and ".git" not in p.parts)
        for p in files:
            print(f"{sha256_file(p)}  {p.relative_to(root)}")
        return 0

    manifest = Path(args.manifest)
    if not manifest.exists():
        print(f"Error: manifest not found: {manifest}", file=sys.stderr)
        return 1
    failures = 0
    for line in manifest.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        expected, rel = line.split("  ", 1)
        target = Path(rel)
        if not target.exists():
            print(f"MISSING: {rel}")
            failures += 1
        elif sha256_file(target) != expected:
            print(f"MISMATCH: {rel}")
            failures += 1
        else:
            print(f"OK: {rel}")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
