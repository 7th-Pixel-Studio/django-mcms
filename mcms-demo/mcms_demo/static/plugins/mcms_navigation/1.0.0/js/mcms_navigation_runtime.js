/**
 * MCMS Navigation Plugin
 *
 * Handles pagination navigation buttons by updating the URL query
 * parameters without discarding existing parameters.
 *
 * Expected attributes:
 * - class="navigation_button"
 * - data-direction="next" | "previous"
 * - data-key="destinations"
 *
 * Example:
 * ?search=kenya&destinations_page=2
 */
(() => {
  "use strict";

  /**
   * Return the current page number for a pagination key.
   *
   * Missing, invalid, or non-positive page numbers default to page 1.
   *
   * @param {URLSearchParams} params
   * @param {string} parameterName
   * @returns {number}
   */
  function getCurrentPage(params, parameterName) {
    const value = Number.parseInt(params.get(parameterName) ?? "1", 10);

    return Number.isInteger(value) && value > 0 ? value : 1;
  }

  /**
   * Navigate to the requested page while preserving other parameters.
   *
   * @param {"next" | "previous"} direction
   * @param {string} key
   */
  function navigate(direction, key, total) {
    console.log("Navigating");
    if (!key || !["next", "previous"].includes(direction) || !total) {
      return;
    }

    const url = new URL(window.location.href);
    const params = url.searchParams;
    const parameterName = `${key}_page`;

    const currentPage = getCurrentPage(params, parameterName) ?? 1;
    console.log("Current Page: ", currentPage);

    // Do not navigate to a page below page 1.
    const nextPage =
      direction === "next"
        ? currentPage + 1
        : Math.min(Math.max(1, currentPage - 1), Number(total));

    // set() updates this parameter without removing unrelated parameters.
    params.set(parameterName, String(nextPage));

    // Keep the URL fragment, if present, and navigate to the updated URL.
    window.location.assign(url.toString());
  }

  /**
   * Delegate click handling so dynamically rendered buttons also work.
   */
  document.addEventListener("click", (event) => {
    if (!(event.target instanceof Element)) {
      return;
    }

    const button = event.target.closest(".navigation_button");
    console.log("Button: ", button);

    if (!button) {
      return;
    }

    const direction = button.dataset.direction;
    const key = button.dataset.key;
    const total = button.dataset.total;

    if (!direction || !key) {
      return;
    }

    event.preventDefault();
    navigate(direction, key, total);
  });
})();
