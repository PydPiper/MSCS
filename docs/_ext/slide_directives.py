import re

from docutils import nodes
from docutils.parsers.rst import directives
from sphinx.errors import SphinxError
from sphinx.util.docutils import SphinxDirective


class SlideHeaderDirective(SphinxDirective):
    has_content = True
    option_spec = {"name": directives.unchanged}
    parse_content = True

    def run(self) -> list[nodes.Node]:
        header = nodes.container(classes=["slide-header"])
        self.add_name(header)
        self.state.nested_parse(self.content, self.content_offset, header)
        home_link = nodes.reference(
            "",
            "Home",
            refuri="#index",
            classes=["home-link"],
            **{"aria-label": "Back to presentation index", "title": "Back to index"},
        )
        home_link_paragraph = nodes.paragraph(classes=["home-link-wrapper"])
        home_link_paragraph += home_link
        header += home_link_paragraph
        return [header]


def extract_images(body: nodes.container) -> list[nodes.image]:
    images = []
    for child in list(body.children):
        if not isinstance(child, nodes.paragraph):
            continue

        paragraph_images = []
        for item in child.children:
            if isinstance(item, nodes.image):
                paragraph_images.append(item)
            elif isinstance(item, nodes.Text) and not item.astext().strip():
                continue
            else:
                paragraph_images = []
                break

        if paragraph_images:
            images.extend(paragraph_images)
            body.remove(child)
    return images


class SlideMainDirective(SphinxDirective):
    has_content = True
    parse_content = True

    def run(self) -> list[nodes.Node]:
        layout = nodes.container(classes=["content-layout"])
        body = nodes.container(classes=["content-body"])
        self.state.nested_parse(self.content, self.content_offset, body)
        images = extract_images(body)

        if images:
            visual = nodes.container(classes=["content-visual"])
            for image in images:
                visual += image
            layout += body
            layout += visual
        else:
            layout["classes"].append("content-layout-no-images")
            layout += body

        return [layout]


class SlideGridDirective(SphinxDirective):
    has_content = True
    option_spec = {"grid": directives.unchanged_required}
    parse_content = True

    def run(self) -> list[nodes.Node]:
        match = re.fullmatch(r"\s*(\d+)\s*x\s*(\d+)\s*", self.options["grid"])
        if match is None:
            raise SphinxError("slide-grid :grid: must be formatted as ROWSxCOLUMNS, e.g. 1x3")

        rows, columns = (int(value) for value in match.groups())
        if rows < 1 or columns < 1:
            raise SphinxError("slide-grid :grid: row and column counts must be positive")

        cells: list[list[nodes.Node]] = [[]]
        parsed_content = nodes.container()
        self.state.nested_parse(self.content, self.content_offset, parsed_content)

        for child in parsed_content.children:
            if isinstance(child, nodes.transition):
                if not cells[-1]:
                    raise SphinxError("slide-grid cells must not be empty")
                cells.append([])
            else:
                cells[-1].append(child)

        if not cells[-1]:
            raise SphinxError("slide-grid cells must not be empty")

        expected_cells = rows * columns
        if len(cells) != expected_cells:
            raise SphinxError(
                f"slide-grid :grid: {rows}x{columns} requires exactly "
                f"{expected_cells} cells separated by ---; found {len(cells)}"
            )

        grid = nodes.container(
            classes=["slide-grid"],
            **{
                "style": (
                    f"--slide-grid-columns: {columns}; "
                    f"--slide-grid-rows: {rows};"
                )
            },
        )
        for cell_content in cells:
            body = nodes.container()
            for child in cell_content:
                body += child

            images = extract_images(body)
            has_inline_images = any(
                isinstance(item, nodes.image) for item in body.findall(nodes.image)
            )
            has_images = bool(images) or has_inline_images
            has_text = bool(body.children)
            classes = ["slide-grid-cell"]
            if has_images and has_text:
                classes.append("slide-grid-cell-has-image")
            elif has_images:
                classes.append("slide-grid-cell-image-only")
            else:
                classes.append("slide-grid-cell-text-only")

            cell = nodes.container(classes=classes)
            if images:
                visual = nodes.container(classes=["slide-grid-cell-visual"])
                for image in images:
                    visual += image
                cell += visual
            if has_text:
                text = nodes.container(classes=["slide-grid-cell-body"])
                for child in list(body.children):
                    body.remove(child)
                    text += child
                cell += text
            grid += cell

        return [grid]


class SlideTitleDirective(SphinxDirective):
    has_content = True
    parse_content = True

    def run(self) -> list[nodes.Node]:
        content = nodes.container(classes=["slide-title"])
        self.state.nested_parse(self.content, self.content_offset, content)
        return [content]


class SlideIndexDirective(SphinxDirective):
    has_content = True
    parse_content = True

    def run(self) -> list[nodes.Node]:
        index = nodes.container(classes=["index-list"])
        self.state.nested_parse(self.content, self.content_offset, index)

        if len(index.children) != 1 or not isinstance(
            index.children[0], nodes.enumerated_list
        ):
            raise SphinxError("slide-index content must be one numbered Markdown list")

        for number, item in enumerate(index.children[0].children, start=1):
            if not isinstance(item, nodes.list_item) or not item.children:
                raise SphinxError("each slide-index entry must have a title paragraph")
            title = item.children[0]
            if not isinstance(title, nodes.paragraph) or not title.children:
                raise SphinxError("each slide-index entry must start with a title paragraph")

            link = nodes.reference("", "", refuri=f"#index-{number}")
            for child in list(title.children):
                title.remove(child)
                link += child
            title += link

        return [index]


def setup(app):
    app.add_directive("slide-header", SlideHeaderDirective)
    app.add_directive("slide-title", SlideTitleDirective)
    app.add_directive("slide-main", SlideMainDirective)
    app.add_directive("slide-grid", SlideGridDirective)
    app.add_directive("slide-index", SlideIndexDirective)
    return {"version": "1.0"}
