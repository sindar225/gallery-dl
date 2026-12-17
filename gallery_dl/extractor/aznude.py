# -*- coding: utf-8 -*-

# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License version 2 as
# published by the Free Software Foundation.

"""Extractors for https://www.aznude.com/"""

from .common import Extractor, Message
from .. import text, util

BASE_PATTERN = r"(?:https?://)?(?:www\.)?aznude\.com"
STATIC_PAGES = (
    "2257", "dmca", "privacy", "terms", "contact", "report", "search",
    "login", "register",
)


class AznudeExtractor(Extractor):
    """Base class for aznude extractors"""
    category = "aznude"
    root = "https://www.aznude.com"
    directory_fmt = ("{category}", "{slug}")
    filename_fmt = "{slug}_{id}.{extension}"
    archive_fmt = "{slug}_{id}"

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
        """Yield the full-size URL and id of every picture on a page"""
        seen = set()
        for chunk in page.split('<div class="media-list-item')[1:]:
            chunk = chunk.partition(">")[2]
            if chunk.startswith(" video-list-item"):
                continue
            url = text.extr(chunk, '<a href="', '"')
            if not url:
                continue
            if "/data/azncdn/" not in url and "cdn" not in url.split("/")[2]:
                continue
            if url.endswith(".html"):
                continue
            url = text.unescape(url)
            name = url.rpartition("/")[2]
            if "/data/azncdn/" in url:
                id = name.rpartition("_")[0].rstrip("-")
            else:
                id = name.rpartition(".")[0]
            if not id or id in seen:
                continue
            seen.add(id)
            yield url, id


class AznudeStoryExtractor(AznudeExtractor):
    """Extractor for aznude story pages"""
    subcategory = "story"
    pattern = util.re_compile(
        BASE_PATTERN + r"/view/story/([^/?#])/([^/?#]+)\.html")
    example = ("https://www.aznude.com/view/story/g/"
               "gerihalliwellnudeandsexycollection.html")

    def items(self):
        _, slug = self.groups
        page = self._html(self.url)

        data = {"slug": slug}
        yield Message.Directory, "", data

        num = 0
        for url, id in self._media(page):
            num += 1
            data["num"] = num
            data["id"] = id
            msg = text.nameext_from_url(url, data.copy())
            yield Message.Url, url, msg


class AznudeCelebExtractor(AznudeExtractor):
    """Extractor for aznude celebrity pages"""
    subcategory = "celeb"
    pattern = util.re_compile(
        BASE_PATTERN + r"/view/celeb/([^/?#])/([^/?#]+)\.html")
    example = "https://www.aznude.com/view/celeb/g/gerihalliwell.html"

    def items(self):
        _, slug = self.groups
        page = self._html(self.url)

        data = {"slug": slug}
        yield Message.Directory, "", data

        num = 0
        for url, id in self._media(page):
            num += 1
            data["num"] = num
            data["id"] = id
            msg = text.nameext_from_url(url, data.copy())
            yield Message.Url, url, msg
