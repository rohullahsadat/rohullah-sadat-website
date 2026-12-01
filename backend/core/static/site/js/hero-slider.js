
/* ==========================================
   CINEMATIC HERO SLIDER
   Rohullah Sadat Portfolio
========================================== */

document.addEventListener("DOMContentLoaded", () => {

    const slider = document.getElementById("hero-slider");

    if (!slider) return;

    const slides = Array.from(
        slider.querySelectorAll(".hero-slide")
    );

    const dots = Array.from(
        slider.querySelectorAll(".hero-slider__dot")
    );

    const previousButton = document.getElementById("hero-prev");
    const nextButton = document.getElementById("hero-next");

    const currentCounter = document.getElementById("hero-current");
    const progressBar = document.getElementById("hero-progress");

    if (!slides.length) return;

    const INTERVAL = 7000;

    let currentIndex = 0;
    let timer = null;
    let progressTimer = null;
    let startTime = 0;
    let remainingTime = INTERVAL;

    let isPaused = false;

    const prefersReducedMotion = window.matchMedia(
        "(prefers-reduced-motion: reduce)"
    ).matches;


    /* ==========================================
       UPDATE SLIDE
    ========================================== */

    function showSlide(index) {

        currentIndex = (index + slides.length) % slides.length;

        slides.forEach((slide, i) => {

            const active = i === currentIndex;

            slide.classList.toggle("is-active", active);

            slide.setAttribute(
                "aria-hidden",
                active ? "false" : "true"
            );

        });


        dots.forEach((dot, i) => {

            const active = i === currentIndex;

            dot.classList.toggle("is-active", active);

            dot.setAttribute(
                "aria-current",
                active ? "true" : "false"
            );

        });


        if (currentCounter) {

            currentCounter.textContent = String(
                currentIndex + 1
            ).padStart(2, "0");

        }

        resetTimer();

    }


    /* ==========================================
       PROGRESS BAR
    ========================================== */

    function startProgress(duration) {

        if (!progressBar) return;

        progressBar.style.transition = "none";
        progressBar.style.width = "0%";

        // Force browser to apply reset before animation.
        void progressBar.offsetWidth;

        progressBar.style.transition = `width ${duration}ms linear`;
        progressBar.style.width = "100%";

    }


    function resetProgress() {

        if (!progressBar) return;

        progressBar.style.transition = "none";
        progressBar.style.width = "0%";

    }


    /* ==========================================
       TIMER
    ========================================== */

    function clearTimers() {

        clearTimeout(timer);
        clearTimeout(progressTimer);

        timer = null;
        progressTimer = null;

    }


    function startTimer(duration = INTERVAL) {

        if (prefersReducedMotion || isPaused) return;

        clearTimers();

        remainingTime = duration;
        startTime = Date.now();

        startProgress(duration);

        timer = setTimeout(() => {

            showSlide(currentIndex + 1);

        }, duration);

    }


    function pauseTimer() {

        if (isPaused) return;

        isPaused = true;

        if (timer) {

            const elapsed = Date.now() - startTime;

            remainingTime = Math.max(
                0,
                remainingTime - elapsed
            );

        }

        clearTimers();

        if (progressBar) {

            const computedWidth = getComputedStyle(progressBar).width;
            const containerWidth = progressBar.parentElement.offsetWidth;

            const percentage = containerWidth
                ? (parseFloat(computedWidth) / containerWidth) * 100
                : 0;

            progressBar.style.transition = "none";
            progressBar.style.width = `${percentage}%`;

        }

    }


    function resumeTimer() {

        if (!isPaused) return;

        isPaused = false;

        if (!prefersReducedMotion) {

            startTimer(
                remainingTime > 0 ? remainingTime : INTERVAL
            );

        }

    }


    function resetTimer() {

        clearTimers();

        remainingTime = INTERVAL;

        resetProgress();

        if (!isPaused) {

            startTimer(INTERVAL);

        }

    }


    /* ==========================================
       NAVIGATION
    ========================================== */

    function nextSlide() {

        showSlide(currentIndex + 1);

    }


    function previousSlide() {

        showSlide(currentIndex - 1);

    }


    if (nextButton) {

        nextButton.addEventListener("click", nextSlide);

    }


    if (previousButton) {

        previousButton.addEventListener("click", previousSlide);

    }


    /* ==========================================
       DOT NAVIGATION
    ========================================== */

    dots.forEach((dot) => {

        dot.addEventListener("click", () => {

            const index = Number(dot.dataset.goTo);

            if (Number.isInteger(index) && index >= 0 && index < slides.length) {

                showSlide(index);

            }

        });

    });


    /* ==========================================
       PAUSE ON HOVER
    ========================================== */

    slider.addEventListener("mouseenter", pauseTimer);

    slider.addEventListener("mouseleave", resumeTimer);


    /* Pause while keyboard focus is inside slider */

    slider.addEventListener("focusin", pauseTimer);

    slider.addEventListener("focusout", (event) => {

        if (!slider.contains(event.relatedTarget)) {

            resumeTimer();

        }

    });


    /* ==========================================
       KEYBOARD NAVIGATION
    ========================================== */

    slider.addEventListener("keydown", (event) => {

        if (event.key === "ArrowRight") {

            nextSlide();

        }

        if (event.key === "ArrowLeft") {

            previousSlide();

        }

    });


    /* ==========================================
       TOUCH SWIPE
    ========================================== */

    let touchStartX = 0;
    let touchEndX = 0;

    slider.addEventListener("touchstart", (event) => {

        touchStartX = event.changedTouches[0].screenX;

    }, { passive: true });


    slider.addEventListener("touchend", (event) => {

        touchEndX = event.changedTouches[0].screenX;

        const distance = touchEndX - touchStartX;

        if (Math.abs(distance) < 55) return;

        if (distance < 0) {

            nextSlide();

        } else {

            previousSlide();

        }

    }, { passive: true });


    /* ==========================================
       INITIALIZE
    ========================================== */

    slides.forEach((slide, index) => {

        slide.setAttribute(
            "aria-hidden",
            index === 0 ? "false" : "true"
        );

    });

    dots.forEach((dot, index) => {

        dot.setAttribute(
            "aria-current",
            index === 0 ? "true" : "false"
        );

    });

    showSlide(0);

});
