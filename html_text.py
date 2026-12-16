# Title: HTML Text Extraction
# Author: Chaohui He
# Last Modified By: Chaohui He

from html.parser import HTMLParser


class HTMLTextParser(HTMLParser):
    ignored_tags = ("script", "style", "template", "noscript")

    def __init__(self):
        super().__init__()
        self.parts = []
        self.skip_depth = 0

    def handle_starttag(self, tag, attrs):
        if tag in self.ignored_tags:
            self.skip_depth += 1

    def handle_endtag(self, tag):
        if tag in self.ignored_tags and self.skip_depth:
            self.skip_depth -= 1

    def handle_data(self, text):
        if self.skip_depth == 0:
            self.parts.append(text)


def read_html_text(document_path):
    parser = HTMLTextParser()
    html = document_path.read_text(encoding="utf-8")
    try:
        parser.feed(html)
        parser.close()
    except (NotImplementedError, AssertionError) as error:
        # HTMLParser rejects malformed declarations differently across Python versions.
        raise ValueError("Invalid HTML declaration") from error
    return " ".join(parser.parts)
