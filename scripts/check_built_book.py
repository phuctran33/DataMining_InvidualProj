"""Check that every page in the table of contents rendered with its assets."""

import argparse
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

import yaml

BOOK = Path(__file__).resolve().parents[1] / "book"


class LocalLinks(HTMLParser):
    def __init__(self):
        super().__init__()
        self.paths = set()

    def handle_starttag(self, tag, attrs):
        attribute = {"a": "href", "img": "src"}.get(tag)
        url = urlsplit(dict(attrs).get(attribute) or "")
        if not (url.scheme or url.netloc) and url.path.endswith((".html", ".png", ".svg")):
            self.paths.add(unquote(url.path))


def toc_pages(items):
    for item in items:
        yield item["file"]
        yield from toc_pages(item.get("sections", []))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("html_dir", nargs="?", type=Path, default=BOOK / "_build" / "html")
    args = parser.parse_args()
    toc = yaml.safe_load((BOOK / "_toc.yml").read_text(encoding="utf-8"))
    chapters = [chapter for part in toc["parts"] for chapter in part["chapters"]]
    pages = [toc["root"], *toc_pages(chapters)]
    for name in pages:
        file = args.html_dir / f"{name}.html"
        links = LocalLinks()
        links.feed(file.read_text(encoding="utf-8"))
        for target in sorted(links.paths):
            if not (file.parent / target).is_file():
                raise FileNotFoundError(f"{name}.html: {target}")
    print(f"OK: internal links and images on {len(pages)} HTML pages")


if __name__ == "__main__":
    main()
