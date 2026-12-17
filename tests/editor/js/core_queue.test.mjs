// Tests of the save queue (run: node --test tests/editor/js/*.test.mjs).
import assert from "node:assert/strict";
import { test } from "node:test";

import { SaveQueue } from "../../../src/mcms/editor/static/mcms_editor/core/queue.js";

/** Fake timers: nothing fires until `fire()` is called. */
function fakeTimers() {
  const timers = new Map();
  let next = 1;
  return {
    setTimer: (fn) => {
      const id = next++;
      timers.set(id, fn);
      return id;
    },
    clearTimer: (id) => timers.delete(id),
    fire() {
      const due = [...timers.values()];
      timers.clear();
      due.forEach((fn) => fn());
    },
    get count() {
      return timers.size;
    },
  };
}

/** A task that resolves when `release()` is called, recording its runs. */
function deferredTask(log, name) {
  let release;
  const done = new Promise((resolve) => (release = resolve));
  return {
    task: async () => {
      log.push(`start ${name}`);
      await done;
      log.push(`end ${name}`);
      return name;
    },
    release: () => release(),
  };
}

test("tasks run one at a time, in order", async () => {
  const log = [];
  const queue = new SaveQueue();
  const first = deferredTask(log, "a");
  const second = deferredTask(log, "b");

  const a = queue.enqueue(first.task);
  const b = queue.enqueue(second.task);
  await Promise.resolve();
  assert.deepEqual(log, ["start a"]);
  assert.equal(queue.status, "saving");

  second.release();
  first.release();
  assert.deepEqual(await a, { ok: true, value: "a" });
  assert.deepEqual(await b, { ok: true, value: "b" });
  assert.deepEqual(log, ["start a", "end a", "start b", "end b"]);
  assert.equal(queue.status, "saved");
  assert.equal(queue.busy, false);
});

test("a failure is reported and cleared by the next success", async () => {
  const queue = new SaveQueue();
  const failed = await queue.enqueue(async () => {
    throw new Error("refused");
  });
  assert.equal(failed.ok, false);
  assert.equal(failed.error.message, "refused");
  assert.equal(queue.status, "error");
  assert.equal(queue.lastError?.message, "refused");

  await queue.enqueue(async () => 1);
  assert.equal(queue.status, "saved");
  assert.equal(queue.lastError, null);
});

test("a failed task does not stop the ones after it", async () => {
  const queue = new SaveQueue();
  const ran = [];
  queue.enqueue(async () => {
    throw new Error("x");
  });
  const after = await queue.enqueue(async () => ran.push("after"));
  assert.equal(after.ok, true);
  assert.deepEqual(ran, ["after"]);
});

test("the status starts idle", () => {
  assert.equal(new SaveQueue().status, "idle");
});

test("scheduled changes wait, and a newer one replaces the waiting one", async () => {
  const timers = fakeTimers();
  const queue = new SaveQueue(timers);
  const sent = [];

  queue.schedule("node-1", 2000, async () => sent.push("old"));
  queue.schedule("node-1", 2000, async () => sent.push("new"));
  queue.schedule("node-2", 2000, async () => sent.push("other"));
  assert.equal(timers.count, 2);
  assert.equal(queue.status, "waiting");
  assert.equal(queue.busy, true);

  timers.fire();
  await queue.flush();
  assert.deepEqual(sent.sort(), ["new", "other"]);
  assert.equal(queue.status, "saved");
});

test("a delay of 0 queues the task at once", async () => {
  const timers = fakeTimers();
  const queue = new SaveQueue(timers);
  const sent = [];
  queue.schedule("k", 0, async () => sent.push(1));
  assert.equal(timers.count, 0);
  await queue.flush();
  assert.deepEqual(sent, [1]);
});

test("cancel drops a waiting change", async () => {
  const timers = fakeTimers();
  const queue = new SaveQueue(timers);
  const sent = [];
  queue.schedule("k", 500, async () => sent.push(1));
  queue.cancel("k");
  assert.equal(timers.count, 0);
  assert.equal(queue.status, "idle");
  await queue.flush();
  assert.deepEqual(sent, []);
});

test("flush sends waiting changes before tasks queued after it", async () => {
  const timers = fakeTimers();
  const queue = new SaveQueue(timers);
  const sent = [];
  queue.schedule("edit", 2000, async () => sent.push("edit"));

  queue.flushScheduled();
  await queue.enqueue(async () => sent.push("save"));

  assert.deepEqual(sent, ["edit", "save"]);
  assert.equal(timers.count, 0);
});

test("flush resolves once the queue is empty", async () => {
  const log = [];
  const queue = new SaveQueue();
  const slow = deferredTask(log, "slow");
  queue.enqueue(slow.task);
  let flushed = false;
  const waiting = queue.flush().then(() => (flushed = true));
  await Promise.resolve();
  assert.equal(flushed, false);
  slow.release();
  await waiting;
  assert.equal(flushed, true);
  assert.deepEqual(log, ["start slow", "end slow"]);
});

test("listeners hear about status changes, and a broken one does no harm", async () => {
  const seen = [];
  const queue = new SaveQueue({
    onChange: (status) => {
      seen.push(status);
      if (status === "saving") {
        throw new Error("listener bug");
      }
    },
  });
  const original = console.error;
  console.error = () => {};
  try {
    await queue.enqueue(async () => 1);
  } finally {
    console.error = original;
  }
  assert.ok(seen.includes("saving"));
  assert.equal(seen.at(-1), "saved");
});
