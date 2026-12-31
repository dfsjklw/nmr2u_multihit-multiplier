"""Quick PE header check + wrapper around ../nmrih2_unchained/sdk/find.py.

Usage:
  python tools/inspect_exe_offsets.py <path-to-NMRiH2-Win64-Shipping.exe>
  python tools/inspect_exe_offsets.py <path-to-NMRiH2-Win64-Shipping.exe> --run-find
"""
from __future__ import annotations

import re
import struct
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
UNCHAINED_ROOT = REPO_ROOT.parent / "nmrih2_unchained"
GAME_H = UNCHAINED_ROOT / "sdk" / "game.h"
FIND_PY = UNCHAINED_ROOT / "sdk" / "find.py"


def read_pe_info(exe_path: Path) -> tuple[int, int]:
    with exe_path.open("rb") as f:
        dos = f.read(0x40)
        pe_off = struct.unpack_from("<I", dos, 0x3C)[0]
        f.seek(pe_off)
        pe = f.read(0x60)
        sig = pe[:4]
        if sig != b"PE\x00\x00":
            raise ValueError(f"Not a valid PE file: {exe_path}")
        timestamp = struct.unpack_from("<I", pe, 8)[0]
        size_of_image = struct.unpack_from("<I", pe, 24 + 56)[0]
        return timestamp, size_of_image


def read_expected_from_game_h(game_h: Path) -> tuple[int | None, int | None]:
    text = game_h.read_text(encoding="utf-8", errors="ignore")
    ts = re.search(r"PeTimestamp\s*=\s*(0x[0-9a-fA-F]+)", text)
    sz = re.search(r"SizeOfImage\s*=\s*(0x[0-9a-fA-F]+)", text)
    return (
        int(ts.group(1), 16) if ts else None,
        int(sz.group(1), 16) if sz else None,
    )


def main() -> int:
    if len(sys.argv) < 2:
        print(__doc__.strip())
        return 1
    exe_path = Path(sys.argv[1])
    if not exe_path.is_file():
        print(f"Error: file not found: {exe_path}")
        return 1

    ts, sz = read_pe_info(exe_path)
    print(f"EXE:          {exe_path}")
    print(f"PeTimestamp:  0x{ts:08x}")
    print(f"SizeOfImage:  0x{sz:x}")

    if GAME_H.is_file():
        exp_ts, exp_sz = read_expected_from_game_h(GAME_H)
        if exp_ts is not None and exp_sz is not None:
            match = (ts == exp_ts and sz == exp_sz)
            status = "MATCH" if match else "MISMATCH (game updated?)"
            print(f"sdk/game.h:   0x{exp_ts:08x} / 0x{exp_sz:x} -> {status}")
    else:
        print(f"Warning: {GAME_H} not found.")

    if "--run-find" in sys.argv[2:]:
        if not FIND_PY.is_file():
            print(f"Error: {FIND_PY} not found.")
            return 1
        return subprocess.call([sys.executable, str(FIND_PY), str(exe_path)])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
