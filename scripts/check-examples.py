#!/usr/bin/env python3
"""Format-check, lint, strict-type-check, and execute every fenced Python example in Markdown."""

from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET
from collections.abc import Iterator
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
RUFF_CONFIG = ROOT / "lints" / "ruff.toml"
FENCE = re.compile(r"^\s*(`{3,}|~{3,})(.*)$")
TEST_DEF = re.compile(r"^def (test_\w+)\(", re.MULTILINE)


def blocks() -> Iterator[tuple[str, str]]:
    for path in sorted(ROOT.rglob("*.md")):
        if any(part.startswith(".") for part in path.relative_to(ROOT).parts):
            continue
        lines = path.read_text(encoding="utf-8").splitlines()
        fence: str | None = None
        start = 0
        lang = ""
        for idx, line in enumerate(lines):
            match = FENCE.match(line)
            if not match:
                continue
            marker, info = match.groups()
            if fence is None:
                fence, start = marker, idx + 1
                lang = re.split(r"[ ,]", info.strip().lower())[0]
            elif marker.startswith(fence) and not info.strip():
                if lang in ("python", "py"):
                    yield (
                        f"{path.relative_to(ROOT)}:{start + 1}",
                        "\n".join(lines[start:idx]) + "\n",
                    )
                fence = None
        if fence:
            sys.exit(f"{path}:{start}: unclosed fence")


def run(cmd: list[str], *, cwd: Path) -> str:
    print("+", *cmd, flush=True)
    proc = subprocess.run(cmd, cwd=cwd, text=True, capture_output=True, check=False)
    if proc.returncode != 0:
        if proc.stdout:
            print(proc.stdout, end="", file=sys.stderr)
        if proc.stderr:
            print(proc.stderr, end="", file=sys.stderr)
        sys.exit(f"Command failed ({proc.returncode}): {' '.join(cmd)}")
    return proc.stdout


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--python",
        default="3.12",
        help="Python version passed to uv (default: 3.12)",
    )
    parser.add_argument(
        "--with-mypy",
        action="store_true",
        help="Also run mypy --strict in addition to ty",
    )
    args = parser.parse_args()

    if not shutil.which("uv"):
        sys.exit("Install uv on PATH to verify Markdown Python examples")

    with TemporaryDirectory(prefix="py-examples-") as tmp:
        root_tmp = Path(tmp)
        work = root_tmp / "blocks"
        work.mkdir()
        venv = root_tmp / "venv"
        venv_python = venv / ("Scripts/python.exe" if sys.platform == "win32" else "bin/python")

        expected: dict[tuple[str, str], str] = {}
        count = 0
        for count, (location, source) in enumerate(blocks(), start=1):
            module_name = f"block_{count}"
            file_path = work / f"{module_name}.py"
            file_path.write_text(source, encoding="utf-8")
            names = TEST_DEF.findall(source)
            if not names:
                sys.exit(f"{location}: include at least one runnable `def test_...`")
            print(f"{file_path.name} ({location}):", *names)
            for name in names:
                expected[(module_name, name)] = location

        if not expected:
            sys.exit("No Python examples found")

        run(["uv", "venv", "--python", args.python, str(venv)], cwd=root_tmp)
        run(["uv", "pip", "install", "--python", str(venv_python), "pytest"], cwd=root_tmp)

        run(
            ["uvx", "ruff", "format", "--config", str(RUFF_CONFIG), "--check", str(work)],
            cwd=work,
        )
        run(
            [
                "uvx",
                "ruff",
                "check",
                "--config",
                str(RUFF_CONFIG),
                "--ignore",
                "S101",
                "--no-cache",
                str(work),
            ],
            cwd=work,
        )
        run(
            [
                "uvx",
                "ty",
                "check",
                "--python",
                str(venv),
                "--python-version",
                args.python,
                "--error-on-warning",
                str(work),
            ],
            cwd=work,
        )
        if args.with_mypy:
            run(
                [
                    "uvx",
                    "mypy",
                    "--strict",
                    "--python-executable",
                    str(venv_python),
                    "--python-version",
                    args.python,
                    str(work),
                ],
                cwd=work,
            )

        report = root_tmp / "junit.xml"
        run(
            [
                str(venv_python),
                "-X",
                "dev",
                "-m",
                "pytest",
                "-o",
                "python_files=block_*.py",
                "--strict-markers",
                "--strict-config",
                "-W",
                "error::RuntimeWarning",
                "-W",
                "error::ResourceWarning",
                f"--junitxml={report}",
                str(work),
            ],
            cwd=work,
        )

        root_xml = ET.parse(report).getroot()  # noqa: S314 (local pytest-generated JUnit XML)
        passed: set[tuple[str, str]] = set()
        for tc in root_xml.iter("testcase"):
            cls = tc.attrib.get("classname", "").split(".")[-1]
            name = tc.attrib.get("name", "")
            bad = [c.tag for c in tc if c.tag in ("failure", "error", "skipped")]
            if bad:
                sys.exit(f"Test {cls}.{name} did not pass cleanly: {bad}")
            passed.add((cls, name))

        missing = expected.keys() - passed
        if missing:
            sys.exit(f"Missing executed test passes: {sorted(missing)}")

        print(
            f"OK: {count} Python blocks, {len(expected)} named tests linted, type-checked, and passed on Python {args.python}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
