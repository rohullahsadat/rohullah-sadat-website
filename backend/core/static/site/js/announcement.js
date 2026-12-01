
/* ==========================================
   CINEMATIC ANNOUNCEMENT — JS TICKER
========================================== */

document.addEventListener("DOMContentLoaded", () => {

    const announcement = document.getElementById("announcement-bar");
    const closeButton = document.getElementById("announcement-close");
    const wrapper = announcement?.querySelector(".announcement-track-wrapper");
    const track = announcement?.querySelector(".announcement-track");
    const message = announcement?.querySelector(".announcement-message");

    if (!announcement) return;

    /* CLOSE ANNOUNCEMENT */

    closeButton?.addEventListener("click", () => {
        announcement.classList.add("is-hidden");
    });

    if (!wrapper || !track || !message) return;

    /* TICKER SETTINGS */

    let position = 0;
    let animationFrame = null;
    let previousTime = 0;
    let isPaused = false;

    const speed = 85; // pixels per second

    function startTicker() {

        cancelAnimationFrame(animationFrame);

        const wrapperWidth = wrapper.clientWidth;
        const messageWidth = message.scrollWidth;

        if (!wrapperWidth || !messageWidth) return;

        // Start outside the right edge
        position = wrapperWidth;
        previousTime = 0;

        function animate(timestamp) {

            if (!previousTime) previousTime = timestamp;

            const delta = Math.min((timestamp - previousTime) / 1000, 0.05);
            previousTime = timestamp;

            if (!isPaused) {
                position -= speed * delta;

                // Restart after completely leaving the left edge
                if (position < -messageWidth) {
                    position = wrapperWidth;
                }
            }

            track.style.transform = `translate3d(${position}px, 0, 0)`;

            animationFrame = requestAnimationFrame(animate);
        }

        animationFrame = requestAnimationFrame(animate);
    }

    /* PAUSE ON HOVER */

    wrapper.addEventListener("mouseenter", () => {
        isPaused = true;
    });

    wrapper.addEventListener("mouseleave", () => {
        isPaused = false;
    });

    /* PAUSE WHEN TAB IS HIDDEN */

    document.addEventListener("visibilitychange", () => {
        previousTime = 0;
    });

    /* RESPONSIVE RESTART */

    let resizeTimer;

    window.addEventListener("resize", () => {
        clearTimeout(resizeTimer);

        resizeTimer = setTimeout(() => {
            startTicker();
        }, 150);
    });

    /* ACCESSIBILITY */

    if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
        track.style.transform = "none";
        track.style.position = "static";
        track.style.width = "100%";
        message.style.whiteSpace = "normal";
        return;
    }

    startTicker();

});
