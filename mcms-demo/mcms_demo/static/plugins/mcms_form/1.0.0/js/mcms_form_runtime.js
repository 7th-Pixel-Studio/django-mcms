/**
 * MCMS Form Submission Plugin
 *
 * Intercepts all HTML form submissions and submits them through Fetch API
 * instead of navigating the browser to the form's action URL.
 *
 * Features:
 * - Works with all forms without requiring a specific CSS class.
 * - Supports GET, POST, and other standard form methods.
 * - Preserves form data, including hidden CSRF tokens.
 * - Supports multipart/form-data file uploads.
 * - Preserves submitter-specific attributes such as formaction, formmethod,
 *   formenctype, and formtarget.
 * - Does not impose application-specific validation or response restrictions.
 * - Uses event delegation to support dynamically inserted forms.
 *
 * Note:
 * Fetch cannot reproduce every browser-native form navigation behavior.
 * In particular, this plugin intentionally prevents navigation and does not
 * automatically navigate to the response URL or open a new tab.
 *
 * * Events:
 * - mcms:form:submit
 * - mcms:form:response
 * - mcms:form:success
 * - mcms:form:error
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
    form.dispatchEvent(
      new CustomEvent(eventName, {
        bubbles: true,
        detail: {
          form,
          ...detail,
        },
      }),
    );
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

    // Prevent the browser's normal navigation for every form.
    event.preventDefault();

    const submitter =
      event.submitter instanceof HTMLElement ? event.submitter : null;

    const options = getSubmissionOptions(form, submitter);
    const method = options.method.toUpperCase();

    // Notify subscribers that submission has started.
    dispatchFormEvent(form, "mcms:form:submit", {
      action: options.action,
      method,
      submitter,
    });

    try {
      const request = buildRequest(
        form,
        submitter,
        options.action,
        method,
        options.enctype,
      );

      const headers = new Headers();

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

      if (response.ok && applicationSuccess) {
        dispatchFormEvent(form, "mcms:form:success", result);
      } else {
        dispatchFormEvent(form, "mcms:form:error", {
          ...result,
          type: "response",
          message:
            data?.message ||
            `Form submission failed with status ${response.status}.`,
        });
      }
    } catch (error) {
      /**
       * Network errors and request construction failures are exposed
       * without imposing a particular UI or response policy.
       */
      dispatchFormEvent(form, "mcms:form:error", {
        type: "network",
        error,
        message:
          error instanceof Error
            ? error.message
            : "An unexpected submission error occurred.",
      });

      console.error("MCMS form submission failed:", error);
    }
  });
})();
