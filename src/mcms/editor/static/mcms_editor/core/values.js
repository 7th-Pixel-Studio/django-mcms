// @ts-check
/**
 * Value helpers without the DOM, shared by the editors (and tested with
 * ``node --test``).
 *
 * @module
 */

/**
 * ``font_size`` → ``Font Size``.
 *
 * @param {string} name
 * @returns {string}
 */
export function formatPropertyName(name) {
  return name
    .replaceAll("_", " ")
    .replace(/\b\w/g, (character) => character.toUpperCase());
}

/**
 * Convert text from an input back to the type of the value it edits.
 *
 * @param {string} value
 * @param {unknown} originalValue
 * @returns {unknown}
 */
export function coerceValue(value, originalValue) {
  if (typeof originalValue === "boolean") {
    return value === "true";
  }
  if (typeof originalValue === "number") {
    const number = Number(value);
    return Number.isNaN(number) ? originalValue : number;
  }
  return value;
}

/**
 * The last part of a dotted identifier: ``color.accent`` → ``accent``.
 *
 * @param {string | null | undefined} identifier
 * @returns {string}
 */
export function getIdentifierLabel(identifier) {
  if (!identifier) {
    return "";
  }
  const parts = identifier.split(".");
  return parts[parts.length - 1];
}

/**
 * ``#RRGGBB`` (lower case) from text with or without ``#``, else ``null``.
 * Used by the colour picker, which only understands six digits.
 *
 * @param {unknown} value
 * @returns {string | null}
 */
export function normalizeColorValue(value) {
  if (typeof value !== "string") {
    return null;
  }
  const normalized = value.trim();
  if (/^#[0-9a-fA-F]{6}$/.test(normalized)) {
    return normalized.toLowerCase();
  }
  if (/^[0-9a-fA-F]{6}$/.test(normalized)) {
    return `#${normalized.toLowerCase()}`;
  }
  return null;
}

/**
 * A CSS property or style name: letters, digits, ``_`` and ``-``.
 *
 * @param {string} identifier
 * @returns {boolean}
 */
export function isValidThemePropertyIdentifier(identifier) {
  return /^[a-zA-Z_][a-zA-Z0-9_-]*$/.test(identifier);
}

/**
 * A token identifier ``group.name``: the group starts with a letter; later
 * segments may start with a digit (``space.2xl``, ADR-008 Amendment 1).
 *
 * @param {string} identifier
 * @returns {boolean}
 */
export function isValidThemeTokenIdentifier(identifier) {
  return /^[a-zA-Z_][a-zA-Z0-9_-]*(\.[a-zA-Z0-9_][a-zA-Z0-9_-]*)*$/.test(
    identifier,
  );
}

/**
 * The value of a chosen ``<option>``, with its own type.
 *
 * Option values are text; a choice field also lists its ``values`` with their
 * types (e.g. the numbers of a heading's level), so the editor sends ``2``,
 * not ``"2"``. Without a match the text is returned.
 *
 * @param {string} selected The option's value.
 * @param {unknown[] | undefined} values The field's typed values.
 * @returns {unknown}
 */
export function choiceValue(selected, values) {
  const match = (values ?? []).find((value) => String(value) === selected);
  return match === undefined ? selected : match;
}

/**
 * Read what was typed into a number field: a number, or a data expression
 * (``--page.pages--``) that gives one when the page renders.
 *
 * @param {string} text
 * @param {{integer?: boolean}} [options] ``integer``: whole numbers only.
 * @returns {{valid: boolean, value: number | string | null}} ``value`` is
 *   ``null`` for an empty field, a number, or the expression (a string).
 */
export function numberFieldValue(text, options = {}) {
  const trimmed = text.trim();
  if (trimmed === "") {
    return { valid: true, value: null };
  }
  if (/^--.+--$/.test(trimmed)) {
    return { valid: true, value: trimmed };
  }
  if (!/^[+-]?(\d+\.?\d*|\.\d+)([eE][+-]?\d+)?$/.test(trimmed)) {
    return { valid: false, value: null };
  }
  const number = Number(trimmed);
  if (
    !Number.isFinite(number) ||
    (options.integer && !Number.isInteger(number))
  ) {
    return { valid: false, value: null };
  }
  return { valid: true, value: number };
}
