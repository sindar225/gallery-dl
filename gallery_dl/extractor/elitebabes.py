# -*- coding: utf-8 -*-

# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License version 2 as
# published by the Free Software Foundation.

"""Extractors for https://www.elitebabes.com/"""

from .common import Extractor, Message
from .. import text, util

BASE_PATTERN = r"(?:https?://)?(?:www\.)?elitebabes\.com"
STATIC_PAGES = (
    "collections", "tag", "page", "feed", "wp-login", "wp-content",
    "wp-admin", "model", "search", "category",
)


class ElitebabesExtractor(Extractor):
    """Base class for elitebabes extractors"""
    category = "elitebabes"
    root = "https://www.elitebabes.com"
    directory_fmt = ("{category}", "{model}", "{gallery_id}")
    filename_fmt = "{num:>03}.{extension}"
    archive_fmt = "{gallery_id}_{num}"

    def _init(self):
        self.headers = {
            "Accept": ("text/html,application/xhtml+xml,application/xml;q=0.9,"
                       "image/avif,image/webp,*/*;q=0.8"),
            "Accept-Language": "en-US,en;q=0.9",
        }

    def _html(self, url):
        return self.request(url).text

    @staticmethod
    def _media(page, gallery_id):
        """Yield the full-size URL of every picture of a gallery"""
        seen = set()
        block = page.partition('<ul class="list-gallery static')[2]
        block = block.partition("</ul>")[0]
        for chunk in block.split("<li")[1:]:
            url = text.extr(chunk, '<a href="', '"')
            if ".jpg" not in url or "/content/" not in url:
                continue
            name = url.rpartition("/")[2]
            if "_w" in name or name in seen:
                continue
            seen.add(name)
            yield text.unescape(url)


class ElitebabesGalleryExtractor(ElitebabesExtractor):
    """Extractor for elitebabes picture galleries"""
    subcategory = "gallery"
    pattern = util.re_compile(
        BASE_PATTERN + r"/(?!(?:" + "|".join(STATIC_PAGES) +
        r")(?:/|$))([^/?#]+)-(\d+)/?$")
    example = ("https://www.elitebabes.com/"
               "mesmerizing-anna-ioanovna-in-the-forest-86177/")

    def items(self):
        slug, gallery_id = self.groups
        page = self._html(self.url)

        data = {
            "gallery_id": text.parse_int(gallery_id),
            "slug": slug,
            "model": text.unescape(text.extr(page, ' data-title="', '"')),
            "title": text.unescape(text.extr(page, "<h1", "</h1>")
                                   .partition(">")[2]).strip(),
        }
        yield Message.Directory, "", data

        num = 0
        for url in self._media(page, gallery_id):
            num += 1
            data["num"] = num
            data["id"] = url.rpartition("/")[2].rpartition(".")[0]
            msg = text.nameext_from_url(url, data.copy())
            yield Message.Url, url, msg
