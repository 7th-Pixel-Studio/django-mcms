// @ts-check
/**
 * Undo and redo history.
 *
 * The history keeps *snapshots*: strings that describe the whole edited
 * thing (a page's tree, or a theme), so comparing two is a string comparison
 * and a stored snapshot can never be changed by later edits. The editor
 * records the snapshot from before each change; undo hands back the latest
 * one to restore. Restoring goes through the server, which can refuse, so
 * undo and redo are two steps: `undoTarget()` says what to restore, and
 * `undone()` moves the history along once the server accepted it.
 *
 * The history does not touch the DOM, so it is tested in Node.
 *
 * @module
 */

/** How many changes can be undone, unless the editor chooses another limit. */
export const DEFAULT_HISTORY_LIMIT = 100;

export class History {
  /**
   * @param {object} [options]
   * @param {number} [options.limit] Most snapshots kept for undo.
   * @param {() => void} [options.onChange] Called when undo or redo
   *   become available or unavailable.
   */
  constructor(options = {}) {
    this.limit = options.limit ?? DEFAULT_HISTORY_LIMIT;
    this.onChange = options.onChange ?? (() => {});
    /** Snapshots to undo to, oldest first. @type {string[]} */
    this._past = [];
    /** Snapshots to redo to, the next one last. @type {string[]} */
    this._future = [];
  }

  get canUndo() {
    return this._past.length > 0;
  }

  get canRedo() {
    return this._future.length > 0;
  }

  /**
   * Record a change from `before` to `after`.
   *
   * Nothing is recorded if they are equal (a change that changed nothing).
   * A new change clears what could be redone.
   *
   * @param {string} before Snapshot before the change.
   * @param {string} after Snapshot after it.
   * @returns {boolean} Whether a change was recorded.
   */
  record(before, after) {
    if (before === after) {
      return false;
    }
    this._past.push(before);
    if (this._past.length > this.limit) {
      this._past.splice(0, this._past.length - this.limit);
    }
    this._future = [];
    this.onChange();
    return true;
  }

  /** @returns {string | null} The snapshot undo would restore. */
  undoTarget() {
    return this._past.at(-1) ?? null;
  }

  /** @returns {string | null} The snapshot redo would restore. */
  redoTarget() {
    return this._future.at(-1) ?? null;
  }

  /**
   * The undo target was restored; `current` was the state before it.
   *
   * @param {string} current
   */
  undone(current) {
    if (this._past.pop() !== undefined) {
      this._future.push(current);
      this.onChange();
    }
  }

  /**
   * The redo target was restored; `current` was the state before it.
   *
   * @param {string} current
   */
  redone(current) {
    if (this._future.pop() !== undefined) {
      this._past.push(current);
      this.onChange();
    }
  }

  /** Forget everything (e.g. after switching to another document). */
  clear() {
    this._past = [];
    this._future = [];
    this.onChange();
  }
}

/**
 * Return ``value`` as a snapshot string: JSON with object keys sorted, so two
 * equal values always give the same string whatever order their keys are in.
 *
 * @param {unknown} value Data that JSON can represent.
 * @returns {string}
 */
export function snapshot(value) {
  return JSON.stringify(value, (_key, item) => {
    if (item && typeof item === "object" && !Array.isArray(item)) {
      return Object.fromEntries(
        Object.entries(item).sort(([a], [b]) => (a < b ? -1 : a > b ? 1 : 0)),
      );
    }
    return item;
  });
}
