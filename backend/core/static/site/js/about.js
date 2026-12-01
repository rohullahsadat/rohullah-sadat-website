
document.addEventListener("DOMContentLoaded", () => {

    /* =====================================
       SCROLL REVEAL
    ===================================== */

    const revealElements = [
        ".about-hero-content",
        ".about-visual",
        ".about-fact-card",
        ".about-section-heading",
        ".journey-item",
        ".principle-card",
        ".about-future-panel",
        ".about-cta-content"
    ];

    revealElements.forEach(selector => {
        document.querySelectorAll(selector).forEach((element, index) => {
            element.classList.add("about-reveal");

            if (
                element.classList.contains("about-fact-card") ||
                element.classList.contains("journey-item") ||
                element.classList.contains("principle-card")
            ) {
                element.style.transitionDelay = `${(index % 4) * 100}ms`;
            }
        });
    });


    const revealObserver = new IntersectionObserver((entries, observer) => {

        entries.forEach(entry => {

            if (entry.isIntersecting) {
                entry.target.classList.add("is-visible");
                observer.unobserve(entry.target);
            }

        });

    }, {
        threshold: 0.12,
        rootMargin: "0px 0px -40px 0px"
    });


    document.querySelectorAll(".about-reveal").forEach(element => {
        revealObserver.observe(element);
    });


    /* =====================================
       TIMELINE PROGRESS
    ===================================== */

    const timeline = document.querySelector(".about-timeline");

    if (timeline) {

        const updateTimeline = () => {

            const rect = timeline.getBoundingClientRect();
            const windowHeight = window.innerHeight;

            const progress = Math.max(
                0,
                Math.min(1, (windowHeight * 0.65 - rect.top) / rect.height)
            );

            timeline.style.setProperty(
                "--timeline-progress",
                `${progress * 100}%`
            );

        };

        window.addEventListener("scroll", updateTimeline, { passive: true });
        updateTimeline();

    }


    /* =====================================
       PROFILE IMAGE PARALLAX
    ===================================== */

    const visual = document.querySelector(".about-visual");
    const imageFrame = document.querySelector(".about-image-frame");

    const canUseParallax =
        window.matchMedia("(hover: hover) and (pointer: fine)").matches &&
        !window.matchMedia("(prefers-reduced-motion: reduce)").matches;

    if (visual && imageFrame && canUseParallax) {

        visual.addEventListener("mousemove", event => {

            const rect = visual.getBoundingClientRect();

            const x = (event.clientX - rect.left) / rect.width - 0.5;
            const y = (event.clientY - rect.top) / rect.height - 0.5;

            imageFrame.style.transform =
                `perspective(1000px) rotateY(${x * 5}deg) rotateX(${-y * 5}deg)`;

        });

        visual.addEventListener("mouseleave", () => {
            imageFrame.style.transform =
                "perspective(1000px) rotateY(0deg) rotateX(0deg)";
        });

    }


    /* =====================================
       PRINCIPLE CARD GLOW
    ===================================== */

    const cards = document.querySelectorAll(".principle-card");

    if (canUseParallax) {

        cards.forEach(card => {

            card.addEventListener("mousemove", event => {

                const rect = card.getBoundingClientRect();

                const x = event.clientX - rect.left;
                const y = event.clientY - rect.top;

                card.style.setProperty("--mouse-x", `${x}px`);
                card.style.setProperty("--mouse-y", `${y}px`);

            });

        });

    }


});


/* =========================================
   INTERACTIVE COSMIC PARTICLES
========================================= */

