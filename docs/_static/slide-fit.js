(() => {
    const fitContent = (layout) => {
        const body = layout.querySelector(".content-body");
        const slides = layout.closest(".slides");

        if (!body || !slides) {
            return;
        }

        fitText(body, slides.getBoundingClientRect().bottom - layout.getBoundingClientRect().top - 32);
    };

    const fitText = (body, availableHeight, constrained = false) => {
        body.style.fontSize = "";
        const baseFontSize = Number.parseFloat(getComputedStyle(body).fontSize);
        const fits = () =>
            constrained
                ? body.scrollHeight <= body.clientHeight
                : body.getBoundingClientRect().height <= availableHeight;

        if (availableHeight <= 0 || fits()) {
            return;
        }

        let low = baseFontSize * 0.2;
        let high = baseFontSize;
        let bestFit = low;

        for (let attempt = 0; attempt < 16; attempt += 1) {
            const fontSize = (low + high) / 2;
            body.style.fontSize = `${fontSize}px`;

            if (fits()) {
                bestFit = fontSize;
                low = fontSize;
            } else {
                high = fontSize;
            }
        }

        body.style.fontSize = `${bestFit}px`;
        if (!fits()) {
            console.warn("Slide text still exceeds the available height at its minimum size.");
        }
    };

    const fitGrid = (layout) => {
        const slides = layout.closest(".slides");
        if (!slides) {
            return;
        }

        const slidesRect = slides.getBoundingClientRect();
        const scale = slidesRect.height / slides.offsetHeight;
        const availableHeight =
            (slidesRect.bottom - layout.getBoundingClientRect().top) / scale - 32;
        if (!Number.isFinite(scale) || scale <= 0 || availableHeight <= 0) {
            return;
        }

        layout.style.height = `${availableHeight}px`;
        layout.querySelectorAll(".slide-grid-cell-body").forEach((body) => {
            fitText(body, body.clientHeight, true);
        });
    };

    const fitCurrentSlide = () => {
        const slide = window.Reveal?.getCurrentSlide();
        const layout = slide?.querySelector(".content-layout");
        const grid = slide?.querySelector(".slide-grid");

        if (layout) {
            fitContent(layout);
        }
        if (grid) {
            fitGrid(grid);
        }
    };

    if (!window.Reveal) {
        throw new Error("Reveal.js is required to fit content slides.");
    }

    Reveal.on("ready", fitCurrentSlide);
    Reveal.on("slidechanged", fitCurrentSlide);
    Reveal.on("resize", fitCurrentSlide);
})();
