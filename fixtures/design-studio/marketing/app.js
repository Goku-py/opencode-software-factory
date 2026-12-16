// Northlight Notes — marketing fixture demo form.
// No backend, no network: this only toggles the demo validation states
// described in BRIEF_MARKETING.md §2.10 / §8.
//
// Accessibility pattern (carried over from the Phase 5 fix):
// - On a failed submit, the error message, aria-invalid="true" and a
//   combined aria-describedby are set together.
// - On any field edit after a validation error, BOTH the association and
//   the message are cleared together (atomic dismissal), so the visible
//   error and the field association never diverge.
(function () {
  "use strict";

  var form = document.getElementById("download-form");
  var emailInput = document.getElementById("email");
  var errorEl = document.getElementById("email-error");
  var successEl = document.getElementById("email-success");
  var hintId = "email-hint";
  var errorId = "email-error";

  if (!form || !emailInput || !errorEl || !successEl) {
    return;
  }

  function clearMessages() {
    errorEl.textContent = "";
    errorEl.hidden = true;
    successEl.hidden = true;
    emailInput.removeAttribute("aria-invalid");
    emailInput.setAttribute("aria-describedby", hintId);
  }

  function showError(message) {
    successEl.hidden = true;
    errorEl.textContent = message;
    errorEl.hidden = false;
    emailInput.setAttribute("aria-invalid", "true");
    emailInput.setAttribute("aria-describedby", hintId + " " + errorId);
  }

  function showSuccess() {
    errorEl.textContent = "";
    errorEl.hidden = true;
    emailInput.removeAttribute("aria-invalid");
    emailInput.setAttribute("aria-describedby", hintId);
    successEl.hidden = false;
  }

  emailInput.addEventListener("input", clearMessages);

  form.addEventListener("submit", function (event) {
    event.preventDefault();

    var value = emailInput.value.trim();
    var valid = /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(value);

    if (!valid) {
      showError("Enter a valid email address.");
      emailInput.focus();
      return;
    }

    showSuccess();
  });
})();
