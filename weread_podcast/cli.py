"""CLI entry point using Click."""
import logging
import sys
from datetime import datetime, timezone
from pathlib import Path

import click

from .config import Config
from .highlight_manager import HighlightManager
from .rss_generator import Episode, generate_rss
from .script_generator import generate_script
from .tts_engine import text_to_speech
from .weread_api import WeReadAPI

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)


@click.group()
@click.option("--config", "-c", default=None, help="Path to config.yaml")
@click.pass_context
def cli(ctx, config):
    """Weread Podcast - 将微信读书划线转换为播客音频"""
    ctx.ensure_object(dict)
    ctx.obj["config"] = Config.load(config)


@cli.command()
@click.pass_context
def fetch(ctx):
    """从微信读书拉取所有划线"""
    cfg = ctx.obj["config"]
    api = WeReadAPI(cfg.cookies)
    mgr = HighlightManager(api)
    highlights = mgr.fetch_all()
    out = cfg.output_dir / "highlights.json"
    mgr.save(out)
    click.echo(f"✅ 拉取完成，共 {len(highlights)} 条划线，保存到 {out}")


@cli.command()
@click.option("--highlights-file", "-f", default=None, help="highlights.json path")
@click.pass_context
def generate(ctx, highlights_file):
    """从划线生成播客音频"""
    cfg = ctx.obj["config"]
    out = cfg.output_dir
    hl_path = Path(highlights_file) if highlights_file else out / "highlights.json"

    mgr = HighlightManager(None)
    highlights = mgr.load(hl_path)
    groups = mgr.organize(highlights, by=cfg.organize_by,
                          max_per_group=cfg.max_highlights_per_episode)

    episodes = []
    for name, group_highlights in groups.items():
        script = generate_script(group_highlights, name)
        script_path = out / "scripts" / f"{name}.txt"
        script_path.parent.mkdir(parents=True, exist_ok=True)
        script_path.write_text(script, encoding="utf-8")

        audio_path = out / "audio" / f"{name}.mp3"
        text_to_speech(script, cfg.voice, audio_path)
        click.echo(f"🎙️  生成: {audio_path}")

        episodes.append(Episode(
            title=name,
            description=f"《{name}》的读书笔记，共{len(group_highlights)}条划线",
            audio_path=audio_path,
            pub_date=datetime.now(timezone.utc),
            duration_seconds=0,
        ))

    rss_path = generate_rss(episodes, {
        "title": cfg.podcast_title,
        "description": cfg.podcast_description,
        "author": cfg.podcast_author,
        "base_url": cfg.podcast_base_url,
    }, out / "feed.xml")
    click.echo(f"📻 RSS: {rss_path}")


@cli.command()
@click.pass_context
def run(ctx):
    """完整流程：拉取 + 生成"""
    ctx.invoke(fetch)
    ctx.invoke(generate)


@cli.command()
@click.option("--port", "-p", default=None, type=int, help="Server port")
@click.pass_context
def serve(ctx, port):
    """启动 HTTP 服务器托管播客文件"""
    cfg = ctx.obj["config"]
    from .podcast_server import serve as do_serve
    do_serve(cfg.output_dir, port or cfg.server_port)
