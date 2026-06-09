"""WeRead unofficial API client."""
import time
import logging
from typing import Optional

import requests

logger = logging.getLogger(__name__)

BASE_URL = "https://weread.qq.com"


class WeReadAPI:
    def __init__(self, cookies: dict):
        self.session = requests.Session()
        self.session.cookies.update(cookies)
        self.session.headers.update({
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                          "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Referer": "https://weread.qq.com/",
        })

    def _get(self, path: str, params: Optional[dict] = None) -> dict:
        url = f"{BASE_URL}{path}"
        resp = self.session.get(url, params=params, timeout=30)
        resp.raise_for_status()
        return resp.json()

    def get_shelf(self) -> list:
        """Get bookshelf - list of books."""
        data = self._get("/web/shelf/sync")
        books = data.get("books", data.get("shelf", []))
        return books

    def get_book_info(self, book_id: str) -> dict:
        """Get book details."""
        return self._get("/web/book/info", {"bookId": book_id})

    def get_bookmarks(self, book_id: str) -> list:
        """Get highlights/bookmarks for a book."""
        data = self._get("/web/book/bookmark/list", {"bookId": book_id})
        return data.get("updated", [])

    def get_reviews(self, book_id: str) -> list:
        """Get reviews/thoughts for a book."""
        data = self._get("/web/review/list", {"bookId": book_id, "listType": 1})
        reviews = data.get("reviews", [])
        return [r.get("review", r) for r in reviews]

    def get_all_highlights(self, book_id: str) -> list:
        """Get all highlights (bookmarks + reviews) for a book."""
        highlights = []
        for bm in self.get_bookmarks(book_id):
            highlights.append({
                "bookId": book_id,
                "text": bm.get("markText", bm.get("text", "")),
                "chapter": bm.get("chapterUid", ""),
                "range": bm.get("range", ""),
                "type": "bookmark",
                "create_time": bm.get("createTime", int(time.time())),
            })
        for rv in self.get_reviews(book_id):
            content = rv.get("content", rv.get("abstract", ""))
            if content:
                highlights.append({
                    "bookId": book_id,
                    "text": content,
                    "chapter": rv.get("chapterUid", ""),
                    "range": rv.get("range", ""),
                    "type": "review",
                    "create_time": rv.get("createTime", int(time.time())),
                })
        return highlights
