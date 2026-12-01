
document.addEventListener("DOMContentLoaded", () => {
    const searchInput = document.querySelector("#book-search");
    const categoryFilter = document.querySelector("#book-category");
    const clearButton = document.querySelector("#clear-book-search");
    const resetButton = document.querySelector("#reset-library-filters");
    const resultCount = document.querySelector("#library-results-count");

    const collections = Array.from(
        document.querySelectorAll("[data-book-collection]")
    );

    const normalize = (value) =>
        (value || "").toString().trim().toLowerCase();

    const collectionStates = collections.map((collection) => {
        const cards = Array.from(
            collection.querySelectorAll("[data-book-card]")
        );

        const button = collection.querySelector(
            "[data-collection-toggle]"
        );

        return {
            element: collection,
            cards,
            button,
            expanded: false
        };
    });

    function updateCollection(state) {
        const searchTerm = normalize(searchInput?.value);
        const selectedCategory = normalize(categoryFilter?.value);

        let matchingCards = [];

        state.cards.forEach((card) => {
            const title = normalize(card.dataset.title);
            const author = normalize(card.dataset.author);
            const category = normalize(card.dataset.category);

            const matchesSearch =
                !searchTerm ||
                title.includes(searchTerm) ||
                author.includes(searchTerm);

            const matchesCategory =
                !selectedCategory ||
                category === selectedCategory;

            const matches = matchesSearch && matchesCategory;

            if (matches) {
                matchingCards.push(card);
            }
        });

        state.cards.forEach((card) => {
            const matchIndex = matchingCards.indexOf(card);

            const matches = matchIndex !== -1;

            const exceedsLimit =
                !state.expanded && matchIndex >= 4;

            card.hidden = !matches || exceedsLimit;
        });

        state.element.hidden = matchingCards.length === 0;

        if (state.button) {
            state.button.hidden = matchingCards.length <= 4;

            const label = state.button.querySelector(
                "[data-toggle-label]"
            );

            if (label) {
                label.textContent = state.expanded
                    ? state.button.dataset.showLess
                    : state.button.dataset.showAll;
            }

            state.button.setAttribute(
                "aria-expanded",
                String(state.expanded)
            );

            const icon = state.button.querySelector("i");

            if (icon) {
                icon.classList.toggle(
                    "fa-arrow-up",
                    state.expanded
                );

                icon.classList.toggle(
                    "fa-arrow-down",
                    !state.expanded
                );
            }
        }

        return matchingCards.length;
    }

    function filterBooks() {
        let totalMatches = 0;

        collectionStates.forEach((state) => {
            totalMatches += updateCollection(state);
        });

        if (resultCount) {
            resultCount.textContent =
                `Showing ${totalMatches} books`;
        }

        const searchTerm = normalize(searchInput?.value);
        const selectedCategory = normalize(categoryFilter?.value);

        if (clearButton) {
            clearButton.hidden = !searchTerm;
        }

        if (resetButton) {
            resetButton.hidden =
                !searchTerm && !selectedCategory;
        }
    }

    // Search
    searchInput?.addEventListener("input", filterBooks);

    // Category filter
    categoryFilter?.addEventListener("change", filterBooks);

    // Clear search only
    clearButton?.addEventListener("click", () => {
        if (searchInput) {
            searchInput.value = "";
        }

        filterBooks();
        searchInput?.focus();
    });

    // Reset all filters
    resetButton?.addEventListener("click", () => {
        if (searchInput) {
            searchInput.value = "";
        }

        if (categoryFilter) {
            categoryFilter.value = "";
        }

        filterBooks();
    });

    // View All / Show Less
    collectionStates.forEach((state) => {
        if (!state.button) return;

        state.button.addEventListener("click", () => {
            state.expanded = !state.expanded;
            filterBooks();
        });
    });

    // Initial setup
    filterBooks();
});






