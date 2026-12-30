import runpy
import sys
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
import requests

from web_info_extractor import (
    ExtractionError,
    PageInfo,
    WebInfoExtractor,
    main,
    parse_html,
)


def test_normal_order_and_duplicates():
    info = parse_html(
        '<title> Example Page </title><a href="/docs">a</a>'
        '<a href="https://example.com/about">b</a><a href="/docs#top">c</a>',
        "https://example.com/",
    )
    assert info == PageInfo(
        "Example Page",
        [
            "https://example.com/docs",
            "https://example.com/about",
        ],
    )
    assert info.link_count == 2


@pytest.mark.parametrize("html", ["", "<title></title>", "<p>No title</p>"])
def test_missing_or_empty_title(html):
    assert parse_html(html, "https://example.com/").title == ""


def test_link_filtering():
    html = (
        "".join(
            f'<a href="{href}">link</a>'
            for href in [
                "",
                "  ",
                "#top",
                "mailto:a@b.com",
                "javascript:void(0)",
                "ftp://example.com/a",
                "http://[broken",
                "http://",
            ]
        )
        + "<a>missing href</a>"
    )
    assert parse_html(html, "https://example.com/").links == []


def test_relative_protocol_and_query():
    info = parse_html(
        '<a href="../guide">a</a><a href="//other.test/x">b</a>'
        '<a href="?q=1&amp;p=2">c</a><a href="http://plain.test">d</a>',
        "https://example.com/docs/page",
    )
    assert info.links == [
        "https://example.com/guide",
        "https://other.test/x",
        "https://example.com/docs/page?q=1&p=2",
        "http://plain.test",
    ]


def test_fetch_redirect_base_and_timeout(monkeypatch):
    response = SimpleNamespace(
        text='<title>T</title><a href="next">x</a>',
        url="https://example.com/final/",
        raise_for_status=Mock(),
    )
    get = Mock(return_value=response)
    monkeypatch.setattr(requests, "get", get)
    result = WebInfoExtractor(3).extract("https://example.com/start")
    assert result.links == ["https://example.com/final/next"]
    response.raise_for_status.assert_called_once()
    get.assert_called_once_with("https://example.com/start", timeout=3)


@pytest.mark.parametrize(
    "error",
    [
        requests.Timeout("timeout"),
        requests.ConnectionError("offline"),
        requests.HTTPError("404"),
    ],
)
def test_http_failure(monkeypatch, error):
    get = Mock()
    if isinstance(error, requests.HTTPError):
        get.return_value.raise_for_status.side_effect = error
    else:
        get.side_effect = error
    monkeypatch.setattr(requests, "get", get)
    with pytest.raises(ExtractionError, match="Could not retrieve"):
        WebInfoExtractor().extract("https://example.com/")


@pytest.mark.parametrize(
    "url", ["file:///tmp/a", "/relative", "http://", "http://[bad"]
)
def test_invalid_url(url):
    with pytest.raises(ValueError, match="absolute HTTP"):
        WebInfoExtractor().extract(url)


@pytest.mark.parametrize("timeout", [0, -1])
def test_bad_timeout(timeout):
    with pytest.raises(ValueError, match="positive"):
        WebInfoExtractor(timeout)


@pytest.mark.parametrize("links", [[], ["https://example.com/a"]])
def test_cli_success(monkeypatch, capsys, links):
    monkeypatch.setattr(sys, "argv", ["web-info-extractor", "https://example.com/"])
    monkeypatch.setattr(
        WebInfoExtractor, "extract", lambda self, url: PageInfo("T", links)
    )
    main()
    output = capsys.readouterr().out
    assert output.startswith(f"Title: T\nLinks: {len(links)}\n")
    assert all(f"- {link}\n" in output for link in links)


def test_cli_error(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["web-info-extractor", "invalid"])
    with pytest.raises(SystemExit) as exc:
        main()
    assert exc.value.code == 1
    assert "Error:" in capsys.readouterr().err


def test_module_entrypoint(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["web-info-extractor", "https://example.com/"])
    monkeypatch.setattr(
        WebInfoExtractor, "extract", lambda self, url: PageInfo("Module", [])
    )
    runpy.run_module("web_info_extractor", run_name="__main__")
    assert "Title: Module" in capsys.readouterr().out
