# -*- coding: utf-8 -*-

# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License version 2 as
# published by the Free Software Foundation.

"""Extractors for https://titis.org/"""

from .common import Extractor, Message
from .. import text, util

BASE_PATTERN = r"(?:https?://)?(?:www\.)?titis\.org"
STATIC_PAGES = (
    "page", "uploads", "tags", "search", "feedback", "feed",
    "category", "categories", "look", "random", "login", "register",
)


class TitisExtractor(Extractor):
    """Base class for titis extractors"""
    category = "titis"
    root = "https://titis.org"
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
        for chunk in page.split("<a href=")[1:]:
            href = chunk.partition(">")[0]
            if 'class="highslide"' not in href:
                continue
            url = text.extr(href, '"', '"')
            if "/thumbs/" in url or "/uploads/posts/" not in url:
                continue
            url = text.unescape(url)
            if url.startswith("/"):
                url = "https://titis.org" + url
            name = url.rpartition("/")[2]
            if name in seen:
                continue
            seen.add(name)
            yield url


class TitisPostExtractor(TitisExtractor):
    """Extractor for titis gallery posts"""
    subcategory = "post"
    pattern = util.re_compile(
        BASE_PATTERN + r"/(?!(?:" + "|".join(STATIC_PAGES) +
        r")(?:/|$))(\d+)-([^/?#]+)\.html")
    example = "https://titis.org/23355-anna-ioannova-nude.html"

    def items(self):
        post_id, slug = self.groups
        page = self._html(self.url)
        page = page.partition('<div class="full"')[2]
        page = page.partition('<div class="catsfull"')[0]

        data = {
            "post_id": text.parse_int(post_id),
            "slug": slug,
        }
        yield Message.Directory, "", data

        num = 0
        for url in self._media(page):
            num += 1
            data["num"] = num
            data["id"] = url.rpartition("/")[2].rpartition(".")[0]
            msg = text.nameext_from_url(url, data.copy())
            yield Message.Url, url, msg
