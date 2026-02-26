import { TaskRunner } from "./task-runner.js";

async function main() {
  const runner = new TaskRunner({ concurrency: 3 });

  runner.add("fetch-data", async () => {
    await sleep(300);
    return { records: 42 };
  });

  runner.add("analyze", async () => {
    await sleep(200);
    return { score: 0.95 };
  });

  runner.add("notify", async () => {
    await sleep(100);
    return { sent: true };
  });

  console.log(`Running ${runner.taskCount} tasks...`);
  const results = await runner.runAll();

  for (const r of results) {
    const icon = r.status === "completed" ? "✓" : "✗";
    console.log(`  ${icon} ${r.name}: ${JSON.stringify(r.data)} (${r.durationMs}ms)`);
  }

  console.log("\nSummary:", runner.summary());
}

function sleep(ms: number): Promise<void> {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

main().catch(console.error);
