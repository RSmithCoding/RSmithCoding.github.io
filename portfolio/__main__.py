"""CLI entry point. See specs/001-portfolio-site/contracts/build-cli.md."""

from __future__ import annotations

import argparse
import functools
import http.server
import os
import sys
import tempfile
from pathlib import Path

from .build import build_site, normalise_base
from .content import ContentError, print_warnings


def _build(args: argparse.Namespace) -> int:
    try:
        content = build_site(Path(args.content), Path(args.out), args.base_url, args.site_url)
    except ContentError as exc:
        for problem in exc.problems:
            print(f"error: {problem}", file=sys.stderr)
        return 1
    except Exception as exc:  # noqa: BLE001 - CLI boundary
        print(f"error: build failed: {exc}", file=sys.stderr)
        return 2
    print_warnings(content)
    print(f"Built {len(content.projects) + 5} pages into {args.out}/ (base {normalise_base(args.base_url)})")
    return 0


def _serve(args: argparse.Namespace) -> int:
    """Serve the build mounted at its base path, as it would be on the real host."""
    base = normalise_base(args.base_url)
    out = Path(args.out).resolve()
    root = out
    if base != "/":
        root = Path(tempfile.mkdtemp())
        mount = root / base.strip("/")
        mount.parent.mkdir(parents=True, exist_ok=True)
        mount.symlink_to(out, target_is_directory=True)

    class Handler(http.server.SimpleHTTPRequestHandler):
        def send_error(self, code, message=None, explain=None):
            page = out / "404.html"
            if code == 404 and page.exists():
                body = page.read_bytes()
                self.send_response(404)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
            else:
                super().send_error(code, message, explain)

    handler = functools.partial(Handler, directory=str(root))
    with http.server.ThreadingHTTPServer(("127.0.0.1", args.port), handler) as httpd:
        print(f"Serving {out} at http://localhost:{args.port}{base}  (Ctrl+C to stop)")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            pass
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m portfolio")
    sub = parser.add_subparsers(dest="command", required=True)

    b = sub.add_parser("build", help="Build the static site")
    b.add_argument("--content", default="content")
    b.add_argument("--out", default="dist")
    b.add_argument("--base-url", default=os.environ.get("BASE_URL", "/"))
    b.add_argument("--site-url", default=os.environ.get("SITE_URL", ""))
    b.set_defaults(func=_build)

    s = sub.add_parser("serve", help="Preview the built site locally")
    s.add_argument("--out", default="dist")
    s.add_argument("--port", type=int, default=8000)
    s.add_argument("--base-url", default=os.environ.get("BASE_URL", "/"))
    s.set_defaults(func=_serve)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
