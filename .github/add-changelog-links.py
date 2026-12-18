#!/usr/bin/env python3
"""Link <release> entries in the metainfo to Opera's changelog.

Opera publishes one changelog per major version. The update checker's
release-url-template only supports $version, so it can't build that URL.

Only multi-line <release> entries without a <url> are changed.
"""

import re
import sys
from pathlib import Path

METAINFO = Path(__file__).resolve().parent.parent / "com.opera.Opera.metainfo.xml"
CHANGELOG_URL = "https://blogs.opera.com/desktop/changelog-for-{major}/"

RELEASE = re.compile(
    r'^(?P<indent>[ \t]*)<release\b[^>]*\bversion="(?P<major>\d+)\.[^>]*(?<!/)>\n'
    r"(?P<body>.*?)</release>",
    re.MULTILINE | re.DOTALL,
)


def add_link(match: re.Match[str]) -> str:
    if "<url" in match["body"]:
        return match[0]
    print(f"Adding changelog link for {match['major']}")
    url = CHANGELOG_URL.format(major=match["major"])
    body_start = match.start("body") - match.start()
    return (
        match[0][:body_start]
        + f'{match["indent"]}  <url type="details">{url}</url>\n'
        + match[0][body_start:]
    )


def main() -> None:
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else METAINFO
    old = path.read_text(encoding="utf-8")
    new = RELEASE.sub(add_link, old)
    if new != old:
        path.write_text(new, encoding="utf-8")


if __name__ == "__main__":
    main()
