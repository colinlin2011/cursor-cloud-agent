"""Tests for the task runner."""

import asyncio

import pytest

from agent.task import Task, TaskRunner, TaskStatus


async def async_add(a: int, b: int) -> int:
    await asyncio.sleep(0.01)
    return a + b


def sync_multiply(a: int, b: int) -> int:
    return a * b


async def failing_task() -> None:
    raise ValueError("intentional failure")


class TestTask:
    @pytest.mark.asyncio
    async def test_async_task_succeeds(self) -> None:
        task = Task(name="add", fn=async_add, args=(2, 3))
        result = await task.run()
        assert result.status == TaskStatus.COMPLETED
        assert result.data == 5
        assert result.duration_seconds > 0

    @pytest.mark.asyncio
    async def test_sync_task_succeeds(self) -> None:
        task = Task(name="mul", fn=sync_multiply, args=(4, 5))
        result = await task.run()
        assert result.status == TaskStatus.COMPLETED
        assert result.data == 20

    @pytest.mark.asyncio
    async def test_failing_task(self) -> None:
        task = Task(name="fail", fn=failing_task)
        result = await task.run()
        assert result.status == TaskStatus.FAILED
        assert "intentional failure" in (result.error or "")


class TestTaskRunner:
    @pytest.mark.asyncio
    async def test_run_multiple_tasks(self) -> None:
        runner = TaskRunner(concurrency=2)
        runner.add("add1", async_add, 1, 2)
        runner.add("add2", async_add, 3, 4)
        runner.add("mul1", sync_multiply, 5, 6)

        results = await runner.run_all()
        assert len(results) == 3
        assert all(r.status == TaskStatus.COMPLETED for r in results)
        assert results[0].data == 3
        assert results[1].data == 7
        assert results[2].data == 30

    @pytest.mark.asyncio
    async def test_summary(self) -> None:
        runner = TaskRunner()
        runner.add("ok", async_add, 1, 1)
        runner.add("err", failing_task)
        await runner.run_all()

        summary = runner.summary()
        assert summary["completed"] == 1
        assert summary["failed"] == 1

    def test_add_task(self) -> None:
        runner = TaskRunner()
        task = runner.add("test", sync_multiply, 2, 3)
        assert task.name == "test"
        assert task.status == TaskStatus.PENDING
        assert len(runner.tasks) == 1
