"""Task runner for scheduled and one-off automated tasks."""

from __future__ import annotations

import asyncio
import time
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Callable


class TaskStatus(Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


@dataclass
class TaskResult:
    status: TaskStatus
    data: Any = None
    error: str | None = None
    duration_seconds: float = 0.0


@dataclass
class Task:
    name: str
    fn: Callable[..., Any]
    args: tuple = ()
    kwargs: dict = field(default_factory=dict)
    status: TaskStatus = TaskStatus.PENDING
    result: TaskResult | None = None

    async def run(self) -> TaskResult:
        self.status = TaskStatus.RUNNING
        start = time.monotonic()
        try:
            if asyncio.iscoroutinefunction(self.fn):
                data = await self.fn(*self.args, **self.kwargs)
            else:
                data = self.fn(*self.args, **self.kwargs)
            elapsed = time.monotonic() - start
            self.result = TaskResult(
                status=TaskStatus.COMPLETED, data=data, duration_seconds=elapsed
            )
            self.status = TaskStatus.COMPLETED
        except Exception as exc:
            elapsed = time.monotonic() - start
            self.result = TaskResult(
                status=TaskStatus.FAILED, error=str(exc), duration_seconds=elapsed
            )
            self.status = TaskStatus.FAILED
        return self.result


class TaskRunner:
    """Run multiple tasks concurrently with an optional concurrency limit."""

    def __init__(self, concurrency: int = 5) -> None:
        self.concurrency = concurrency
        self._tasks: list[Task] = []

    def add(
        self,
        name: str,
        fn: Callable[..., Any],
        *args: Any,
        **kwargs: Any,
    ) -> Task:
        task = Task(name=name, fn=fn, args=args, kwargs=kwargs)
        self._tasks.append(task)
        return task

    async def run_all(self) -> list[TaskResult]:
        semaphore = asyncio.Semaphore(self.concurrency)

        async def _guarded(task: Task) -> TaskResult:
            async with semaphore:
                return await task.run()

        results = await asyncio.gather(*[_guarded(t) for t in self._tasks])
        return list(results)

    @property
    def tasks(self) -> list[Task]:
        return list(self._tasks)

    def summary(self) -> dict[str, int]:
        counts: dict[str, int] = {}
        for t in self._tasks:
            key = t.status.value
            counts[key] = counts.get(key, 0) + 1
        return counts