document.addEventListener("DOMContentLoaded", () => {
    const canvas = document.querySelector(".about-particle-canvas");

    if (!canvas) return;

    const ctx = canvas.getContext("2d");
    if (!ctx) return;

    const reducedMotion = window.matchMedia(
        "(prefers-reduced-motion: reduce)"
    ).matches;

    const isMobile = window.matchMedia("(max-width: 600px)").matches;

    let width = 0;
    let height = 0;
    let particles = [];
    let animationId;

    const mouse = {
        x: null,
        y: null,
        radius: 130
    };

    const particleCount = isMobile ? 28 : 65;

    function resizeCanvas() {
        const rect = canvas.getBoundingClientRect();

        width = rect.width;
        height = rect.height;

        const dpr = Math.min(window.devicePixelRatio || 1, 2);

        canvas.width = Math.round(width * dpr);
        canvas.height = Math.round(height * dpr);

        ctx.setTransform(dpr, 0, 0, dpr, 0, 0);

        createParticles();
        drawParticles();
    }

    function createParticles() {
        particles = [];

        for (let i = 0; i < particleCount; i++) {
            particles.push({
                x: Math.random() * width,
                y: Math.random() * height,

                radius: Math.random() * 1.8 + 0.5,

                speedX: (Math.random() - 0.5) * 0.35,
                speedY: (Math.random() - 0.5) * 0.35,

                opacity: Math.random() * 0.5 + 0.25,

                color: Math.random() > 0.5
                    ? "80, 210, 255"
                    : "170, 120, 255"
            });
        }
    }

    function drawParticles() {
        ctx.clearRect(0, 0, width, height);

        particles.forEach((particle, index) => {
            if (!reducedMotion) {
                particle.x += particle.speedX;
                particle.y += particle.speedY;

                if (particle.x < 0 || particle.x > width) {
                    particle.speedX *= -1;
                }

                if (particle.y < 0 || particle.y > height) {
                    particle.speedY *= -1;
                }
            }

            // Mouse interaction
            if (mouse.x !== null && !reducedMotion) {
                const dx = particle.x - mouse.x;
                const dy = particle.y - mouse.y;
                const distance = Math.sqrt(dx * dx + dy * dy);

                if (distance < mouse.radius && distance > 0) {
                    const force = (mouse.radius - distance) / mouse.radius;

                    particle.x += (dx / distance) * force * 1.5;
                    particle.y += (dy / distance) * force * 1.5;
                }
            }

            // Draw particle
            ctx.beginPath();

            ctx.arc(
                particle.x,
                particle.y,
                particle.radius,
                0,
                Math.PI * 2
            );

            ctx.fillStyle = `rgba(${particle.color}, ${particle.opacity})`;

            ctx.shadowBlur = 12;
            ctx.shadowColor = `rgba(${particle.color}, 0.7)`;

            ctx.fill();

            ctx.shadowBlur = 0;

            // Connect nearby particles
            for (let j = index + 1; j < particles.length; j++) {
                const other = particles[j];

                const dx = particle.x - other.x;
                const dy = particle.y - other.y;

                const distance = Math.sqrt(dx * dx + dy * dy);

                if (distance < 115) {
                    const opacity = (1 - distance / 115) * 0.16;

                    ctx.beginPath();
                    ctx.moveTo(particle.x, particle.y);
                    ctx.lineTo(other.x, other.y);

                    ctx.strokeStyle = `rgba(90, 180, 255, ${opacity})`;
                    ctx.lineWidth = 0.7;

                    ctx.stroke();
                }
            }
        });
    }

    function animate() {
        drawParticles();

        if (!reducedMotion) {
            animationId = requestAnimationFrame(animate);
        }
    }

    // Mouse tracking
    window.addEventListener("mousemove", (event) => {
        const rect = canvas.getBoundingClientRect();

        mouse.x = event.clientX - rect.left;
        mouse.y = event.clientY - rect.top;
    }, { passive: true });

    window.addEventListener("mouseout", (event) => {
        if (!event.relatedTarget) {
            mouse.x = null;
            mouse.y = null;
        }
    });

    // Touch devices do not need mouse interaction
    window.addEventListener("touchstart", () => {
        mouse.x = null;
        mouse.y = null;
    }, { passive: true });

    // Pause animation when tab is hidden
    document.addEventListener("visibilitychange", () => {
        if (document.hidden) {
            cancelAnimationFrame(animationId);
        } else if (!reducedMotion) {
            animate();
        }
    });

    // Initialize
    resizeCanvas();

    if (!reducedMotion) {
        animate();
    }

    window.addEventListener("resize", resizeCanvas, {
        passive: true
    });
});



/* =========================================
   ABOUT 3D INTERACTIVE EFFECTS
========================================= */

