import { describe, expect, it } from "vitest";
import { TaskRunner } from "./task-runner.js";

describe("TaskRunner", () => {
  it("runs tasks and returns results", async () => {
    const runner = new TaskRunner({ concurrency: 2 });
    runner.add("t1", async () => 42);
    runner.add("t2", async () => "hello");

    const results = await runner.runAll();
    expect(results).toHaveLength(2);

    const t1 = results.find((r) => r.name === "t1");
    expect(t1?.status).toBe("completed");
    expect(t1?.data).toBe(42);

    const t2 = results.find((r) => r.name === "t2");
    expect(t2?.status).toBe("completed");
    expect(t2?.data).toBe("hello");
  });

  it("handles failures gracefully", async () => {
    const runner = new TaskRunner();
    runner.add("fail", async () => {
      throw new Error("boom");
    });

    const results = await runner.runAll();
    expect(results[0].status).toBe("failed");
    expect(results[0].error).toBe("boom");
  });

  it("respects concurrency limit", async () => {
    let maxConcurrent = 0;
    let current = 0;

    const runner = new TaskRunner({ concurrency: 2 });

    for (let i = 0; i < 5; i++) {
      runner.add(`t${i}`, async () => {
        current++;
        maxConcurrent = Math.max(maxConcurrent, current);
        await new Promise((r) => setTimeout(r, 50));
        current--;
      });
    }

    await runner.runAll();
    expect(maxConcurrent).toBeLessThanOrEqual(2);
  });

  it("provides correct summary", async () => {
    const runner = new TaskRunner();
    runner.add("ok", async () => 1);
    runner.add("err", async () => {
      throw new Error("fail");
    });
    await runner.runAll();

    const summary = runner.summary();
    expect(summary.completed).toBe(1);
    expect(summary.failed).toBe(1);
  });

  it("tracks task count", () => {
    const runner = new TaskRunner();
    expect(runner.taskCount).toBe(0);
    runner.add("a", async () => 1);
    runner.add("b", async () => 2);
    expect(runner.taskCount).toBe(2);
  });
});
