"""Simple HTTP server to serve podcast files."""
import logging
from functools import partial
from http.server import HTTPServer, SimpleHTTPRequestHandler
from pathlib import Path

logger = logging.getLogger(__name__)


class PodcastHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, directory: str = ".", **kwargs):
        super().__init__(*args, directory=directory, **kwargs)

    def log_message(self, format, *args):
        logger.info(format % args)


def serve(output_dir: Path, port: int = 8080):
    """Start a simple HTTP server to serve podcast files."""
    handler = partial(PodcastHandler, directory=str(output_dir))
    server = HTTPServer(("0.0.0.0", port), handler)
    logger.info(f"Serving podcast at http://0.0.0.0:{port}/")
    logger.info(f"RSS feed: http://localhost:{port}/feed.xml")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        logger.info("Server stopped.")
        server.shutdown()
