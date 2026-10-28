#!/usr/bin/env python3
import hashlib
import pathlib
root = pathlib.Path(__file__).resolve().parents[1] / "out"
paths = sorted(p for p in root.rglob("*") if p.is_file() and p.name != "CANDIDATE-SHA256SUMS")
(root / "CANDIDATE-SHA256SUMS").write_text("".join(
    f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.relative_to(root)}\n" for p in paths))
