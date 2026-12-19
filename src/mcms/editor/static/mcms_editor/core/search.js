// @ts-check
/**
 * Matching property names against what is typed in a panel's search field.
 *
 * Case, ``-``, ``_`` and the spaces of formatted names do not matter:
 * ``align items`` finds ``align-items`` and "Align Items". Every word typed
 * must appear in the name.
 *
 * @module
 */

/**
 * The words of a name or a search, lower case, split at spaces, ``-`` and
 * ``_``.
 *
 * @param {string} text
 * @returns {string[]}
 */
export function searchWords(text) {
  return String(text ?? "")
    .toLowerCase()
    .split(/[\s_-]+/)
    .filter(Boolean);
}

/**
 * Whether ``name`` matches the search ``text`` (an empty search matches all).
 *
 * @param {string} name
 * @param {string} text
 * @returns {boolean}
 */
export function matchesSearch(name, text) {
  const words = searchWords(text);
  if (words.length === 0) {
    return true;
  }
  const haystack = searchWords(name).join(" ");
  return words.every((word) => haystack.includes(word));
}

/**
 * Compare two names alphabetically, ignoring case (for property lists).
 *
 * @param {string} a
 * @param {string} b
 * @returns {number}
 */
export function byName(a, b) {
  return a.localeCompare(b, undefined, { sensitivity: "base", numeric: true });
}
