"""Compile the native WinForms desktop sandbox with the .NET Framework csc."""

from __future__ import annotations

import subprocess
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CSC = Path(r"C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe")
SOURCE = ROOT / "benchmark" / "desktop" / "XhsDesktopNotes.cs"
OUT = ROOT / "benchmark" / "desktop" / "bin" / "XhsDesktopNotes.exe"


def build(force=False) -> Path:
    if not CSC.exists():
        raise FileNotFoundError("csc.exe not found: " + str(CSC))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    if not force and OUT.exists() and OUT.stat().st_mtime >= SOURCE.stat().st_mtime:
        return OUT
    cmd = [
        str(CSC), "/nologo", "/target:winexe", "/optimize+", "/codepage:65001",
        "/r:System.Windows.Forms.dll", "/r:System.Drawing.dll",
        "/out:" + str(OUT), str(SOURCE),
    ]
    result = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if result.returncode != 0:
        raise RuntimeError("csc failed:\n" + result.stdout + "\n" + result.stderr)
    if not OUT.exists():
        raise RuntimeError("csc produced no exe")
    return OUT


if __name__ == "__main__":
    print(build(force=True))
