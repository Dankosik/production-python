"""Deliberate lint mistakes verified line-by-line by scripts/check-lints.py."""

import asyncio
import datetime
import pickle  # want TID251
import subprocess
import time
from pathlib import Path


class BadCache:
    entries: list[str] = []  # want RUF012


def bad_default(items: list[str] = []) -> list[str]:  # want B006
    return items


def bad_bool_trap(dry_run: bool) -> bool:  # want FBT001
    return dry_run


def bad_prod_assert(amount: int) -> int:
    assert amount >= 0  # want S101
    return amount


def bad_naive_now() -> datetime.datetime:
    return datetime.datetime.now()  # want DTZ005


def bad_shell(arg: str) -> bytes:
    return subprocess.check_output(f"echo {arg}", shell=True)  # want S602


def bad_unpickle(raw: bytes) -> object:
    return pickle.loads(raw)  # want S301


def bad_blind_catch(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except Exception:  # want BLE001
        return ""


async def _noop() -> None:
    await asyncio.sleep(0)


async def bad_async_work(path: str) -> str:
    asyncio.create_task(_noop())  # want RUF006
    time.sleep(0.01)  # want ASYNC251
    with open(path, encoding="utf-8") as handle:  # want ASYNC230 # want PTH123
        return handle.read()
