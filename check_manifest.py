#!/usr/bin/env python3
"""
GitOps helper: compare local version.json with a remote manifest.
Used by GitHub Actions and can also be run locally.
"""
import argparse
import json
import sys
import urllib.request
from pathlib import Path
from datetime import datetime


def load_json(path_or_url: str, is_url: bool = False) -> dict:
    if is_url:
        with urllib.request.urlopen(path_or_url, timeout=10) as resp:
            return json.loads(resp.read().decode())
    else:
        return json.loads(Path(path_or_url).read_text(encoding="utf-8"))


def compare(local: dict, remote: dict) -> dict:
    local_ver = local.get("version", "0.0.0")
    remote_ver = remote.get("version", "0.0.0")

    def ver_tuple(v: str):
        try:
            return tuple(int(x) for x in v.split(".")[:3])
        except Exception:
            return (0, 0, 0)

    update_available = ver_tuple(remote_ver) > ver_tuple(local_ver)

    return {
        "checked_at": datetime.utcnow().isoformat() + "Z",
        "local_version": local_ver,
        "remote_version": remote_ver,
        "update_available": update_available,
        "remote_notes": remote.get("notes", ""),
        "modules_added": remote.get("modules_added", []),
        "content_url": remote.get("content_url"),
        "recommendation": (
            "Open PR / pull content pack and re-test before merge"
            if update_available
            else "No action needed"
        ),
    }


def main():
    parser = argparse.ArgumentParser(description="Compare local vs remote EPMS manifest")
    parser.add_argument("--local", required=True, help="Path to local version.json")
    parser.add_argument("--remote", required=True, help="URL of remote version.json")
    parser.add_argument("--output", help="Write JSON report to this file")
    args = parser.parse_args()

    try:
        local = load_json(args.local, is_url=False)
    except Exception as e:
        print(f"Failed to load local manifest: {e}", file=sys.stderr)
        sys.exit(1)

    try:
        remote = load_json(args.remote, is_url=True)
    except Exception as e:
        print(f"Remote manifest unreachable or invalid: {e}", file=sys.stderr)
        # Graceful: treat as no update
        report = {
            "checked_at": datetime.utcnow().isoformat() + "Z",
            "local_version": local.get("version", "0.0.0"),
            "remote_version": None,
            "update_available": False,
            "error": str(e),
            "recommendation": "Continue offline – remote not reachable",
        }
        if args.output:
            Path(args.output).write_text(json.dumps(report, indent=2))
        print(json.dumps(report, indent=2))
        sys.exit(0)

    report = compare(local, remote)
    print(json.dumps(report, indent=2))

    if args.output:
        Path(args.output).write_text(json.dumps(report, indent=2))

    # Exit code 0 always (GitOps decides whether to open PR)
    sys.exit(0)


if __name__ == "__main__":
    main()
