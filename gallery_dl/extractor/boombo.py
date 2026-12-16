# -*- coding: utf-8 -*-

# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License version 2 as
# published by the Free Software Foundation.

"""Extractors for https://boombo.biz/"""

from .common import Extractor, Message
from .. import text, util

BASE_PATTERN = r"(?:https?://)?(?:www\.)?boombo\.biz"
STATIC_PAGES = (
    "page", "uploads", "search", "tags", "login", "register",
    "templates", "src.php",
)


class BoomboExtractor(Extractor):
    """Base class for boombo extractors"""
    category = "boombo"
    root = "https://boombo.biz"
    directory_fmt = ("{category}", "{post_id}_{slug}")
    filename_fmt = "{num:>03}_{id}.{extension}"
    archive_fmt = "{post_id}_{id}"

    def _init(self):
        self.headers = {
            "Accept": ("text/html,application/xhtml+xml,application/xml;q=0.9,"
                       "image/avif,image/webp,*/*;q=0.8"),
            "Accept-Language": "en-US,en;q=0.9",
        }

    def _html(self, url):
        return self.request(url).text

    @staticmethod
    def _media(page):
        """Yield the full-size URL of every picture of a post page"""
        seen = set()
        for chunk in page.split("<div class='fimg'")[1:]:
            url = ""
            end = chunk.find("</div>")
            if end != -1:
                chunk = chunk[:end]
                url = text.extr(chunk, '<a href="', '"')
            if not url:
                url = text.extr(chunk, 'data-src="', '"')
            if "/thumbs/" in url or "/uploads/posts/" not in url:
                continue
            if url.startswith("/"):
                url = "https://boombo.biz" + url
            url = text.unescape(url)
            name = url.rpartition("/")[2]
            if name in seen:
                continue
            seen.add(name)
            yield url


class BoomboPostExtractor(BoomboExtractor):
    """Extractor for boombo gallery posts"""
    subcategory = "post"
    pattern = util.re_compile(
        BASE_PATTERN + r"/en/(?!(?:" + "|".join(STATIC_PAGES) +
        r")(?:/|$))([^/?#]+)/(\d+)-([^/?#]+)\.html")
    example = "https://boombo.biz/en/naked-girls/45061-anna-ioannova.html"

    def items(self):
        _, post_id, slug = self.groups
        page = self._html(self.url)
        title = text.extr(page, "<h1", "</h1>").partition(">")[2]
        title = title.partition("<span")[0]
        page = page.partition('<div class="gallery-wrapper"')[2]
        page = page.partition('<aside class="other-photos"')[0]

        data = {
            "post_id": text.parse_int(post_id),
            "slug": slug,
            "title": text.unescape(title).strip(),
        }
        yield Message.Directory, "", data

        num = 0
        for url in self._media(page):
            num += 1
            data["num"] = num
            data["id"] = url.rpartition("/")[2].rpartition(".")[0]
            msg = text.nameext_from_url(url, data.copy())
            yield Message.Url, url, msg
