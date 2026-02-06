#!/usr/bin/env python3
import importlib
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REQ = ROOT / "requirements.txt"

REQUIRED = ["flask", "openpyxl", "youtube_transcript_api"]

KEY_FILE = ROOT / ".yt_api_key"


def check_key():
    if not KEY_FILE.exists():
        return False
    try:
        return bool(KEY_FILE.read_text(encoding="utf-8").strip())
    except Exception:
        return False

def missing():
    miss = []
    for m in REQUIRED:
        try:
            importlib.import_module(m)
        except Exception:
            miss.append(m)
    return miss

def install():
    cmd = [sys.executable, "-m", "pip", "install", "-r", str(REQ)]
    return subprocess.run(cmd).returncode

def main():
    miss = missing()
    if miss:
        rc = install()
        if rc != 0:
            print("Dependency install failed. Please run Install_Dependencies.command")
            sys.exit(1)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
