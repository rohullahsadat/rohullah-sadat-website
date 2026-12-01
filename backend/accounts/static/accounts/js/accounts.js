
/* =========================================================
   ACCOUNTS APP — GLOBAL JAVASCRIPT
   Rohullah Sadat
========================================================= */

"use strict";

document.addEventListener("DOMContentLoaded", () => {

    /* =========================================
       1. PASSWORD VISIBILITY TOGGLE
    ========================================= */

    const passwordToggles = document.querySelectorAll(
        "[data-password-toggle]"
    );

    passwordToggles.forEach((toggle) => {

        toggle.addEventListener("click", () => {

            const wrapper = toggle.closest(
                ".input-wrapper, .password-input-wrapper"
            );

            if (!wrapper) return;

            const input = wrapper.querySelector("input");

            if (!input) return;

            const icon = toggle.querySelector("i");
            const text = toggle.querySelector(".toggle-text");

            const isPassword = input.type === "password";

            input.type = isPassword ? "text" : "password";

            if (icon) {
                icon.classList.toggle("fa-eye", !isPassword);
                icon.classList.toggle("fa-eye-slash", isPassword);
            }

            if (text) {
                text.textContent = isPassword ? "Hide" : "Show";
            }

            toggle.setAttribute(
                "aria-label",
                isPassword ? "Hide password" : "Show password"
            );

        });

    });


    /* =========================================
       2. PASSWORD FIELD AUTOCOMPLETE
    ========================================= */

    const passwordFields = document.querySelectorAll(
        '.register-form input[type="password"], ' +
        '.register-form input[type="text"]'
    );

    passwordFields.forEach((input) => {

        if (input.name === "password1") {
            input.setAttribute("autocomplete", "new-password");
        }

        if (input.name === "password2") {
            input.setAttribute("autocomplete", "new-password");
        }

    });


    /* =========================================
       3. FORM SUBMISSION PROTECTION
    ========================================= */

    const accountForms = document.querySelectorAll(
        ".register-form"
    );

    accountForms.forEach((form) => {

        form.addEventListener("submit", () => {

            const submitButton = form.querySelector(
                'button[type="submit"]'
            );

            if (!submitButton) return;

            if (form.dataset.submitting === "true") {
                return;
            }

            form.dataset.submitting = "true";

            submitButton.classList.add("is-loading");
            submitButton.setAttribute("aria-busy", "true");
            submitButton.disabled = true;

            const buttonText = submitButton.querySelector("span");

            if (buttonText) {
                buttonText.textContent = "Please wait...";
            }

        });

    });


    /* =========================================
       4. INPUT FOCUS EFFECTS
    ========================================= */

    const accountInputs = document.querySelectorAll(
        ".register-form input"
    );

    accountInputs.forEach((input) => {

        input.addEventListener("input", () => {

            if (input.value.trim().length > 0) {
                input.classList.add("has-value");
            } else {
                input.classList.remove("has-value");
            }

        });

    });


    /* =========================================
       5. ACCESSIBILITY
    ========================================= */

    passwordToggles.forEach((toggle) => {

        toggle.addEventListener("keydown", (event) => {

            if (event.key === "Enter" || event.key === " ") {
                event.preventDefault();
                toggle.click();
            }

        });

    });

});
