#!/usr/bin/env python3
"""Match real Ruff diagnostics to every deliberate mistake in lints/testdata/rejected.py."""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "lints" / "ruff.toml"
FIXTURE = ROOT / "lints" / "testdata" / "rejected.py"
REQUIRED_CODES = {
    "ASYNC230",
    "ASYNC251",
    "B006",
    "BLE001",
    "DTZ005",
    "FBT001",
    "PTH123",
    "RUF006",
    "RUF012",
    "S101",
    "S301",
    "S602",
    "TID251",
}


def ruff_cmd(*args: str) -> list[str]:
    if shutil.which("uvx"):
        return ["uvx", "ruff", *args]
    if shutil.which("ruff"):
        return ["ruff", *args]
    sys.exit("Install uv (for `uvx ruff`) or ruff on PATH")


def main() -> int:
    source = FIXTURE.read_text(encoding="utf-8")
    expected = Counter(
        (code, line_no)
        for line_no, line in enumerate(source.splitlines(), start=1)
        for code in re.findall(r"# want ([A-Z]+\d+)", line)
    )
    found_codes = {code for code, _ in expected}
    if found_codes != REQUIRED_CODES:
        sys.exit(
            f"Incomplete fixture: missing={sorted(REQUIRED_CODES - found_codes)} "
            f"extra={sorted(found_codes - REQUIRED_CODES)}"
        )

    fmt = subprocess.run(
        ruff_cmd("format", "--config", str(CONFIG), "--check", str(FIXTURE)),
        text=True,
        capture_output=True,
        check=False,
    )
    if fmt.returncode != 0:
        sys.exit(f"Run ruff format on {FIXTURE.relative_to(ROOT)}:\n{fmt.stdout}{fmt.stderr}")

    proc = subprocess.run(
        ruff_cmd(
            "check",
            "--config",
            str(CONFIG),
            "--no-cache",
            "--output-format",
            "json",
            str(FIXTURE),
        ),
        text=True,
        capture_output=True,
        check=False,
    )
    if proc.returncode not in (0, 1):
        sys.exit(f"ruff check failed ({proc.returncode}):\n{proc.stdout}{proc.stderr}")

    diagnostics = json.loads(proc.stdout)
    actual: Counter[tuple[str, int]] = Counter()
    for diag in diagnostics:
        code = diag.get("code")
        line = diag.get("location", {}).get("row")
        filename = Path(diag.get("filename", "")).resolve()
        if filename != FIXTURE.resolve():
            sys.exit(f"Unexpected file in diagnostics: {filename}")
        actual[(code, int(line))] += 1

    if actual != expected:
        sys.exit(f"Missing {expected - actual}, unexpected {actual - expected}")

    print(f"OK: ruff matched {len(actual)} expected diagnostics on {FIXTURE.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
