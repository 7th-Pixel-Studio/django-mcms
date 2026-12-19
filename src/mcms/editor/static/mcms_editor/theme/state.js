// @ts-check
/**
 * Mutable state of the theme editor: selection, unsaved changes, open modal, preview timers.
 *
 * @module
 */

/** Mutable editor state shared by the modules. */
export const state = {
  selectedThemeItem: /** @type {any} */ (null),
  selectedThemeItemType: /** @type {any} */ (null),
  previewTimers: /** @type {any} */ (new Map()),
  isDirty: /** @type {any} */ (false),
  canvasDocument: /** @type {any} */ (null),
  activeThemeModal: /** @type {any} */ (null),
};
