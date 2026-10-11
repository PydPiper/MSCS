from docutils import nodes
from sphinx.util.docutils import SphinxDirective


class SlideHeaderDirective(SphinxDirective):
    has_content = True
    parse_content = True

    def run(self) -> list[nodes.Node]:
        header = nodes.container(classes=["slide-header"])
        self.state.nested_parse(self.content, self.content_offset, header)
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


class IndexSlideDirective(SphinxDirective):
    has_content = True
    parse_content = True

    def run(self) -> list[nodes.Node]:
        index = nodes.container(classes=["index-list"])
        self.state.nested_parse(self.content, self.content_offset, index)
        return [index]


def setup(app):
    app.add_directive("slide-header", SlideHeaderDirective)
    app.add_directive("content-slide", ContentSlideDirective)
    app.add_directive("index-slide", IndexSlideDirective)
    return {"version": "1.0"}
