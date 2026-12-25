# TaskGroup ExceptionGroup handling and bounded permit release

`asyncio.TaskGroup` raises an `ExceptionGroup`, which plain `except DomainError:` misses. Catch grouped domain failures with `except*` and release acquired permits in `finally` (`async with gate:`) so the next caller observes full capacity on the **same** semaphore after cancellation.

```python
from __future__ import annotations

import asyncio


class UpstreamFailure(RuntimeError):
    """Raised by a failing child task inside a TaskGroup."""


async def run_bounded_batch(items: tuple[int, ...], *, gate: asyncio.Semaphore) -> list[int]:
    results: list[int] = []
    sibling_in_flight = asyncio.Event()

    async def worker(value: int) -> None:
        async with gate:
            if value < 0:
                await sibling_in_flight.wait()
                raise UpstreamFailure(f"rejected {value}")
            sibling_in_flight.set()
            await asyncio.sleep(0)
            results.append(value)

    async with asyncio.TaskGroup() as group:
        for item in items:
            group.create_task(worker(item))
    return results


def test_taskgroup_requires_except_star_and_releases_shared_gate_permits() -> None:
    async def scenario() -> None:
        capacity = 2
        gate = asyncio.Semaphore(capacity)
        caught_plain = False
        caught_group = 0

        try:
            try:
                await run_bounded_batch((1, -2, 3), gate=gate)
            except UpstreamFailure:
                caught_plain = True
        except* UpstreamFailure as eg:
            caught_group = len(eg.exceptions)

        assert caught_plain is False
        assert caught_group == 1

        # Prove every permit on the SAME semaphore was released (would time out if leaked).
        async with asyncio.timeout(0.2):
            async with gate, gate:
                pass

        next_batch = await run_bounded_batch((10, 20), gate=gate)
        assert sorted(next_batch) == [10, 20]

    asyncio.run(scenario())
```
