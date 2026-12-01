
document.addEventListener("DOMContentLoaded", () => {
    // =====================================
    // GALLERY FILTERS
    // =====================================

    const filterButtons = document.querySelectorAll("[data-gallery-filter]");
    const galleryItems = Array.from(
        document.querySelectorAll("[data-gallery-item]")
    );

    const visibleCount = document.querySelector("[data-gallery-visible-count]");
    const emptyMessage = document.querySelector("[data-gallery-empty]");

    let activeFilter = "all";

    function normalizeCategory(value) {
        const category = (value || "").trim().toLowerCase();

        const aliases = {
            project: "projects",
            event: "events",
            certificate: "certificates",
            video: "videos"
        };

        return aliases[category] || category;
    }

    function applyFilter(filter) {
        activeFilter = normalizeCategory(filter);

        let visible = 0;

        galleryItems.forEach((item) => {
            const category = normalizeCategory(item.dataset.category);

            const matches =
                activeFilter === "all" ||
                category === activeFilter;

            item.hidden = !matches;

            if (matches) visible++;
        });

        // Update active filter button
        filterButtons.forEach((button) => {
            const isActive =
                normalizeCategory(button.dataset.galleryFilter) === activeFilter;

            button.classList.toggle("is-active", isActive);
            button.classList.toggle("active", isActive);
            button.setAttribute("aria-pressed", String(isActive));
        });

        // Update visible items counter
        if (visibleCount) {
            visibleCount.textContent = visible;
        }

        // Show or hide empty message
        if (emptyMessage) {
            emptyMessage.hidden = visible !== 0;
        }

        // Hide sections that have no visible gallery items
        const sections = new Set();

        galleryItems.forEach((item) => {
            const section = item.closest("section");

            if (section) sections.add(section);
        });

        sections.forEach((section) => {
            const items = section.querySelectorAll("[data-gallery-item]");

            const hasVisibleItems = Array.from(items).some(
                (item) => !item.hidden
            );

            section.hidden = !hasVisibleItems;
        });
    }

    filterButtons.forEach((button) => {
        button.addEventListener("click", () => {
            applyFilter(button.dataset.galleryFilter);
        });
    });


    // =====================================
    // CINEMATIC LIGHTBOX
    // =====================================

    const lightbox = document.querySelector("[data-gallery-lightbox]");

    if (!lightbox) {
        applyFilter("all");
        return;
    }

    const lightboxImage = lightbox.querySelector("[data-lightbox-image]") ||
                          lightbox.querySelector("img");

    const lightboxTitle = lightbox.querySelector("[data-lightbox-title]");
    const lightboxDescription = lightbox.querySelector("[data-lightbox-description]");

    const closeButton = lightbox.querySelector("[data-lightbox-close]");
    const previousButton = lightbox.querySelector("[data-lightbox-prev]");
    const nextButton = lightbox.querySelector("[data-lightbox-next]");

    const imageTriggers = Array.from(
        document.querySelectorAll("[data-lightbox-open]")
    );

    let currentIndex = 0;
    let previousFocus = null;

    function getImageData(trigger) {
        const card = trigger.closest("[data-gallery-item]") || trigger;
        const image = trigger.querySelector("img") ||
                      card.querySelector("img");

        return {
            src: trigger.dataset.image ||
                 trigger.dataset.src ||
                 (image ? image.currentSrc || image.src : ""),

            alt: trigger.dataset.title ||
                 (image ? image.alt : ""),

            title: trigger.dataset.title ||
                   card.querySelector("h2, h3, h4")?.textContent.trim() ||
                   "",

            description: trigger.dataset.description ||
                         card.querySelector("[data-gallery-description]")?.textContent.trim() ||
                         ""
        };
    }

    function showImage(index) {
        if (!imageTriggers.length || !lightboxImage) return;

        currentIndex =
            (index + imageTriggers.length) % imageTriggers.length;

        const data = getImageData(imageTriggers[currentIndex]);

        if (!data.src) return;

        lightboxImage.src = data.src;
        lightboxImage.alt = data.alt || data.title || "Gallery image";

        if (lightboxTitle) {
            lightboxTitle.textContent = data.title;
        }

        if (lightboxDescription) {
            lightboxDescription.textContent = data.description;
        }
    }

    function openLightbox(index) {
        if (!imageTriggers.length) return;

        previousFocus = document.activeElement;

        showImage(index);

        lightbox.setAttribute("aria-hidden", "false");
        lightbox.classList.add("is-open");
        document.body.classList.add("gallery-lightbox-open");

        if (closeButton) closeButton.focus();
    }

    function closeLightbox() {
        lightbox.setAttribute("aria-hidden", "true");
        lightbox.classList.remove("is-open");
        document.body.classList.remove("gallery-lightbox-open");

        if (previousFocus && typeof previousFocus.focus === "function") {
            previousFocus.focus();
        }
    }

    imageTriggers.forEach((trigger, index) => {
        trigger.addEventListener("click", (event) => {
            event.preventDefault();
            openLightbox(index);
        });
    });

    if (closeButton) {
        closeButton.addEventListener("click", closeLightbox);
    }

    if (previousButton) {
        previousButton.addEventListener("click", () => {
            showImage(currentIndex - 1);
        });
    }

    if (nextButton) {
        nextButton.addEventListener("click", () => {
            showImage(currentIndex + 1);
        });
    }

    // Close when clicking the dark backdrop
    lightbox.addEventListener("click", (event) => {
        if (event.target === lightbox) {
            closeLightbox();
        }
    });

    // Keyboard controls
    document.addEventListener("keydown", (event) => {
        const isOpen = lightbox.getAttribute("aria-hidden") === "false";

        if (!isOpen) return;

        if (event.key === "Escape") {
            closeLightbox();
        }

        if (event.key === "ArrowRight") {
            showImage(currentIndex + 1);
        }

        if (event.key === "ArrowLeft") {
            showImage(currentIndex - 1);
        }
    });

    // Initial state
    applyFilter("all");
});
