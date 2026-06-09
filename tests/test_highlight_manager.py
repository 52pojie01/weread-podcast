"""Tests for HighlightManager."""
import json
import tempfile
from pathlib import Path

import pytest

from weread_podcast.highlight_manager import Highlight, HighlightManager


def make_hl(book_id="b1", book_title="测试书", text="划线内容", **kw):
    return Highlight(book_id=book_id, book_title=book_title, text=text, **kw)


class TestHighlight:
    def test_roundtrip(self):
        h = make_hl()
        d = h.to_dict()
        h2 = Highlight.from_dict(d)
        assert h2.text == h.text
        assert h2.book_title == h.book_title


class TestHighlightManager:
    def _make_manager(self):
        class FakeAPI:
            pass
        return HighlightManager(FakeAPI())

    def test_dedupe(self):
        mgr = self._make_manager()
        hl1 = make_hl(text="same")
        hl2 = make_hl(text="same")
        hl3 = make_hl(text="different")
        result = mgr._dedupe([hl1, hl2, hl3])
        assert len(result) == 2

    def test_organize_by_book(self):
        mgr = self._make_manager()
        hls = [make_hl(book_title="A", text="a1"), make_hl(book_title="A", text="a2"),
               make_hl(book_title="B", text="b1")]
        groups = mgr.organize(hls, by="book")
        assert "A" in groups and "B" in groups
        assert len(groups["A"]) == 2

    def test_organize_by_date(self):
        mgr = self._make_manager()
        hls = [make_hl(create_time=1700000000), make_hl(create_time=1700000001)]
        groups = mgr.organize(hls, by="date")
        assert len(groups) == 1  # same day

    def test_save_load(self):
        mgr = self._make_manager()
        mgr._highlights = [make_hl(text="hello"), make_hl(text="world")]
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "hl.json"
            mgr.save(path)
            mgr2 = self._make_manager()
            loaded = mgr2.load(path)
            assert len(loaded) == 2
            assert loaded[0].text == "hello"
