#!/usr/bin/env python3
"""Create and verify a local release baseline and approval record."""

import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys


def encode_json(value):
    return (json.dumps(value, sort_keys=True, indent=2) + "\n").encode()


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def inventory(candidate):
    if not candidate.is_dir() or candidate.is_symlink():
        raise ValueError("candidate directory missing or invalid")

    files = {}
    for path in sorted(candidate.rglob("*")):
        if path.is_symlink():
            raise ValueError("symbolic links are not allowed")
        if path.is_dir():
            continue
        if not path.is_file():
            raise ValueError("nonregular files are not allowed")
        relative = path.relative_to(candidate).as_posix()
        files[relative] = sha256(path.read_bytes())

    if not files:
        raise ValueError("candidate is empty")
    return files


def create_baseline(candidate, commit, version):
    if not re.fullmatch(r"[0-9a-f]{40}", commit):
        raise ValueError("invalid Git commit")
    if not re.fullmatch(r"(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)", version):
        raise ValueError("invalid release version")

    return {
        "schema": 1,
        "commit": commit,
        "version": version,
        "files": inventory(candidate),
    }


def create_approval(baseline, reviewer):
    if not reviewer or not reviewer.strip():
        raise ValueError("reviewer is required")

    return {
        "schema": 1,
        "decision": "approved",
        "reviewer": reviewer.strip(),
        "commit": baseline["commit"],
        "baseline_sha256": sha256(encode_json(baseline)),
    }


def verify_release(candidate, baseline, approval, commit, version):
    if not approval or approval.get("decision") != "approved":
        raise ValueError("approval missing or rejected")
    if baseline.get("schema") != 1 or approval.get("schema") != 1:
        raise ValueError("unsupported record format")
    if not approval.get("reviewer", "").strip():
        raise ValueError("reviewer is missing")
    if baseline.get("commit") != commit or approval.get("commit") != commit:
        raise ValueError("Git commit mismatch")
    if baseline.get("version") != version:
        raise ValueError("release version mismatch")
    if approval.get("baseline_sha256") != sha256(encode_json(baseline)):
        raise ValueError("approved baseline has changed")
    if baseline.get("files") != inventory(candidate):
        raise ValueError("candidate files or checksums do not match baseline")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("create", "approve", "verify"))
    parser.add_argument("--candidate", type=Path)
    parser.add_argument("--baseline", required=True, type=Path)
    parser.add_argument("--approval", type=Path)
    parser.add_argument("--reviewer")
    args = parser.parse_args()

    project = Path(__file__).resolve().parents[1]
    commit = subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=project, text=True
    ).strip()
    version = (project / "VERSION").read_text().strip()

    try:
        if args.action == "create":
            if args.candidate is None:
                raise ValueError("--candidate is required")
            baseline_path = args.baseline.resolve()
            candidate_path = args.candidate.resolve()
            if baseline_path.is_relative_to(candidate_path):
                raise ValueError("baseline file must be outside candidate")
            baseline = create_baseline(args.candidate, commit, version)
            with args.baseline.open("xb") as output:
                output.write(encode_json(baseline))

        elif args.action == "approve":
            if args.approval is None or args.reviewer is None:
                raise ValueError("--approval and --reviewer are required")
            baseline = json.loads(args.baseline.read_text())
            approval = create_approval(baseline, args.reviewer)
            with args.approval.open("xb") as output:
                output.write(encode_json(approval))

        else:
            if args.candidate is None or args.approval is None:
                raise ValueError("--candidate and --approval are required")
            if not args.baseline.is_file():
                raise ValueError("baseline record is missing")
            if not args.approval.is_file():
                raise ValueError("approval record is missing")
            baseline = json.loads(args.baseline.read_text())
            approval = json.loads(args.approval.read_text())
            verify_release(candidate=args.candidate, baseline=baseline,
                           approval=approval, commit=commit, version=version)

        print(f"PASS {args.action}")
        return 0

    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"BLOCKED {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
