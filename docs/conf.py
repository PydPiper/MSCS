from datetime import date
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent / "_ext"))

project = "My Slides"
author = ""
copyright = f"{date.today().year}, {author}" if author else str(date.today().year)
release = "0.1"

extensions = [
    "myst_parser",
    "sphinx_revealjs",
    "sphinx.ext.githubpages",
    "slide_directives",
]

root_doc = "index"
source_suffix = {".md": "markdown"}
exclude_patterns = ["_build"]

myst_enable_extensions = ["colon_fence", "deflist", "tasklist", "dollarmath"]

html_title = project
html_theme = "alabaster"
revealjs_static_path = ["_static"]

revealjs_style_theme = "black"
revealjs_css_files = [
    "revealjs/plugin/highlight/monokai.css",
    "theme-toggle.css",
    "slides.css",
]
revealjs_script_files = ["theme-toggle.js", "slide-fit.js"]
revealjs_script_conf = {
    "controls": True,
    "progress": True,
    "center": True,
    "hash": True,
    "slideNumber": True,
}
revealjs_script_plugins = [
    {
        "src": "revealjs/plugin/highlight/highlight.js",
        "name": "RevealHighlight",
    },
    {
        "src": "revealjs/plugin/notes/notes.js",
        "name": "RevealNotes",
    },
]
