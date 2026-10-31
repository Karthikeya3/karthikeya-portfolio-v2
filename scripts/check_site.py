#!/usr/bin/env python3
"""Check the published page set, local links, image candidates, and anchors."""
import argparse
from html.parser import HTMLParser
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit


EXPECTED_PAGES = {
    "index.html", "work.html", "contact.html", "resume.html", "404.html",
    "work/oramas.html", "work/hilo-design.html",
    "work/smile-guard.html", "work/nilah-collective.html",
}


class Page(HTMLParser):
    def __init__(self, text):
        super().__init__(convert_charrefs=True)
        self.anchors = set()
        self.duplicates = set()
        self.references = []
        self.feed(text)
        self.close()

    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
        if attrs.get("id"):
            if attrs["id"] in self.anchors:
                self.duplicates.add(attrs["id"])
            self.anchors.add(attrs["id"])
        if tag == "a" and attrs.get("name"):
            self.anchors.add(attrs["name"])
        for key in ("href", "src"):
            if attrs.get(key):
                self.references.append((attrs[key], self.getpos()[0]))
        # Portfolio image candidates use the standard URL + optional descriptor.
        if attrs.get("srcset"):
            for candidate in re.split(r",\s*", attrs["srcset"]):
                if candidate.strip():
                    self.references.append((candidate.split()[0], self.getpos()[0]))

    handle_startendtag = handle_starttag


def check(root):
    root = root.resolve()
    if not root.is_dir():
        return [f"Build directory does not exist: {root}"]
    files = sorted(root.rglob("*.html"))
    actual = {path.relative_to(root).as_posix() for path in files}
    errors = []
    for missing in sorted(EXPECTED_PAGES - actual):
        errors.append(f"Missing published page: {missing}")
    for unexpected in sorted(actual - EXPECTED_PAGES):
        errors.append(f"Unexpected published page: {unexpected}")
    pages = {path: Page(path.read_text(encoding="utf-8")) for path in files}
    for path, page in pages.items():
        label = path.relative_to(root).as_posix()
        for anchor in sorted(page.duplicates):
            errors.append(f"{label}: duplicate ID {anchor!r}")
        for value, line in page.references:
            parts = urlsplit(value)
            if parts.scheme or parts.netloc:
                continue
            relative = unquote(parts.path)
            if relative.startswith("/"):
                target = root / relative.lstrip("/")
            else:
                target = path.parent / relative if relative else path
            target = target.resolve()
            try:
                target.relative_to(root)
            except ValueError:
                errors.append(f"{label}:{line}: link escapes published directory: {value}")
                continue
            if target.is_dir():
                target /= "index.html"
            if not target.is_file():
                errors.append(f"{label}:{line}: missing local target: {value}")
                continue
            fragment = unquote(parts.fragment).split(":~:text=", 1)[0]
            if fragment and target.suffix.lower() == ".html":
                if target not in pages:
                    pages[target] = Page(target.read_text(encoding="utf-8"))
                if fragment not in pages[target].anchors:
                    errors.append(f"{label}:{line}: missing anchor: {value}")
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--site", type=Path, default=Path(__file__).resolve().parents[1] / "dist")
    args = parser.parse_args()
    errors = check(args.site)
    if errors:
        for error in errors:
            print(error)
        parser.exit(1, f"Site check failed: {len(errors)} issue(s).\n")
    print(f"Site check passed: {len(EXPECTED_PAGES)} pages; local href/src/srcset and anchors resolve.")


if __name__ == "__main__":
    main()
