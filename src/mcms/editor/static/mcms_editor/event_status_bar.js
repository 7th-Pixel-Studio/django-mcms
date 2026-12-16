/**
 * MCMS Editor Event Console.
 *
 * Displays the latest editor event in a fixed status bar and provides
 * a scrollable modal containing the event history.
 *
 * Expected event structure:
 * {
 *     id: string,
 *     severity: "debug" | "info" | "success" | "warning" | "error" | "fatal",
 *     code: string,
 *     message: string,
 *     operation: string,
 *     timestamp: string,
 *     details: string | null,
 *     traceback: string | null
 * }
 */
(() => {
  "use strict";

  const SEVERITIES = new Set([
    "debug",
    "info",
    "success",
    "warning",
    "error",
    "fatal",
  ]);

  const elements = {
    initialEvents: document.getElementById("mcms-editor-events-data"),
    statusMessage: document.getElementById("mcms-event-status-message"),
    statusIndicator: document.getElementById("mcms-event-status-indicator"),
    statusCount: document.getElementById("mcms-event-status-count"),
    openButton: document.getElementById("mcms-event-console-open"),
    closeButton: document.getElementById("mcms-event-console-close"),
    dismissButton: document.getElementById("mcms-event-console-dismiss"),
    dialog: document.getElementById("mcms-event-console"),
    consoleList: document.getElementById("mcms-event-console-list"),
    consoleSummary: document.getElementById("mcms-event-console-summary"),
  };

  // Do not initialize if the status bar partial is not on this page.
  if (
    !elements.statusMessage ||
    !elements.statusIndicator ||
    !elements.openButton ||
    !elements.dialog ||
    !elements.consoleList
  ) {
    return;
  }

  /** @type {Array<Record<string, unknown>>} */
  const eventHistory = [];

  /** @type {Set<string>} */
  const knownEventIds = new Set();

  /**
   * Normalize severity values so unexpected values cannot create
   * arbitrary CSS classes.
   *
   * @param {unknown} severity
   * @returns {string}
   */
  function normalizeSeverity(severity) {
    const value = String(severity ?? "info").toLowerCase();

    return SEVERITIES.has(value) ? value : "info";
  }

  /**
   * Create an element and optionally assign safe text content.
   *
   * Text is inserted with textContent rather than innerHTML so event
   * messages and tracebacks cannot inject executable markup.
   *
   * @param {string} tagName
   * @param {string} className
   * @param {unknown} text
   * @returns {HTMLElement}
   */
  function createTextElement(tagName, className, text) {
    const element = document.createElement(tagName);

    if (className) {
      element.className = className;
    }

    if (text !== null && text !== undefined) {
      element.textContent = String(text);
    }

    return element;
  }

  /**
   * Format a timestamp for the user's local timezone.
   *
   * @param {unknown} value
   * @returns {string}
   */
  function formatTimestamp(value) {
    if (!value) {
      return "Time unavailable";
    }

    const date = new Date(String(value));

    if (Number.isNaN(date.getTime())) {
      return String(value);
    }

    return new Intl.DateTimeFormat(undefined, {
      dateStyle: "medium",
      timeStyle: "medium",
    }).format(date);
  }

  /**
   * Add one event to the history, ignoring duplicate IDs.
   *
   * @param {Record<string, unknown>} event
   * @returns {boolean} Whether the event was added.
   */
  function addEvent(event) {
    if (!event || typeof event !== "object") {
      return false;
    }

    // Events from the backend should have stable IDs. If an ID is
    // absent, generate a client-side key for local deduplication.
    const id = event.id
      ? String(event.id)
      : `local-${Date.now()}-${Math.random()}`;

    if (knownEventIds.has(id)) {
      return false;
    }

    knownEventIds.add(id);

    eventHistory.push({
      ...event,
      id,
      severity: normalizeSeverity(event.severity),
      message: String(event.message ?? "No message provided."),
    });

    return true;
  }

  /**
   * Update the fixed status bar to reflect the latest event.
   */
  function renderStatusBar() {
    const count = eventHistory.length;
    const latest = eventHistory[count - 1];

    elements.statusCount.textContent = `${count} ${count === 1 ? "event" : "events"}`;

    elements.statusMessage.className = "mcms-event-status-message";

    elements.statusIndicator.className = "mcms-event-indicator";

    if (!latest) {
      elements.statusMessage.textContent = "Ready";
      elements.statusIndicator.classList.add("severity-info");
      return;
    }

    const severity = normalizeSeverity(latest.severity);

    elements.statusMessage.textContent = latest.message;
    elements.statusMessage.classList.add(`severity-${severity}`);

    elements.statusIndicator.classList.add(`severity-${severity}`);
  }

  /**
   * Append optional details and traceback to an event entry.
   *
   * The details are expandable to keep the event history compact.
   *
   * @param {HTMLElement} entry
   * @param {Record<string, unknown>} event
   */
  function appendEventDetails(entry, event) {
    const details = event.details ? String(event.details) : "";

    const traceback = event.traceback ? String(event.traceback) : "";

    if (!details && !traceback) {
      return;
    }

    const content = createTextElement("div", "mcms-event-details", null);

    if (details) {
      content.appendChild(createTextElement("p", "", details));
    }

    if (traceback) {
      content.appendChild(createTextElement("h4", "", "Traceback"));

      content.appendChild(createTextElement("pre", "", traceback));
    }

    entry.appendChild(content);
  }

  /**
   * Render one event as an expandable console entry.
   *
   * @param {Record<string, unknown>} event
   * @returns {HTMLElement}
   */
  function renderEvent(event) {
    const severity = normalizeSeverity(event.severity);

    const entry = createTextElement(
      "details",
      `mcms-event-entry severity-${severity}`,
      null,
    );

    const summary = document.createElement("summary");

    const header = createTextElement("span", "mcms-event-entry-header", null);

    header.appendChild(
      createTextElement(
        "span",
        `mcms-event-severity severity-${severity}`,
        severity,
      ),
    );

    header.appendChild(
      createTextElement(
        "span",
        "mcms-event-timestamp",
        formatTimestamp(event.timestamp),
      ),
    );

    if (event.operation) {
      header.appendChild(
        createTextElement(
          "span",
          "mcms-event-operation",
          String(event.operation),
        ),
      );
    }

    summary.appendChild(header);

    summary.appendChild(
      createTextElement("p", "mcms-event-message", event.message),
    );

    if (event.code) {
      summary.appendChild(
        createTextElement(
          "div",
          "mcms-event-code",
          `Code: ${String(event.code)}`,
        ),
      );
    }

    entry.appendChild(summary);
    appendEventDetails(entry, event);

    return entry;
  }

  /**
   * Render the complete history, newest event first.
   */
  function renderConsole() {
    elements.consoleList.replaceChildren();

    const count = eventHistory.length;

    elements.consoleSummary.textContent = `${count} ${count === 1 ? "event" : "events"} recorded`;

    if (count === 0) {
      elements.consoleList.appendChild(
        createTextElement(
          "p",
          "mcms-event-console-empty",
          "No events to display.",
        ),
      );

      return;
    }

    // History is stored chronologically; display the newest event first.
    for (let index = count - 1; index >= 0; index -= 1) {
      elements.consoleList.appendChild(renderEvent(eventHistory[index]));
    }
  }

  /**
   * Add one event or a list of events and refresh the UI.
   *
   * @param {unknown} events
   */
  function addEvents(events) {
    const incoming = Array.isArray(events) ? events : [events];

    let changed = false;

    for (const event of incoming) {
      changed = addEvent(event) || changed;
    }

    if (!changed) {
      return;
    }

    renderStatusBar();

    // Keep the open console current if events arrive while it is open.
    if (elements.dialog.open) {
      renderConsole();
    }
  }

  /**
   * Open the console modal.
   */
  function openConsole() {
    renderConsole();

    if (!elements.dialog.open) {
      elements.dialog.showModal();
    }
  }

  /**
   * Close the console modal.
   */
  function closeConsole() {
    if (elements.dialog.open) {
      elements.dialog.close();
    }
  }

  elements.openButton.addEventListener("click", openConsole);

  elements.closeButton?.addEventListener("click", closeConsole);
  elements.dismissButton?.addEventListener("click", closeConsole);

  // Close when the user clicks the backdrop outside the dialog content.
  elements.dialog.addEventListener("click", (event) => {
    if (event.target === elements.dialog) {
      closeConsole();
    }
  });

  // Expose a small integration API for editor save/publish handlers.
  window.MCMSEventConsole = Object.freeze({
    addEvents,
    open: openConsole,
    close: closeConsole,
  });

  // Initialize from the events passed by the Django view.
  if (elements.initialEvents) {
    try {
      const initialEvents = JSON.parse(
        elements.initialEvents.textContent || "[]",
      );

      addEvents(initialEvents);
    } catch (error) {
      console.error("MCMS could not parse the initial editor events.", error);

      addEvents({
        severity: "error",
        code: "EVENT_DATA_PARSE_ERROR",
        message: "Could not load the initial editor event history.",
        operation: "initialize_event_console",
      });
    }
  } else {
    renderStatusBar();
  }
})();
