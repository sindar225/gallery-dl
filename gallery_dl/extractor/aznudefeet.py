# -*- coding: utf-8 -*-

# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License version 2 as
# published by the Free Software Foundation.

"""Extractors for https://www.aznudefeet.com/"""

from .common import Extractor, Message
from .. import text, util

BASE_PATTERN = r"(?:https?://)?(?:www\.)?aznudefeet\.com"
STATIC_PAGES = (
    "2257", "browse", "dmca", "girls", "privacy", "report",
    "search", "terms", "updates", "wp-content",
)


class AznudefeetExtractor(Extractor):
    """Base class for aznudefeet extractors"""
    category = "aznudefeet"
    root = "https://www.aznudefeet.com"
    directory_fmt = ("{category}", "{celeb}")
    filename_fmt = "{celeb}_{id}.{extension}"
    archive_fmt = "{celeb}_{id}"

    def _init(self):
        self.headers = {
            "Accept": ("text/html,application/xhtml+xml,application/xml;q=0.9,"
                       "image/avif,image/webp,*/*;q=0.8"),
            "Accept-Language": "en-US,en;q=0.9",
        }

    def _html(self, url):
        return self.request(url).text

    @staticmethod
    def _media(page, celeb_id):
        """Yield the ids of every picture of `celeb_id` in an HTML page"""
        seen = set()
        prefix = f"/celeb_pictures/{celeb_id}/"
        marker = '<div class="media-list-item'
        for chunk in page.split(marker)[1:]:
            url = text.extr(chunk, 'href="', '"')
            if prefix not in url:
                continue
            name = url.rpartition("/")[2]
            if name.endswith("_thumb.jpg") or name.endswith("_logo.jpg"):
                name = name.rpartition("_")[0]
            if name in seen:
                continue
            seen.add(name)
            yield name


class AznudefeetCelebExtractor(AznudefeetExtractor):
    """Extractor for aznudefeet celebrity pages"""
    subcategory = "celeb"
    pattern = util.re_compile(
        BASE_PATTERN + r"/view/celeb/(?!(?:" + "|".join(STATIC_PAGES) +
        r")(?:/|$))([^/?#]+)/(\d+)/([^/?#]+)\.html")
    example = ("https://www.aznudefeet.com"
               "/view/celeb/s/46129/shannahbarrett.html")

    def items(self):
        _, celeb_id, slug = self.groups
        page = self._html(self.url)

        data = {
            "celeb": slug,
            "celeb_id": text.parse_int(celeb_id),
        }
        yield Message.Directory, "", data

        for filename in self._media(page, celeb_id):
            url = (f"https://cdn.aznudefeet.com/celeb_pictures/"
                   f"{celeb_id}/{filename}.jpg")
            data["id"] = filename
            msg = text.nameext_from_url(url, data.copy())
            yield Message.Url, url, msg
