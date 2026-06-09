"""Generate podcast RSS feed XML."""
from datetime import datetime, timezone
from pathlib import Path
from xml.etree.ElementTree import Element, SubElement, ElementTree, indent

ITUNES_NS = "http://www.itunes.com/dtds/podcast-1.0.dtd"


def _rfc2822(dt: datetime) -> str:
    return dt.strftime("%a, %d %b %Y %H:%M:%S +0000")


class Episode:
    def __init__(self, title: str, description: str, audio_path: Path,
                 pub_date: datetime, duration_seconds: int = 0,
                 audio_url: str = ""):
        self.title = title
        self.description = description
        self.audio_path = audio_path
        self.pub_date = pub_date
        self.duration_seconds = duration_seconds
        self.audio_url = audio_url


def generate_rss(episodes: list[Episode], config: dict, output_path: Path):
    """Generate podcast RSS 2.0 XML with iTunes tags."""
    rss = Element("rss", version="2.0")
    rss.set("xmlns:itunes", ITUNES_NS)

    channel = SubElement(rss, "channel")
    SubElement(channel, "title").text = config.get("title", "微信读书笔记")
    SubElement(channel, "description").text = config.get("description", "")
    SubElement(channel, "language").text = "zh-cn"
    SubElement(channel, "link").text = config.get("base_url", "http://localhost:8080")
    SubElement(channel, "{%s}author" % ITUNES_NS).text = config.get("author", "")
    SubElement(channel, "{%s}summary" % ITUNES_NS).text = config.get("description", "")

    image = SubElement(channel, "{%s}image" % ITUNES_NS)
    image.set("href", config.get("base_url", "") + "/cover.jpg")

    for ep in episodes:
        item = SubElement(channel, "item")
        SubElement(item, "title").text = ep.title
        SubElement(item, "description").text = ep.description
        SubElement(item, "pubDate").text = _rfc2822(ep.pub_date)

        url = ep.audio_url or f"{config.get('base_url', '')}/audio/{ep.audio_path.name}"
        enclosure = SubElement(item, "enclosure")
        enclosure.set("url", url)
        enclosure.set("type", "audio/mpeg")
        file_size = ep.audio_path.stat().st_size if ep.audio_path.exists() else 0
        enclosure.set("length", str(file_size))

        guid = SubElement(item, "guid")
        guid.text = url

        mins, secs = divmod(ep.duration_seconds, 60)
        SubElement(item, "{%s}duration" % ITUNES_NS).text = f"{mins:02d}:{secs:02d}"

    output_path.parent.mkdir(parents=True, exist_ok=True)
    tree = ElementTree(rss)
    indent(tree, space="  ")
    tree.write(str(output_path), encoding="unicode", xml_declaration=True)
    return output_path
