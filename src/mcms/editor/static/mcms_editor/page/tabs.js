// @ts-check
/**
 * The Properties / Components tabs.
 *
 * @module
 */

import { state } from "./state.js";

export function initializeTabs() {
  const tabs = document.querySelector(".editor-tabs");

  tabs.addEventListener("click", (event) => {
    const element = /** @type {Element} */ (event.target).closest("button");

    if (!element || !tabs.contains(element)) {
      return;
    }

    activateTab(element.dataset.tab);
  });
}

export function activateTab(tabName) {
  state.activeTab = tabName;

  document.querySelectorAll(".editor-tab").forEach((tab) => {
    tab.classList.toggle(
      "is-active",
      /** @type {HTMLElement} */ (tab).dataset.tab == tabName,
    );
  });

  document.querySelectorAll(".editor-tab-panel").forEach((panel) => {
    /** @type {HTMLElement} */ (panel).hidden =
      /** @type {HTMLElement} */ (panel).dataset.tabPanel !== tabName;
  });
}
