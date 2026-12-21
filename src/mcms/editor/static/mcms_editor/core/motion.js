// @ts-check
/**
 * Rules for animations and effects shared by the page and theme editors
 * (no DOM: tested with Node). The server checks the same rules
 * (``mcms.design.motion`` and ``mcms.design.checker``).
 *
 * @module
 */

/** A duration or delay: a number with ``ms`` or ``s``. */
const DURATION = /^\d{1,5}(?:\.\d{1,3})?(?:ms|s)$/;

/** Animation and effect names. */
const NAME = /^[a-z0-9][a-z0-9-]*$/;

/** One keyframe selector part: ``from``, ``to`` or a percentage. */
const FRAME_PART = String.raw`(?:from|to|\d{1,3}(?:\.\d+)?%)`;

/** Keyframes: parts separated by commas (``0%, 100%``). */
const FRAME = new RegExp(`^${FRAME_PART}(?:\\s*,\\s*${FRAME_PART})*$`);

/**
 * Whether ``value`` is empty or a duration such as ``600ms`` or ``0.6s``.
 *
 * @param {string} value
 * @returns {boolean}
 */
export function isMotionDuration(value) {
  return value === "" || DURATION.test(value);
}

/**
 * Whether ``name`` may name an animation or effect.
 *
 * @param {string} name
 * @returns {boolean}
 */
export function isMotionName(name) {
  return NAME.test(name);
}

/**
 * Whether ``frame`` is a keyframe selector.
 *
 * @param {string} frame
 * @returns {boolean}
 */
export function isKeyframe(frame) {
  return FRAME.test(frame.trim());
}

/**
 * Sort keyframes as they play: ``from`` (0%) first, ``to`` (100%) last.
 *
 * @param {string} a
 * @param {string} b
 * @returns {number}
 */
export function byKeyframe(a, b) {
  return keyframePosition(a) - keyframePosition(b);
}

/**
 * The position of a keyframe selector (its first part), from 0 to 100.
 *
 * @param {string} frame
 * @returns {number}
 */
export function keyframePosition(frame) {
  const first = frame.split(",")[0].trim();
  if (first === "from") {
    return 0;
  }
  if (first === "to") {
    return 100;
  }
  return Number.parseFloat(first);
}

/**
 * Return a style's effects with ``name`` switched on or off, in the theme's
 * order. Effects the theme no longer has are kept at the end.
 *
 * @param {string[]} current The effects the style has.
 * @param {string} name
 * @param {boolean} on
 * @param {string[]} order The theme's effects.
 * @returns {string[]}
 */
export function toggleEffect(current, name, on, order) {
  const chosen = new Set(current);
  if (on) {
    chosen.add(name);
  } else {
    chosen.delete(name);
  }
  return [
    ...order.filter((item) => chosen.has(item)),
    ...current.filter((item) => !order.includes(item) && chosen.has(item)),
  ];
}
