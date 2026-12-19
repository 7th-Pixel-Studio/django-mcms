/**
 * MCMS Form Submission Plugin
 *
 * Intercepts HTML form submissions that send data (POST and other methods
 * with a body) and submits them through the Fetch API instead of navigating
 * the browser to the form's action URL.
 *
 * Left to the browser (a normal page load):
 * - GET forms: they ask for a page, such as search results
 *   (``/search/?q=…``); stopping them left visitors on the same page (C77).
 * - Forms marked ``data-mcms-form="native"``.
 * - Forms whose submission opens another window (``target`` other than
 *   ``_self``).
 *
 * After a response, the plugin shows the endpoint's ``message`` in the form
 * (a ``role="status"`` element), clears the form on success, and, if the
 * endpoint answered a page instead of JSON, goes to that page. A script that
 * handles ``mcms:form:success`` or ``mcms:form:error`` itself calls
 * ``event.preventDefault()`` to stop that default feedback.
 *
 * Features:
 * - Works with forms without requiring a specific CSS class.
 * - Sends POST (and other body-carrying) forms; GET forms load normally.
 * - Preserves form data, including hidden CSRF tokens.
 * - Supports multipart/form-data file uploads.
 * - Preserves submitter-specific attributes such as formaction, formmethod,
 *   formenctype, and formtarget.
 * - Does not impose application-specific validation or response restrictions.
 * - Uses event delegation to support dynamically inserted forms.
 *
 * Note:
 * Fetch cannot reproduce every browser-native form navigation behavior, so
 * the forms listed above are not intercepted.
 *
 * Events (bubbling, cancelable; ``event.detail.form`` is the form):
 * - mcms:form:submit   before sending; preventDefault() stops the submission
 * - mcms:form:response every HTTP answer
 * - mcms:form:success  accepted; preventDefault() replaces the plugin's message
 * - mcms:form:error    refused or failed; preventDefault() replaces its message
 *
 * This is how plugins hook into form submissions: a plugin's ``js`` file
 * (``plugin.json``) listens for these events on ``document``.
 *
 * Extending the plugin:
 * The plugin deliberately doesn't decide what a successful response means.
 * Another script can listen for its custom events as below:
 *
 * document.addEventListener("mcms:form:response", function (event) {
 *     const { response, form } = event.detail;
 *
 *     if (!response.ok) {
 *         console.error("Form endpoint returned:", response.status);
 *         return;
 *     }
 *
 *     console.log("Form submitted successfully.");
 * });
 *
 * document.addEventListener("mcms:form:error", function (event) {
 *     console.error("Submission error:", event.detail.error);
 * });
 */

