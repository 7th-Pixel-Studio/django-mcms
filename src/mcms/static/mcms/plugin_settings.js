/**
 * Plugin settings for plugin scripts (M13a).
 *
 * MCMS writes the settings of the plugins that are on, for the page's site,
 * as JSON in <script type="application/json" id="mcms-plugin-settings">.
 * This script, loaded before the plugins' scripts, offers them:
 *
 *   const settings = window.MCMS.pluginSettings("cookie_consent");
 *   settings.message; // "We use cookies."
 *
 * A plugin without settings (or an unknown identifier) gets ``{}``. The
 * values are a copy: changing them changes nothing else.
 */
(() => {
  "use strict";

  let all = {};
  const element = document.getElementById("mcms-plugin-settings");
  if (element) {
    try {
      all = JSON.parse(element.textContent || "{}") || {};
    } catch {
      all = {};
    }
  }

  const mcms = (window.MCMS = window.MCMS || {});
  /**
   * @param {string} identifier A plugin's identifier.
   * @returns {Record<string, unknown>}
   */
  mcms.pluginSettings = (identifier) =>
    JSON.parse(JSON.stringify(all[identifier] || {}));
})();
