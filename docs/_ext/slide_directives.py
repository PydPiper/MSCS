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


class ContentSlideDirective(SphinxDirective):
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


class TitleSlideDirective(SphinxDirective):
    has_content = True
    parse_content = True

    def run(self) -> list[nodes.Node]:
        content = nodes.container(classes=["title-slide"])
        self.state.nested_parse(self.content, self.content_offset, content)
        return [content]


class IndexSlideDirective(SphinxDirective):
    has_content = True
    parse_content = True

    def run(self) -> list[nodes.Node]:
        index = nodes.container(classes=["index-list"])
        self.state.nested_parse(self.content, self.content_offset, index)

        if len(index.children) != 1 or not isinstance(
            index.children[0], nodes.enumerated_list
        ):
            raise SphinxError("index-slide content must be one numbered Markdown list")

        for number, item in enumerate(index.children[0].children, start=1):
            if not isinstance(item, nodes.list_item) or not item.children:
                raise SphinxError("each index-slide entry must have a title paragraph")
            title = item.children[0]
            if not isinstance(title, nodes.paragraph) or not title.children:
                raise SphinxError("each index-slide entry must start with a title paragraph")

            link = nodes.reference("", "", refuri=f"#index-{number}")
            for child in list(title.children):
                title.remove(child)
                link += child
            title += link

        return [index]


def setup(app):
    app.add_directive("slide-header", SlideHeaderDirective)
    app.add_directive("title-slide", TitleSlideDirective)
    app.add_directive("content-slide", ContentSlideDirective)
    app.add_directive("index-slide", IndexSlideDirective)
    return {"version": "1.0"}
