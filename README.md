# Markdown slides with Sphinx

This repository turns Markdown files into a browser based slide deck using Sphinx, MyST, and Reveal.js.

## Write slides

Edit [`docs/index.md`](docs/index.md). The first heading is the deck title; each `##` heading starts a new slide. Use normal Markdown for text, lists, links, images, and fenced code blocks. Press the **S** key during a presentation to open speaker view and see notes.
The deck uses a custom cobalt-blue visual theme. Use the theme button in the upper-right corner to switch between its light and dark palettes. Its opening slides are organized as a cover, a presentation index, and a two-column text-and-image content slide.

Use a MyST container to apply custom styling to a block without writing HTML:

```md
:::{container}
:name: left-align

This paragraph is left-aligned.
:::
```

Use `slide-header` for the small header label above a slide title. Each header includes a home button linking to the header named `index`. Give the presentation index header `:name: index`; add names such as `index-1`, `index-2`, and so on for topic slides that should be linked from the index:

````md
```{slide-header}
:name: index-1

PROGRAM ORIGINS
```
````

Use `slide-title` for the cover's subtitle and supporting text. The slide title remains the `#` heading; use `##` for the subtitle and regular Markdown paragraphs for smaller text:

````md
# A Journey Along Automating the Boring Stuff

```{slide-title}
## An introduction to the OMSCS program and the idea behind accessible graduate education.

Presented by **Viktor Kis**
```
````

Use `slide-index` for a vertically stacked presentation index. Each numbered Markdown list item becomes a link to the matching `slide-header` name. Bold the title and put its description in a following paragraph:

````md
```{slide-index}
1. **Program Origins**

   How a three-way partnership launched in 2014.

2. **Accredited Online MSCS**

   The first university-accredited MSCS program.
```
````

Use `slide-main` for a Markdown body with an optional vertical stack of images. Write each image as a standalone Markdown image; omit them for a full-width text slide:

````md
```{slide-main}
Write the slide body with normal Markdown.

![First image description](./_static/example-1.svg)
![Second image description](./_static/example-2.svg)
```
````

Use `slide-grid` to arrange image and/or text cells in a page-filling grid. Set `:grid:` to `ROWSxCOLUMNS`, then separate each cell with a Markdown horizontal rule (`---`). Put a standalone image before any text in a cell to have the image use the upper portion of that cell:

````md
```{slide-grid}
:grid: 1x3

![First image](./_static/example-1.svg)
Text below the first image.

---

![Second image](./_static/example-2.svg)

---

This text-only cell will shrink its font only if needed to fit.
```
````

The number of cells must match the row and column count. Image-only cells scale the image to fit while preserving its aspect ratio; cells with an image and text reserve space for both.

### Equations and currency

MyST's `dollarmath` extension is enabled. Use single dollar signs for inline equations and double dollar signs for display equations:

````md
The change in energy is $\Delta E$.

$$
P = e^{-\Delta E/T}
$$
````

Because dollar signs mark math, escape currency dollar signs with a backslash so they render as text. For example, write `\$2M` and `\$7,000`, not `$2M` or `$7,000`.

Keep each slide as a `##` section in `docs/index.md`; you can split a large deck into additional Markdown files as the project grows.

## Preview locally

```bash
python -m pip install .
sphinx-build -b revealjs docs docs/_build/revealjs
```

Open `docs/_build/revealjs/index.html` in a browser. On Windows PowerShell, use `python -m pip install .` and `python -m sphinx -b revealjs docs docs/_build/revealjs`. Some browsers restrict Reveal.js speaker view (`S`) when opened from `file://`, but the slides and local images can still be viewed directly.

## Step through the 8-Queens genetic algorithm

Run the solver's Tkinter interface with:

```powershell
python src\ai_8queen_genetic.py --gui
```

The board starts empty. Enter the population size, generation limit, and mutation rate, then select **Start / restart**. The **Member** dropdown contains only members of the generation currently being built. Generation 0 members have no creation history; later members show their Parent A and Parent B by member number from the previous generation, followed by crossover and mutation encodings. The current member's history is shown when selected, and **Show current generation best** selects the fittest current member. Green values came from Parent A, red values from Parent B, and blue values were changed by mutation.

## Publish with GitHub Pages

The workflow in `.github/workflows/pages.yml` builds and deploys the slides whenever you push to `main`. In the repository settings, open **Pages** and set **Build and deployment** to **GitHub Actions**. After the workflow finishes, the published deck URL appears in the Pages settings and in the workflow deployment.

GitHub Pages supports one published site per repository. If you already publish a different site from this repository, choose whether this slide deck should replace it or use a separate repository.
