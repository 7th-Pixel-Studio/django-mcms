/**
 * MCMS Menu Plugin
 *
 * Makes the buttons of menus work. The renderer writes each menu as:
 *
 *   <nav class="menu" aria-label="Main menu">
 *     <button class="menu__toggle" aria-expanded="false" aria-controls="ID-list">Menu</button>
 *     <ul class="menu__list" id="ID-list">
 *       <li class="menu__item"><a class="menu__link" href="…">…</a>
 *         <button class="menu__expand" aria-expanded="false" aria-controls="ID-1">…</button>
 *         <ul class="menu__submenu" id="ID-1">…</ul>
 *       </li>
 *     </ul>
 *   </nav>
 *
 * Without this script every link shows on narrow screens and sub-menus open
 * on hover and keyboard focus on wide ones. This script adds
 * ``mcms-menu-ready`` to ``<html>`` (the theme's CSS then hides closed
 * lists) and:
 *
 * - a button opens or closes the list it controls (``is-open``,
 *   ``aria-expanded``); opening a sub-menu closes its open siblings;
 * - on narrow screens the open menu is a panel over the page, just below
 *   its button: ``--mcms-menu-top`` follows the button while it is open
 *   (scrolling, resizing), so the header and the content do not move;
 * - choosing a link follows it and closes the menu;
 * - Escape closes the sub-menu around the focus (or the whole menu) and
 *   moves the focus back to its button;
 * - a click outside a menu closes it.
 */
(() => {
  "use strict";

  const READY = "mcms-menu-ready";
  const OPEN = "is-open";

  /**
   * Return the list a button controls.
   *
   * @param {Element} button
   * @returns {HTMLElement | null}
   */
  function controlled(button) {
    const id = button.getAttribute("aria-controls");
    return id ? document.getElementById(id) : null;
  }

  /**
   * Open or close the list ``button`` controls.
   *
   * @param {Element} button
   * @param {boolean} open
   */
  function setOpen(button, open) {
    const list = controlled(button);
    if (!list) {
      return;
    }
    list.classList.toggle(OPEN, open);
    button.setAttribute("aria-expanded", String(open));
    if (!open) {
      // Closing a list closes what is open inside it.
      list
        .querySelectorAll('[aria-expanded="true"]')
        .forEach((inner) => setOpen(inner, false));
    }
  }

  /**
   * Close everything open in ``menu``: its sub-menus and its list.
   *
   * @param {Element} menu
   */
  function closeMenu(menu) {
    menu
      .querySelectorAll('[aria-expanded="true"]')
      .forEach((button) => setOpen(button, false));
  }

  /**
   * Put the open narrow-screen list of each menu just below its button.
   */
  function placePanels() {
    document
      .querySelectorAll('.menu__toggle[aria-expanded="true"]')
      .forEach((button) => {
        const list = controlled(button);
        if (list) {
          const bottom = Math.max(0, button.getBoundingClientRect().bottom);
          list.style.setProperty("--mcms-menu-top", `${Math.round(bottom)}px`);
        }
      });
  }

  let placing = false;
  /** Place the panels at the next frame (once, however many events come). */
  function placeSoon() {
    if (!placing) {
      placing = true;
      window.requestAnimationFrame(() => {
        placing = false;
        placePanels();
      });
    }
  }
  window.addEventListener("scroll", placeSoon, { passive: true });
  window.addEventListener("resize", placeSoon);

  document.addEventListener("click", (event) => {
    const target = /** @type {Element} */ (event.target);
    const button = target.closest(".menu__toggle, .menu__expand");
    if (button) {
      const open = button.getAttribute("aria-expanded") !== "true";
      if (open && button.classList.contains("menu__expand")) {
        // One sub-menu open at a time on each level.
        const item = button.closest(".menu__item");
        item?.parentElement
          ?.querySelectorAll(
            ':scope > .menu__item > .menu__expand[aria-expanded="true"]',
          )
          .forEach((other) => setOpen(other, false));
      }
      setOpen(button, open);
      if (button.classList.contains("menu__toggle")) {
        placePanels();
      }
      return;
    }
    // Choosing a link follows it (the browser's default) and closes the
    // menu, also for links to a part of the same page (#…).
    const link = target.closest(".menu__link");
    if (link) {
      const menu = link.closest(".menu");
      if (menu) {
        closeMenu(menu);
      }
      return;
    }
    document.querySelectorAll(".menu").forEach((menu) => {
      if (!menu.contains(target)) {
        closeMenu(menu);
      }
    });
  });

  // Coming back with the browser's Back button can show the page as it was
  // left, with the menu open: close it.
  window.addEventListener("pageshow", () => {
    document.querySelectorAll(".menu").forEach(closeMenu);
  });

  document.addEventListener("keydown", (event) => {
    if (event.key !== "Escape") {
      return;
    }
    const focused = document.activeElement;
    const menu = focused?.closest(".menu");
    if (!menu) {
      return;
    }
    // A button whose list is open closes it; otherwise the nearest open
    // list around the focus closes, and its button takes the focus.
    let button = null;
    if (focused.getAttribute("aria-expanded") === "true") {
      button = focused;
    } else {
      const list = focused.closest(`.${OPEN}`);
      button =
        list && menu.contains(list)
          ? menu.querySelector(`[aria-controls="${list.id}"]`)
          : null;
    }
    if (button) {
      setOpen(button, false);
      /** @type {HTMLElement} */ (button).focus();
    }
  });

  document.documentElement.classList.add(READY);
})();
