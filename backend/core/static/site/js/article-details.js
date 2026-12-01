
document.addEventListener("DOMContentLoaded", function () {

    const articleBody = document.querySelector(".article-body");

    const smaller = document.querySelector('[data-reading-size="smaller"]');
    const larger = document.querySelector('[data-reading-size="larger"]');
    const reset = document.querySelector('[data-reading-size="reset"]');

    if (!articleBody || !smaller || !larger || !reset) {
        console.warn("Article reading controls not found.");
        return;
    }

    let fontSize = 17.28;

    function updateFontSize() {
        articleBody.style.fontSize = fontSize + "px";
    }

    smaller.addEventListener("click", function () {
        fontSize = Math.max(14, fontSize - 2);
        updateFontSize();
    });

    larger.addEventListener("click", function () {
        fontSize = Math.min(28, fontSize + 2);
        updateFontSize();
    });

    reset.addEventListener("click", function () {
        fontSize = 17.28;
        updateFontSize();
    });

});
