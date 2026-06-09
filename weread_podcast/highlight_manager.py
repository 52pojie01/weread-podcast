"""Manage highlights: fetch, deduplicate, organize."""
import json
import logging
import random
from datetime import datetime
from pathlib import Path
from typing import Optional

from .weread_api import WeReadAPI

logger = logging.getLogger(__name__)


class Highlight:
    def __init__(self, book_id: str, book_title: str, text: str,
                 chapter: str = "", type_: str = "bookmark",
                 create_time: Optional[int] = None):
        self.book_id = book_id
        self.book_title = book_title
        self.text = text
        self.chapter = chapter
        self.type = type_
        self.create_time = create_time or int(datetime.now().timestamp())

    def to_dict(self) -> dict:
        return {
            "book_id": self.book_id,
            "book_title": self.book_title,
            "text": self.text,
            "chapter": self.chapter,
            "type": self.type,
            "create_time": self.create_time,
        }

    @classmethod
    def from_dict(cls, d: dict) -> "Highlight":
        d = dict(d)
        if "type" in d:
            d["type_"] = d.pop("type")
        return cls(**d)


class HighlightManager:
    def __init__(self, api: WeReadAPI):
        self.api = api
        self._highlights: list[Highlight] = []

    def fetch_all(self) -> list[Highlight]:
        """Fetch highlights from all books on shelf."""
        books = self.api.get_shelf()
        logger.info(f"Found {len(books)} books on shelf")
        all_highlights = []
        for book in books:
            book_id = str(book.get("bookId", book.get("book_id", "")))
            title = book.get("title", book.get("book", {}).get("title", "未知书名"))
            if not book_id:
                continue
            try:
                raw = self.api.get_all_highlights(book_id)
                for h in raw:
                    if h.get("text", "").strip():
                        all_highlights.append(Highlight(
                            book_id=book_id,
                            book_title=title,
                            text=h["text"].strip(),
                            chapter=str(h.get("chapter", "")),
                            type_=h.get("type", "bookmark"),
                            create_time=h.get("create_time"),
                        ))
                logger.info(f"  [{title}] {len(raw)} highlights")
            except Exception as e:
                logger.warning(f"  [{title}] failed: {e}")
        self._highlights = self._dedupe(all_highlights)
        logger.info(f"Total: {len(self._highlights)} unique highlights")
        return self._highlights

    def _dedupe(self, highlights: list[Highlight]) -> list[Highlight]:
        seen = set()
        result = []
        for h in highlights:
            key = (h.book_id, h.text)
            if key not in seen:
                seen.add(key)
                result.append(h)
        return result

    def organize(self, highlights: list[Highlight], by: str = "book",
                 max_per_group: int = 30) -> dict[str, list[Highlight]]:
        """Organize highlights into groups. Returns {group_name: [highlights]}."""
        groups: dict[str, list[Highlight]] = {}
        if by == "book":
            for h in highlights:
                groups.setdefault(h.book_title, []).append(h)
        elif by == "date":
            for h in highlights:
                day = datetime.fromtimestamp(h.create_time).strftime("%Y-%m-%d")
                groups.setdefault(day, []).append(h)
        elif by == "random":
            shuffled = list(highlights)
            random.shuffle(shuffled)
            for i in range(0, len(shuffled), max_per_group):
                groups[f"随机精选-{i // max_per_group + 1}"] = shuffled[i:i + max_per_group]
        return groups

    def save(self, path: Path):
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            json.dump([h.to_dict() for h in self._highlights], f,
                      ensure_ascii=False, indent=2)

    def load(self, path: Path):
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        self._highlights = [Highlight.from_dict(d) for d in data]
        return self._highlights
