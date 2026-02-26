import { z } from "zod";

export const TaskStatusSchema = z.enum([
  "pending",
  "running",
  "completed",
  "failed",
  "cancelled",
]);
export type TaskStatus = z.infer<typeof TaskStatusSchema>;

export interface TaskResult<T = unknown> {
  name: string;
  status: TaskStatus;
  data?: T;
  error?: string;
  durationMs: number;
}

interface TaskEntry {
  name: string;
  fn: () => Promise<unknown>;
  status: TaskStatus;
  result?: TaskResult;
}

export interface TaskRunnerOptions {
  concurrency?: number;
}

export class TaskRunner {
  private readonly concurrency: number;
  private readonly tasks: TaskEntry[] = [];

  constructor(options: TaskRunnerOptions = {}) {
    this.concurrency = options.concurrency ?? 5;
  }

  add(name: string, fn: () => Promise<unknown>): void {
    this.tasks.push({ name, fn, status: "pending" });
  }

  get taskCount(): number {
    return this.tasks.length;
  }

  async runAll(): Promise<TaskResult[]> {
    const results: TaskResult[] = [];
    const executing = new Set<Promise<void>>();

    for (const task of this.tasks) {
      const p = this.executeTask(task).then((r) => {
        results.push(r);
        executing.delete(p);
      });
      executing.add(p);

      if (executing.size >= this.concurrency) {
        await Promise.race(executing);
      }
    }

    await Promise.all(executing);
    return results;
  }

  summary(): Record<string, number> {
    const counts: Record<string, number> = {};
    for (const t of this.tasks) {
      counts[t.status] = (counts[t.status] ?? 0) + 1;
    }
    return counts;
  }

  private async executeTask(task: TaskEntry): Promise<TaskResult> {
    task.status = "running";
    const start = performance.now();

    try {
      const data = await task.fn();
      const durationMs = Math.round(performance.now() - start);
      task.status = "completed";
      task.result = { name: task.name, status: "completed", data, durationMs };
    } catch (err) {
      const durationMs = Math.round(performance.now() - start);
      task.status = "failed";
      task.result = {
        name: task.name,
        status: "failed",
        error: err instanceof Error ? err.message : String(err),
        durationMs,
      };
    }

    return task.result!;
  }
}
