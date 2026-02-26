"""CLI entry point for the Cursor Cloud Agent toolkit."""

from __future__ import annotations

import argparse
import asyncio
import sys

from agent import __version__
from agent.task import TaskRunner, TaskStatus


async def demo_task(name: str, seconds: float = 0.5) -> str:
    await asyncio.sleep(seconds)
    return f"Task '{name}' finished after {seconds}s"


async def run_demo() -> None:
    runner = TaskRunner(concurrency=3)
    runner.add("fetch-data", demo_task, "fetch-data", seconds=0.3)
    runner.add("process-data", demo_task, "process-data", seconds=0.5)
    runner.add("generate-report", demo_task, "generate-report", seconds=0.2)

    print(f"Running {len(runner.tasks)} demo tasks...")
    results = await runner.run_all()

    for task, result in zip(runner.tasks, results):
        icon = "✓" if result.status == TaskStatus.COMPLETED else "✗"
        print(f"  {icon} {task.name}: {result.data} ({result.duration_seconds:.2f}s)")

    summary = runner.summary()
    print(f"\nSummary: {summary}")


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="agent",
        description="Cursor Cloud Agent - Long-running automated task toolkit",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    subparsers = parser.add_subparsers(dest="command")

    subparsers.add_parser("demo", help="Run a demo of the task runner")
    subparsers.add_parser("info", help="Show environment info")

    args = parser.parse_args()

    if args.command == "demo":
        asyncio.run(run_demo())
    elif args.command == "info":
        print(f"cursor-cloud-agent v{__version__}")
        print(f"Python {sys.version}")
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