document.addEventListener("DOMContentLoaded", () => {
    const reducedMotion = window.matchMedia(
        "(prefers-reduced-motion: reduce)"
    ).matches;

    const finePointer = window.matchMedia(
        "(hover: hover) and (pointer: fine)"
    ).matches;

    if (reducedMotion || !finePointer) return;

    const cards = document.querySelectorAll(
        ".about-fact-card, .principle-card, .about-future-panel"
    );

    const buttons = document.querySelectorAll(
        ".about-hero-actions a, .about-cta a"
    );

    // 3D card movement and mouse-following light
    cards.forEach((card) => {
        card.addEventListener("pointermove", (event) => {
            const rect = card.getBoundingClientRect();

            const x = event.clientX - rect.left;
            const y = event.clientY - rect.top;

            const centerX = rect.width / 2;
            const centerY = rect.height / 2;

            const rotateY = ((x - centerX) / centerX) * 5;
            const rotateX = ((centerY - y) / centerY) * 5;

            card.style.setProperty("--mouse-x", `${x}px`);
            card.style.setProperty("--mouse-y", `${y}px`);

            card.style.setProperty("--tilt-x", `${rotateY}deg`);
            card.style.setProperty("--tilt-y", `${rotateX}deg`);
        });

        card.addEventListener("pointerleave", () => {
            card.style.setProperty("--mouse-x", "50%");
            card.style.setProperty("--mouse-y", "50%");
            card.style.setProperty("--tilt-x", "0deg");
            card.style.setProperty("--tilt-y", "0deg");
        });
    });

    // Button light follows the pointer
    buttons.forEach((button) => {
        button.addEventListener("pointermove", (event) => {
            const rect = button.getBoundingClientRect();

            const x = event.clientX - rect.left;
            const y = event.clientY - rect.top;

            button.style.setProperty("--button-x", `${x}px`);
            button.style.setProperty("--button-y", `${y}px`);
        });
    });
});



/* =========================================
   COSMIC CURSOR & 3D TILT
========================================= */

document.addEventListener("DOMContentLoaded", () => {
    const glow = document.querySelector(".about-cursor-glow");

    const supportsHover = window.matchMedia(
        "(hover: hover) and (pointer: fine)"
    ).matches;

    const reducedMotion = window.matchMedia(
        "(prefers-reduced-motion: reduce)"
    ).matches;

    if (!supportsHover || reducedMotion) return;

    // Cursor glow
    if (glow) {
        window.addEventListener("mousemove", (event) => {
            glow.style.left = `${event.clientX}px`;
            glow.style.top = `${event.clientY}px`;
        }, { passive: true });
    }

    // 3D card tilt
    const cards = document.querySelectorAll(
        ".about-fact-card, .principle-card"
    );

    cards.forEach((card) => {
        card.addEventListener("mousemove", (event) => {
            const rect = card.getBoundingClientRect();

            const x = event.clientX - rect.left;
            const y = event.clientY - rect.top;

            const centerX = rect.width / 2;
            const centerY = rect.height / 2;

            const rotateY = ((x - centerX) / centerX) * 5;
            const rotateX = ((centerY - y) / centerY) * 5;

            card.style.transform = `
                perspective(900px)
                rotateX(${rotateX}deg)
                rotateY(${rotateY}deg)
                translateY(-5px)
            `;
        });

        card.addEventListener("mouseleave", () => {
            card.style.transform = "";
        });
    });
});


/* =========================================
   CINEMATIC SCROLL PROGRESS
========================================= */

document.addEventListener("DOMContentLoaded", () => {
    const progressBar = document.querySelector(
        ".about-scroll-progress span"
    );

    if (!progressBar) return;

    let ticking = false;

    function updateScrollProgress() {
        const scrollTop = window.scrollY;

        const scrollHeight =
            document.documentElement.scrollHeight - window.innerHeight;

        const progress = scrollHeight > 0
            ? (scrollTop / scrollHeight) * 100
            : 0;

        progressBar.style.width = `${progress}%`;

        ticking = false;
    }

    window.addEventListener("scroll", () => {
        if (!ticking) {
            requestAnimationFrame(updateScrollProgress);
            ticking = true;
        }
    }, { passive: true });

    window.addEventListener("resize", updateScrollProgress, {
        passive: true
    });

    updateScrollProgress();
});
