// @ts-check
/**
 * The save queue: sends the editor's requests one at a time, in order.
 *
 * Every request is a task (an async function). Tasks run one after another,
 * so a request never overtakes an earlier one and each starts from the state
 * the previous one returned. Changes that are typed (field edits) are
 * *scheduled*: they wait a moment, a newer change to the same thing replaces
 * the waiting one, and then they join the queue. `flush()` sends everything
 * that is waiting at once (before saving, publishing, undo, or leaving).
 *
 * The queue does not touch the DOM, so it is tested in Node.
 *
 * @module
 */

/**
 * The queue's status.
 *
 * - `idle`: nothing has been sent yet;
 * - `waiting`: changes are scheduled but not sent;
 * - `saving`: a request is running or queued;
 * - `saved`: everything sent was accepted;
 * - `error`: the last request failed (until another one succeeds).
 *
 * @typedef {"idle" | "waiting" | "saving" | "saved" | "error"} QueueStatus
 */

/**
 * What `enqueue` resolves to: the task's result, or the error it threw.
 *
 * @template T
 * @typedef {{ ok: true, value: T } | { ok: false, error: Error }} TaskResult
 */

/**
 * @typedef {object} QueueOptions
 * @property {(status: QueueStatus) => void} [onChange]
 *   Called whenever the status (or the error) may have changed.
 * @property {typeof setTimeout} [setTimer] Timer function (replaced in tests).
 * @property {typeof clearTimeout} [clearTimer] Clears a timer from `setTimer`.
 */

export class SaveQueue {
  /** @param {QueueOptions} [options] */
  constructor(options = {}) {
    /** @type {(status: QueueStatus) => void} */
    this.onChange = options.onChange ?? (() => {});
    // Wrapped: browsers refuse ``setTimeout`` called as a method of another object.
    this._setTimer =
      options.setTimer ??
      ((/** @type {() => void} */ fn, /** @type {number} */ ms) =>
        setTimeout(fn, ms));
    this._clearTimer =
      options.clearTimer ?? ((/** @type {any} */ id) => clearTimeout(id));
    /**
     * Tasks waiting to run, oldest first, with what settles their promise.
     *
     * @type {Array<{run: () => Promise<TaskResult<any>>,
     *                settle: (result: TaskResult<any>) => void}>}
     */
    this._tasks = [];
    /** Scheduled changes by key. @type {Map<string, {timer: any, task: () => Promise<any>}>} */
    this._scheduled = new Map();
    this._running = false;
    /** Whether anything was ever accepted. */
    this._succeeded = false;
    /** The last failure, cleared by the next success. @type {Error | null} */
    this.lastError = null;
    /** Promises waiting for the queue to empty. @type {Array<() => void>} */
    this._idleWaiters = [];
  }

  /** @returns {QueueStatus} */
  get status() {
    if (this._running || this._tasks.length > 0) {
      return "saving";
    }
    if (this._scheduled.size > 0) {
      return "waiting";
    }
    if (this.lastError) {
      return "error";
    }
    return this._succeeded ? "saved" : "idle";
  }

  /** Whether changes are waiting, queued or being sent. */
  get busy() {
    return this._running || this._tasks.length > 0 || this._scheduled.size > 0;
  }

  /**
   * Add a task to the end of the queue.
   *
   * @template T
   * @param {() => Promise<T>} task Sends one request; throws if it failed.
   * @returns {Promise<TaskResult<T>>} Settles when the task has run.
   */
  enqueue(task) {
    return new Promise((settle) => {
      this._tasks.push({
        run: async () => {
          try {
            const value = await task();
            this._succeeded = true;
            this.lastError = null;
            return { ok: true, value };
          } catch (error) {
            this.lastError =
              error instanceof Error ? error : new Error(String(error));
            return { ok: false, error: this.lastError };
          }
        },
        settle,
      });
      this._changed();
      void this._run();
    });
  }

  /**
   * Run `task` after `delay` ms, unless another task is scheduled under the
   * same `key` first (that one replaces it and the delay starts again).
   *
   * @param {string} key What the change is about, e.g. `node-<id>`.
   * @param {number} delay Milliseconds to wait; 0 queues it at once.
   * @param {() => Promise<any>} task
   */
  schedule(key, delay, task) {
    this.cancel(key);
    if (delay <= 0) {
      void this.enqueue(task);
      return;
    }
    const timer = this._setTimer(() => {
      this._scheduled.delete(key);
      void this.enqueue(task);
    }, delay);
    this._scheduled.set(key, { timer, task });
    this._changed();
  }

  /**
   * Drop the change scheduled under `key`, if any.
   *
   * @param {string} key
   */
  cancel(key) {
    const scheduled = this._scheduled.get(key);
    if (scheduled) {
      this._clearTimer(scheduled.timer);
      this._scheduled.delete(key);
      this._changed();
    }
  }

  /**
   * Queue every scheduled change now, in the order they were scheduled.
   *
   * Tasks enqueued after this call run after them.
   */
  flushScheduled() {
    const scheduled = [...this._scheduled.values()];
    this._scheduled.clear();
    for (const { timer, task } of scheduled) {
      this._clearTimer(timer);
      void this.enqueue(task);
    }
    this._changed();
  }

  /**
   * Queue every scheduled change and wait until the queue is empty.
   *
   * @returns {Promise<void>}
   */
  flush() {
    this.flushScheduled();
    if (!this._running && this._tasks.length === 0) {
      return Promise.resolve();
    }
    return new Promise((resolve) => this._idleWaiters.push(resolve));
  }

  /** Run tasks until none are left. */
  async _run() {
    if (this._running) {
      return;
    }
    this._running = true;
    try {
      while (this._tasks.length > 0) {
        const { run, settle } = /** @type {(typeof this._tasks)[number]} */ (
          this._tasks.shift()
        );
        const result = await run();
        // The status is up to date before the caller hears the result.
        this._running = this._tasks.length > 0;
        this._changed();
        settle(result);
      }
    } finally {
      this._running = false;
      this._changed();
      const waiters = this._idleWaiters.splice(0);
      waiters.forEach((resolve) => resolve());
    }
  }

  _changed() {
    try {
      this.onChange(this.status);
    } catch (error) {
      console.error("Save status listener failed:", error);
    }
  }
}