(function () {
  "use strict";

  /**
   * Dispatch an MCMS form lifecycle event.
   *
   * @param {HTMLFormElement} form
   * @param {string} eventName
   * @param {Object} detail
   */
  function dispatchFormEvent(form, eventName, detail = {}) {
    // Returns false when a listener called preventDefault(): it handles the
    // outcome itself, so the plugin's own feedback is skipped.
    return form.dispatchEvent(
      new CustomEvent(eventName, {
        bubbles: true,
        cancelable: true,
        detail: {
          form,
          ...detail,
        },
      }),
    );
  }

  /**
   * Whether the plugin should submit this form (see the notes above).
   *
   * @param {HTMLFormElement} form
   * @param {{method: string, target: string}} options
   * @returns {boolean}
   */
  function shouldIntercept(form, options) {
    const method = options.method.toUpperCase();
    if (method === "GET" || method === "HEAD" || method === "DIALOG") {
      return false;
    }
    if (form.dataset.mcmsForm === "native") {
      return false;
    }
    const target = (options.target || "").toLowerCase();
    return target === "" || target === "_self";
  }

  /**
   * Show a message in the form, in an element screen readers announce.
   *
   * @param {HTMLFormElement} form
   * @param {string} message
   * @param {boolean} ok
   * @param {Record<string, string[]>} [errors]
   */
  function showStatus(form, message, ok, errors = {}) {
    let status = form.querySelector("[data-mcms-form-status]");
    if (!status) {
      status = document.createElement("div");
      status.setAttribute("data-mcms-form-status", "");
      status.setAttribute("role", "status");
      status.setAttribute("aria-live", "polite");
      form.appendChild(status);
    }
    status.classList.toggle("mcms-form-status--ok", ok);
    status.classList.toggle("mcms-form-status--error", !ok);
    status.replaceChildren();
    const text = document.createElement("p");
    text.textContent = message;
    status.appendChild(text);
    const problems = Object.entries(errors || {});
    if (problems.length) {
      const list = document.createElement("ul");
      for (const [field, messages] of problems) {
        const item = document.createElement("li");
        item.textContent = `${field}: ${[].concat(messages).join(" ")}`;
        list.appendChild(item);
      }
      status.appendChild(list);
    }
  }

  /**
   * Resolve the effective submission configuration.
   *
   * A submit button may override the corresponding form attributes.
   *
   * @param {HTMLFormElement} form
   * @param {HTMLElement|null} submitter
   * @returns {{
   *   action: string,
   *   method: string,
   *   enctype: string,
   *   target: string
   * }}
   */
  function getSubmissionOptions(form, submitter) {
    return {
      action: submitter?.hasAttribute("formaction")
        ? submitter.formAction
        : form.action,

      method: submitter?.hasAttribute("formmethod")
        ? submitter.formMethod
        : form.method,

      enctype: submitter?.hasAttribute("formenctype")
        ? submitter.formEnctype
        : form.enctype,

      target: submitter?.hasAttribute("formtarget")
        ? submitter.formTarget
        : form.target,
    };
  }

  /**
   * Read a JSON response when available without consuming the original
   * response body. Non-JSON responses remain supported.
   *
   * @param {Response} response
   * @returns {Promise<*>}
   */
  async function readResponseData(response) {
    try {
      return await response.clone().json();
    } catch {
      return null;
    }
  }

  /**
   * Build the request URL and body from the submitted form.
   *
   * GET and HEAD requests send form values through the URL.
   * Other methods send the form data in the request body.
   *
   * @param {HTMLFormElement} form
   * @param {HTMLElement|null} submitter
   * @param {string} action
   * @param {string} method
   * @param {string} enctype
   * @returns {{url: URL, body: BodyInit|null}}
   */
  function buildRequest(form, submitter, action, method, enctype) {
    const url = new URL(action, document.baseURI);

    // FormData includes successful controls and the selected submitter.
    const formData = submitter
      ? new FormData(form, submitter)
      : new FormData(form);

    const normalizedMethod = method.toUpperCase();

    if (normalizedMethod === "GET" || normalizedMethod === "HEAD") {
      for (const [key, value] of formData.entries()) {
        if (value instanceof File) {
          continue;
        }

        url.searchParams.append(key, value);
      }

      return {
        url,
        body: null,
      };
    }

    if (enctype === "text/plain") {
      const body = Array.from(formData.entries())
        .map(([key, value]) => {
          const textValue = value instanceof File ? value.name : value;

          return `${key}=${textValue}`;
        })
        .join("\r\n");

      return {
        url,
        body,
      };
    }

    if (enctype === "application/x-www-form-urlencoded") {
      const body = new URLSearchParams();

      for (const [key, value] of formData.entries()) {
        if (value instanceof File) {
          body.append(key, value.name);
        } else {
          body.append(key, value);
        }
      }

      return {
        url,
        body,
      };
    }

    // Keep FormData for multipart/form-data so file uploads work.
    // The browser will set the multipart boundary automatically.
    return {
      url,
      body: formData,
    };
  }

  /**
   * Intercept and submit a form without browser navigation.
   */
  document.addEventListener("submit", async function (event) {
    const form = event.target;

    if (!(form instanceof HTMLFormElement)) {
      return;
    }

    if (event.defaultPrevented) {
      return;
    }

    const submitter =
      event.submitter instanceof HTMLElement ? event.submitter : null;

    const options = getSubmissionOptions(form, submitter);
    const method = options.method.toUpperCase();

    if (!shouldIntercept(form, options)) {
      // A normal submission: the browser loads the page (search results…).
      return;
    }

    event.preventDefault();

    // Notify subscribers that submission has started. A plugin script can
    // stop it (its own checks, a consent box…) with event.preventDefault().
    const proceed = dispatchFormEvent(form, "mcms:form:submit", {
      action: options.action,
      method,
      submitter,
    });
    if (!proceed) {
      return;
    }

    try {
      const request = buildRequest(
        form,
        submitter,
        options.action,
        method,
        options.enctype,
      );

      // Ask for JSON: MCMS's form handlers then answer
      // {"ok", "message", "errors"} instead of redirecting.
      const headers = new Headers({ Accept: "application/json" });

      // The browser sets the multipart boundary when sending FormData.
      if (
        options.enctype === "application/x-www-form-urlencoded" &&
        method !== "GET" &&
        method !== "HEAD"
      ) {
        headers.set(
          "Content-Type",
          "application/x-www-form-urlencoded;charset=UTF-8",
        );
      } else if (
        options.enctype === "text/plain" &&
        method !== "GET" &&
        method !== "HEAD"
      ) {
        headers.set("Content-Type", "text/plain;charset=UTF-8");
      }

      const response = await fetch(request.url, {
        method,
        body: request.body,
        headers,
        credentials: "same-origin",
        redirect: "follow",
      });

      const data = await readResponseData(response);

      const result = {
        response,
        data,
        status: response.status,
        ok: response.ok,
      };

      // Always dispatch this event when an HTTP response arrives.
      dispatchFormEvent(form, "mcms:form:response", result);

      // Respect an explicit boolean success value from the endpoint.
      // Otherwise, use the HTTP status as the fallback.
      const applicationSuccess =
        typeof data?.success === "boolean" ? data.success : response.ok;

      if (data === null && response.ok && response.redirected) {
        // The endpoint answered a page (no JSON): show it, as the browser
        // would have.
        window.location.assign(response.url);
        return;
      }

      // MCMS handlers answer "ok"; others may answer "success".
      const success =
        typeof data?.ok === "boolean" ? data.ok : applicationSuccess;

      if (response.ok && success) {
        const handled = !dispatchFormEvent(form, "mcms:form:success", result);
        if (!handled) {
          form.reset();
          showStatus(
            form,
            data?.message || "Thank you, it has been sent.",
            true,
          );
        }
      } else {
        const message =
          data?.message ||
          `Form submission failed with status ${response.status}.`;
        const handled = !dispatchFormEvent(form, "mcms:form:error", {
          ...result,
          type: "response",
          message,
        });
        if (!handled) {
          showStatus(form, message, false, data?.errors);
        }
      }
    } catch (error) {
      /**
       * Network errors and request construction failures are exposed
       * without imposing a particular UI or response policy.
       */
      const handled = !dispatchFormEvent(form, "mcms:form:error", {
        type: "network",
        error,
        message:
          error instanceof Error
            ? error.message
            : "An unexpected submission error occurred.",
      });
      if (!handled) {
        showStatus(
          form,
          "The form could not be sent. Check your connection and try again.",
          false,
        );
      }

      console.error("MCMS form submission failed:", error);
    }
  });
})();
