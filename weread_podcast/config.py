"""Configuration management."""
import os
from pathlib import Path
from dataclasses import dataclass, field
from typing import Optional

import yaml


@dataclass
class Config:
    output_dir: Path = field(default_factory=lambda: Path("output"))
    voice: str = "zh-CN-XiaoxiaoNeural"
    organize_by: str = "book"  # book, date, random
    max_highlights_per_episode: int = 30
    podcast_title: str = "微信读书笔记"
    podcast_description: str = "将微信读书划线转化为播客音频"
    podcast_author: str = "WeRead Podcast"
    podcast_base_url: str = "http://localhost:8080"
    server_port: int = 8080
    # WeRead auth
    wr_vid: str = ""
    wr_skey: str = ""
    wr_rt: str = ""
    cookie_string: str = ""

    @classmethod
    def load(cls, config_path: Optional[str] = None) -> "Config":
        paths = [
            config_path,
            "config.yaml",
            os.path.expanduser("~/.weread-podcast/config.yaml"),
        ]
        for p in paths:
            if p and Path(p).exists():
                with open(p, encoding="utf-8") as f:
                    data = yaml.safe_load(f) or {}
                return cls(**{k: v for k, v in data.items() if k in cls.__dataclass_fields__})
        return cls()

    @property
    def cookies(self) -> dict:
        if self.cookie_string:
            return dict(
                item.split("=", 1)
                for item in self.cookie_string.split(";")
                if "=" in item
            )
        cookies = {}
        if self.wr_vid:
            cookies["wr_vid"] = self.wr_vid
        if self.wr_skey:
            cookies["wr_skey"] = self.wr_skey
        if self.wr_rt:
            cookies["wr_rt"] = self.wr_rt
        return cookies
