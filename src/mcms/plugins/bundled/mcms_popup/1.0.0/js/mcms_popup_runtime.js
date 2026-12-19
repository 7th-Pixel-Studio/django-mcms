/**
 * MCMS Popup Interaction Runtime
 *
 * Connects buttons to keyed modal, dialog, toast, and alert components.
 * This runtime centralizes popup behavior without requiring individual
 * event handlers on every button.
 *
 * Trigger button attributes:
 *
 *   data-mcms-popup-key="trip-confirmation"
 *   data-mcms-popup-type="modal|dialog|toast|alert"
 *
 * Popup target attribute:
 *
 *   data-key="trip-confirmation"
 *
 * Close button attribute:
 *
 *   data-mcms-popup-close-key="trip-confirmation"
 *
 * Native HTML dialog behavior:
 *
 *   modal  -> showModal() / close()
 *   dialog -> show() / close()
 *
 * Toast duration is currently four seconds. Configurable page-level
 * and per-component settings can be added later.
 */
(() => {
  "use strict";

  const RUNTIME_KEY = "__mcmsPopupRuntimeInitialized";

  /**
   * Default toast visibility duration in milliseconds.
   *
   * This is a temporary runtime default. Page-level and component-level
   * configuration can replace it in a later implementation.
   */
  const DEFAULT_TOAST_DURATION = 4000;

  /**
   * Popup types supported by the runtime.
   */
  const SUPPORTED_POPUP_TYPES = new Set(["modal", "dialog", "toast", "alert"]);

  /**
   * Stores active toast timers by their target elements.
   *
   * A Map prevents repeated triggers from creating multiple timers
   * for the same toast.
   */
  const toastTimers = new Map();

  /**
   * Avoid registering document listeners more than once if the runtime
   * script is accidentally included multiple times.
   */
  if (window[RUNTIME_KEY]) {
    return;
  }

  window[RUNTIME_KEY] = true;

  /**
   * Log a recoverable configuration or runtime issue.
   *
   * Errors are reported through the browser console without interrupting
   * the rest of the page.
   *
   * @param {string} message Human-readable diagnostic message.
   * @param {Record<string, unknown>} [details] Additional context.
   */
  function warn(message, details = {}) {
    console.warn(`[MCMS Popup Runtime] ${message}`, details);
  }

  /**
   * Find a popup target using its data-key attribute.
   *
   * Attribute values are compared directly rather than interpolated
   * into a CSS selector. This avoids selector escaping issues when
   * popup keys contain special characters.
   *
   * Popup keys must be unique. If duplicate keys are found, the runtime
   * refuses to choose a target because the intended target is ambiguous.
   *
   * @param {string} key The popup target key.
   * @returns {Element | null} The unique target, or null if missing/ambiguous.
   */
  function findTarget(key) {
    if (!key) {
      return null;
    }

    const matches = Array.from(document.querySelectorAll("[data-key]")).filter(
      (element) => {
        return element.getAttribute("data-key") === key;
      },
    );

    if (matches.length === 0) {
      return null;
    }

    if (matches.length > 1) {
      warn("Multiple popup targets use the same data-key.", {
        key,
        count: matches.length,
      });

      return null;
    }

    return matches[0];
  }

  /**
   * Cancel a pending toast dismissal timer.
   *
   * @param {Element} target The toast target.
   */
  function clearToastTimer(target) {
    const timer = toastTimers.get(target);

    if (timer !== undefined) {
      window.clearTimeout(timer);
      toastTimers.delete(target);
    }
  }

  /**
   * Show a toast or alert notification.
   *
   * Toasts are automatically dismissed after the default duration.
   * Alerts remain visible until explicitly closed.
   *
   * @param {Element} target The notification element.
   * @param {"toast" | "alert"} popupType The notification type.
   */
  function showNotification(target, popupType) {
    target.setAttribute("data-mcms-popup-type", popupType);
    target.hidden = false;
    target.removeAttribute("aria-hidden");

    // Clear any previous timer before starting a new toast lifecycle.
    clearToastTimer(target);

    if (popupType === "toast") {
      const timer = window.setTimeout(() => {
        hideNotification(target);
      }, DEFAULT_TOAST_DURATION);

      toastTimers.set(target, timer);
    }
  }

  /**
   * Hide a toast or alert notification.
   *
   * @param {Element} target The notification element.
   */
  function hideNotification(target) {
    clearToastTimer(target);

    target.hidden = true;
    target.setAttribute("aria-hidden", "true");
  }

  /**
   * Open a popup target according to the requested popup type.
   *
   * Modal and dialog targets must be native HTMLDialogElement instances.
   *
   * @param {Element} target The resolved popup target.
   * @param {string} popupType The requested popup type.
   */
  function openTarget(target, popupType) {
    if (!SUPPORTED_POPUP_TYPES.has(popupType)) {
      warn("Unsupported popup type on trigger button.", {
        popupType,
        target,
      });

      return;
    }

    if (popupType === "modal" || popupType === "dialog") {
      if (!(target instanceof HTMLDialogElement)) {
        warn(
          `A "${popupType}" target must render as a native <dialog> element.`,
          {
            key: target.getAttribute("data-key"),
            tagName: target.tagName,
          },
        );

        return;
      }

      // Do not attempt to open a dialog that is already open.
      if (target.open) {
        return;
      }

      try {
        if (popupType === "modal") {
          // Opens the dialog modally, with a browser-managed backdrop.
          target.showModal();
        } else {
          // Opens the dialog without making the rest of the page inert.
          target.show();
        }
      } catch (error) {
        warn(`Unable to open the ${popupType} target.`, {
          key: target.getAttribute("data-key"),
          error,
        });
      }

      return;
    }

    // Toast and alert targets use visibility-based behavior.
    showNotification(target, popupType);
  }

  /**
   * Close a popup target.
   *
   * Native dialogs are closed through their close() method.
   * Toasts and alerts are hidden and have any pending timers cleared.
   *
   * @param {Element} target The resolved popup target.
   */
  function closeTarget(target) {
    const popupType = target.getAttribute("data-mcms-popup-type") || "";

    if (target instanceof HTMLDialogElement) {
      if (target.open) {
        target.close();
      }

      return;
    }

    if (popupType === "toast" || popupType === "alert") {
      hideNotification(target);
      return;
    }

    warn("Unable to determine how to close this popup target.", {
      key: target.getAttribute("data-key"),
      popupType,
      tagName: target.tagName,
    });
  }

  /**
   * Handle a button that requests a popup to open.
   *
   * Required attributes:
   *
   *   data-mcms-popup-key
   *   data-mcms-popup-type
   *
   * @param {Element} button The trigger button.
   */
  function handleOpen(button) {
    const key = button.getAttribute("data-mcms-popup-key")?.trim() ?? "";

    const popupType =
      button.getAttribute("data-mcms-popup-type")?.trim().toLowerCase() ?? "";

    if (!key || !popupType) {
      warn(
        "A popup trigger requires both data-mcms-popup-key and data-mcms-popup-type.",
        {
          button,
          key,
          popupType,
        },
      );

      return;
    }

    if (!SUPPORTED_POPUP_TYPES.has(popupType)) {
      warn("The trigger specifies an unsupported popup type.", {
        key,
        popupType,
      });

      return;
    }

    const target = findTarget(key);

    if (!target) {
      warn("No unique popup target was found for the trigger key.", {
        key,
        popupType,
      });

      return;
    }

    openTarget(target, popupType);
  }

  /**
   * Handle a button that requests a popup to close.
   *
   * Required attribute:
   *
   *   data-mcms-popup-close-key
   *
   * The popup type does not need to be repeated on the close button.
   * The runtime determines the closing behavior from the target element.
   *
   * @param {Element} button The close button.
   */
  function handleClose(button) {
    const key = button.getAttribute("data-mcms-popup-close-key")?.trim() ?? "";

    if (!key) {
      warn("A popup close button has an empty data-mcms-popup-close-key.", {
        button,
      });

      return;
    }

    const target = findTarget(key);

    if (!target) {
      warn("No unique popup target was found for the close key.", {
        key,
      });

      return;
    }

    closeTarget(target);
  }

  /**
   * Initialize popup targets after the document is ready.
   *
   * Native dialog elements are left to the browser's dialog API.
   * Other elements carrying data-key are initially hidden.
   *
   * IMPORTANT:
   * MCMS should reserve data-key for popup target components. If other
   * component types use data-key, narrow this selector or add a dedicated
   * marker attribute for popup targets.
   */
  function initializeTargets() {
    document.querySelectorAll("[data-key]").forEach((target) => {
      if (target instanceof HTMLDialogElement) {
        return;
      }

      clearToastTimer(target);

      target.hidden = true;
      target.setAttribute("aria-hidden", "true");
    });
  }

  /**
   * Register one delegated click listener.
   *
   * Event delegation supports both existing buttons and buttons inserted
   * dynamically after the runtime has initialized.
   */
  document.addEventListener("click", (event) => {
    if (!(event.target instanceof Element)) {
      return;
    }

    // Close actions take priority if an element has both attribute sets.
    const closeButton = event.target.closest("[data-mcms-popup-close-key]");

    if (closeButton) {
      event.preventDefault();
      handleClose(closeButton);
    }

    const openButton = event.target.closest(
      "[data-mcms-popup-key][data-mcms-popup-type]",
    );

    if (openButton) {
      event.preventDefault();
      handleOpen(openButton);
    }
  });

  /**
   * Native dialogs already handle their own closed state when dismissed
   * through Escape or their close() method.
   *
   * Initialize notification visibility once the DOM is available.
   */
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", initializeTargets, {
      once: true,
    });
  } else {
    initializeTargets();
  }
})();
