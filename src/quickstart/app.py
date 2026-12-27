import mimetypes
from pathlib import Path

import webview


class Api:
    def __init__(self):
        self.count = 0

    def ping(self):
        return "pong"

    def increment(self):
        self.count += 1
        return self.count


def run(root: Path, dev_url: str | None = None) -> None:
    index = root / "web" / "dist" / "index.html"
    # ponytail: Windows Bottle can serve .js as text/plain, blocking ES modules.
    # Verified: add_type overrides the default text/javascript on this machine.
    mimetypes.add_type("application/javascript", ".js")
    if not dev_url and not index.exists():
        raise SystemExit(f"Built UI missing at {index}; run: cd web && npm run build")
    webview.create_window("document_extractor", url=dev_url or str(index), js_api=Api())
    webview.start(http_server=not dev_url)
