// @ts-check
/**
 * Theme tokens offered as style values, without the DOM (tested in Node).
 *
 * Theme tokens compile to CSS custom properties (``color.text`` becomes
 * ``--color-text``), so a style value uses a token as ``var(--color-text)``.
 *
 * @module
 */

/**
 * The custom properties declared in ``css`` (without ``--``), sorted.
 *
 * @param {string} css
 * @returns {string[]}
 */
export function cssCustomProperties(css) {
  const names = new Set();
  for (const match of (css ?? "").matchAll(
    /(?:^|[;{\s])--([A-Za-z0-9_-]+)\s*:/g,
  )) {
    names.add(match[1]);
  }
  return [...names].sort();
}

/**
 * Token groups for CSS properties: the custom property prefixes that suit
 * each kind of property.
 */
export const PROPERTY_TOKENS = [
  {
    test: /(^|-)color$|^background$|^fill$|^stroke$|^outline$/,
    prefixes: ["color-"],
  },
  {
    test: /^(margin|padding|gap|row-gap|column-gap|inset|top|right|bottom|left)(-|$)/,
    prefixes: ["space-"],
  },
  { test: /^font-size$/, prefixes: ["font-size-"] },
  { test: /^font-family$/, prefixes: ["font-family-"] },
  { test: /^font-weight$/, prefixes: ["font-weight-"] },
  { test: /^line-height$/, prefixes: ["font-line-", "line-height-"] },
  { test: /radius$/, prefixes: ["radius-"] },
  { test: /^box-shadow$/, prefixes: ["shadow-"] },
  { test: /border(-\w+)?-width$|^border$/, prefixes: ["border-"] },
  {
    test: /^(width|max-width|min-width|height|max-height|min-height|inline-size|max-inline-size)$/,
    prefixes: ["size-", "container-", "space-"],
  },
  {
    test: /^(transition|animation)(-duration)?$/,
    prefixes: ["duration-", "motion-", "ease-"],
  },
  { test: /^z-index$/, prefixes: ["z-"] },
];

/**
 * The ``var(--…)`` values to offer for a CSS property, best matches first.
 *
 * Tokens whose prefix suits the property come first; the rest follow, so any
 * token can still be chosen.
 *
 * @param {string} property A CSS property name, e.g. ``background-color``.
 * @param {string[]} names Custom property names (see ``cssCustomProperties``).
 * @returns {string[]}
 */
export function tokenValues(property, names) {
  const key = (property ?? "").trim().toLowerCase();
  const rule = PROPERTY_TOKENS.find((entry) => entry.test.test(key));
  const suits = (/** @type {string} */ name) =>
    Boolean(rule?.prefixes.some((prefix) => name.startsWith(prefix)));
  const first = names.filter(suits);
  const rest = names.filter((name) => !suits(name));
  return [...first, ...rest].map((name) => `var(--${name})`);
}
