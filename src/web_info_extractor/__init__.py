"""Small, deterministic webpage information extractor."""

from dataclasses import dataclass
from urllib.parse import urldefrag, urljoin, urlsplit

import requests
from bs4 import BeautifulSoup


@dataclass(frozen=True)
class PageInfo:
    title: str
    links: list[str]

    @property
    def link_count(self) -> int:
        return len(self.links)


class ExtractionError(RuntimeError):
    """A page could not be retrieved."""


def parse_html(html: str, base_url: str) -> PageInfo:
    """Extract title and unique HTTP(S) links in document order.

    Empty hrefs and fragment-only references are skipped. Other fragments are
    removed so anchors within a document do not inflate its count.
    """
    soup = BeautifulSoup(html, "html.parser")
    title = soup.title.get_text(" ", strip=True) if soup.title else ""
    links: list[str] = []
    seen: set[str] = set()
    for anchor in soup.find_all("a", href=True):
        href = anchor["href"].strip()
        if not href or href.startswith("#"):
            continue
        try:
            absolute = urldefrag(urljoin(base_url, href))[0]
            parts = urlsplit(absolute)
            valid = parts.scheme.lower() in {"http", "https"} and bool(parts.hostname)
        except ValueError:
            continue
        if valid and absolute not in seen:
            seen.add(absolute)
            links.append(absolute)
    return PageInfo(title, links)


class WebInfoExtractor:
    """Fetch a page with a finite timeout and parse its response."""

    def __init__(self, timeout: float = 10.0) -> None:
        if timeout <= 0:
            raise ValueError("timeout must be positive")
        self.timeout = timeout

    def extract(self, url: str) -> PageInfo:
        try:
            parts = urlsplit(url)
            valid = parts.scheme.lower() in {"http", "https"} and bool(parts.hostname)
        except ValueError as exc:
            raise ValueError("URL must be an absolute HTTP(S) URL") from exc
        if not valid:
            raise ValueError("URL must be an absolute HTTP(S) URL")
        try:
            response = requests.get(url, timeout=self.timeout)
            response.raise_for_status()
        except requests.RequestException as exc:
            raise ExtractionError(f"Could not retrieve {url}: {exc}") from exc
        return parse_html(response.text, response.url)


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser(
        description="Extract a page title and HTTP(S) links"
    )
    parser.add_argument("url")
    args = parser.parse_args()
    try:
        info = WebInfoExtractor().extract(args.url)
    except (ExtractionError, ValueError) as exc:
        parser.exit(1, f"Error: {exc}\n")
    print(f"Title: {info.title}")
    print(f"Links: {info.link_count}")
    for link in info.links:
        print(f"- {link}")
