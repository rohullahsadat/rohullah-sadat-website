
document.addEventListener("DOMContentLoaded", () => {

    /* =====================================
       1. SCROLL REVEAL ANIMATIONS
    ===================================== */

    const revealElements = document.querySelectorAll("[data-reveal]");

    if ("IntersectionObserver" in window) {

        const revealObserver = new IntersectionObserver((entries, observer) => {

            entries.forEach(entry => {

                if (entry.isIntersecting) {
                    entry.target.classList.add("is-visible");
                    observer.unobserve(entry.target);
                }

            });

        }, {
            threshold: 0.12,
            rootMargin: "0px 0px -35px 0px"
        });

        revealElements.forEach(element => {
            revealObserver.observe(element);
        });

    } else {
        revealElements.forEach(element => {
            element.classList.add("is-visible");
        });
    }


    /* =====================================
       2. FAQ ACCORDION
    ===================================== */

    const faqItems = document.querySelectorAll(".faq-item");

    faqItems.forEach(item => {

        item.addEventListener("toggle", () => {

            if (!item.open) return;

            faqItems.forEach(otherItem => {
                if (otherItem !== item) {
                    otherItem.open = false;
                }
            });

        });

    });


    /* =====================================
       3. ATTACHMENT FILE NAME
    ===================================== */

    const attachmentInput = document.querySelector("#attachment");

    if (attachmentInput) {

        const attachmentBox = attachmentInput.closest(".attachment-box");

        if (attachmentBox) {

            const fileName = document.createElement("small");

            fileName.className = "attachment-file-name";
            fileName.setAttribute("aria-live", "polite");

            attachmentBox.appendChild(fileName);

            attachmentInput.addEventListener("change", () => {

                const file = attachmentInput.files[0];

                fileName.textContent = file
                    ? file.name
                    : "";

            });

        }

    }


    /* =====================================
       4. FORM SUBMIT FEEDBACK
    ===================================== */

    const contactForm = document.querySelector("#contact-form");

    if (contactForm) {

        contactForm.addEventListener("submit", () => {

            const submitButton = contactForm.querySelector(
                ".contact-submit-btn"
            );

            if (!submitButton) return;

            if (!contactForm.checkValidity()) return;

            submitButton.classList.add("is-sending");
            submitButton.setAttribute("aria-busy", "true");

            const buttonText = submitButton.querySelector("span");
            const buttonIcon = submitButton.querySelector("i");

            if (buttonText) {
                buttonText.textContent = "Sending...";
            }

            if (buttonIcon) {
                buttonIcon.className = "fas fa-spinner fa-spin";
            }

            submitButton.disabled = true;

        });

    }


    /* =====================================
       5. SMOOTH SCROLL
    ===================================== */

    document.querySelectorAll(
        '.contact-page a[href^="#"]'
    ).forEach(link => {

        link.addEventListener("click", event => {

            const targetId = link.getAttribute("href");

            if (!targetId || targetId === "#") return;

            const target = document.querySelector(targetId);

            if (!target) return;

            event.preventDefault();

            target.scrollIntoView({
                behavior: window.matchMedia(
                    "(prefers-reduced-motion: reduce)"
                ).matches ? "auto" : "smooth",
                block: "start"
            });

        });

    });


    /* =====================================
       6. REDUCED MOTION SUPPORT
    ===================================== */

    if (window.matchMedia(
        "(prefers-reduced-motion: reduce)"
    ).matches) {

        document.documentElement.classList.add(
            "contact-reduced-motion"
        );

    }

});










document.addEventListener("DOMContentLoaded", () => {
    document.querySelectorAll(".contact-alert").forEach((alert) => {

        const closeButton = alert.querySelector(".contact-alert-close");

        const closeAlert = () => {
            if (!alert.isConnected) return;

            alert.classList.add("is-hiding");

            setTimeout(() => {
                alert.remove();
            }, 300);
        };

        closeButton?.addEventListener("click", closeAlert);

        setTimeout(closeAlert, 7000);
    });
});