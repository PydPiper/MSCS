(() => {
    const fitContent = (layout) => {
        const body = layout.querySelector(".content-body");
        const slides = layout.closest(".slides");

        if (!body || !slides) {
            return;
        }

        body.style.fontSize = "";
        const layoutTop = layout.getBoundingClientRect().top;
        const availableHeight = slides.getBoundingClientRect().bottom - layoutTop - 32;
        const baseFontSize = Number.parseFloat(getComputedStyle(body).fontSize);

        if (availableHeight <= 0 || body.getBoundingClientRect().height <= availableHeight) {
            return;
        }

        let low = baseFontSize * 0.2;
        let high = baseFontSize;
        let bestFit = low;

        for (let attempt = 0; attempt < 16; attempt += 1) {
            const fontSize = (low + high) / 2;
            body.style.fontSize = `${fontSize}px`;

            if (body.getBoundingClientRect().height <= availableHeight) {
                bestFit = fontSize;
                low = fontSize;
            } else {
                high = fontSize;
            }
        }

        body.style.fontSize = `${bestFit}px`;
        if (body.getBoundingClientRect().height > availableHeight) {
            console.warn("Slide text still exceeds the available height at its minimum size.");
        }
    };

    const fitCurrentSlide = () => {
        const slide = window.Reveal?.getCurrentSlide();
        const layout = slide?.querySelector(".content-layout");

        if (layout) {
            fitContent(layout);
        }
    };

    if (!window.Reveal) {
        throw new Error("Reveal.js is required to fit content slides.");
    }

    Reveal.on("ready", fitCurrentSlide);
    Reveal.on("slidechanged", fitCurrentSlide);
    Reveal.on("resize", fitCurrentSlide);
})();
