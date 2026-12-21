// @ts-check
/**
 * A theme as the file it is exported as (``mcms.design.transfer``): the
 * editor's working copy, with the format number and without the editor's
 * top-level copy of the breakpoints (they are in ``metadata.responsive``).
 * No DOM: tested with Node.
 *
 * @module
 */

/** The format number of theme files. */
export const THEME_FORMAT = 1;

/**
 * Return the file name and text of a theme.
 *
 * @param {Record<string, any>} theme The theme in its JSON form.
 * @returns {{name: string, text: string}}
 */
export function themeFile(theme) {
  /** @type {Record<string, any>} */
  const data = { mcms_theme_format: THEME_FORMAT, ...theme };
  delete data.breakpoints;
  const identifier = String(theme.metadata?.identifier || "theme");
  return {
    name: `${identifier}.json`,
    text: `${JSON.stringify(data, null, 2)}\n`,
  };
}
