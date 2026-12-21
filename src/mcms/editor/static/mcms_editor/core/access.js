// @ts-check
/**
 * Who sees an element, for the page editor's "Preview as" (no DOM: tested
 * with Node). The server decides for visitors (``mcms.core.access``); this
 * only hides elements on the canvas to show what a kind of visitor would
 * see.
 *
 * Preview choices: ``""`` (everyone: editing), ``"guest"``,
 * ``"signed_in"``, ``"staff"``, or ``"group:<name>"``.
 *
 * @module
 */

/**
 * Split a list of group names written with commas.
 *
 * @param {string | null | undefined} text
 * @returns {string[]}
 */
export function groupNames(text) {
  return String(text ?? "")
    .split(",")
    .map((name) => name.trim())
    .filter(Boolean);
}

/**
 * Whether an element with this audience shows for the preview choice.
 *
 * Elements shown only to visitors matching a condition depend on fields
 * the project adds; the preview cannot know them, so it hides them (except
 * when editing).
 *
 * @param {string | null | undefined} audience The element's ``access``.
 * @param {string | null | undefined} groups Its ``access_groups``.
 * @param {string} choice The preview choice.
 * @returns {boolean}
 */
export function shownFor(audience, groups, choice) {
  if (!choice || !audience || audience === "everyone") {
    return true;
  }
  const signedIn = choice !== "guest";
  const group = choice.startsWith("group:") ? choice.slice(6) : null;
  switch (audience) {
    case "guests":
      return !signedIn;
    case "signed_in":
      return signedIn;
    case "staff":
      return choice === "staff";
    case "groups":
      return group !== null && groupNames(groups).includes(group);
    default:
      return false;
  }
}

/**
 * The preview choices for the editor's select: ``[value, label]``.
 *
 * @param {string[]} groups The site's group names.
 * @returns {[string, string][]}
 */
export function previewChoices(groups) {
  return [
    ["", "Everyone (editing)"],
    ["guest", "A guest (not signed in)"],
    ["signed_in", "A signed-in visitor"],
    ["staff", "Staff"],
    ...groups.map(
      (name) =>
        /** @type {[string, string]} */ ([
          `group:${name}`,
          `A member of ${name}`,
        ]),
    ),
  ];
}
