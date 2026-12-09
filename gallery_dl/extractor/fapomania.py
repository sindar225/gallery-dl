# -*- coding: utf-8 -*-

# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License version 2 as
# published by the Free Software Foundation.

"""Extractors for https://fapomania.com/"""

from .common import Extractor, Message
from .. import text, util

BASE_PATTERN = r"(?:https?://)?(?:[a-z]{2}\.)?fapomania\.com"
STATIC_PAGES = (
    "2257", "assets", "contacts", "dmca", "list", "onlyfans",
    "privacy", "report", "terms",
)


class FapomaniaExtractor(Extractor):
    """Base class for fapomania extractors"""
    category = "fapomania"
    root = "https://fapomania.com"
    directory_fmt = ("{category}", "{profile}")
    filename_fmt = "{profile}_{id}.{extension}"
    archive_fmt = "{profile}_{id}"

    def _init(self):
        self.headers = {
            "Accept": ("text/html,application/xhtml+xml,application/xml;q=0.9,"
                       "image/avif,image/webp,*/*;q=0.8"),
            "Accept-Language": "en-US,en;q=0.9",
        }

    def _html(self, url):
        return self.request(url).text

    @staticmethod
    def _fullsize(url):
        """Turn a '<name>_0013_300px.jpg' thumbnail into its full-size URL"""
        base, sep, ext = url.rpartition(".")
        stem, sep, size = base.rpartition("_")
        if sep and size.endswith("px") and size[:-2].isdigit():
            return f"{stem}.{ext}"
        return url

    def _items(self, page, profile):
        for chunk in page.split('<div class="previzako"')[1:]:
            href = text.extr(chunk, '<a href="', '"')
            if f"/{profile}/" not in href:
                continue
            url = text.extr(chunk, 'src="', '"')
            if "/content" not in url:
                continue
            url = self._fullsize(text.unescape(url))
            num = url.rpartition("/")[2].rpartition("_")[2].partition(".")[0]
            yield text.parse_int(num), url


class FapomaniaModelExtractor(FapomaniaExtractor):
    """Extractor for fapomania model pages"""
    subcategory = "model"
    pattern = util.re_compile(
        BASE_PATTERN + r"/(?!(?:" + "|".join(STATIC_PAGES) +
        r")(?:/|$))([^/?#]+)/?$")
    example = "https://fapomania.com/MODEL/"

    def items(self):
        profile = self.groups[0]
        page = self._html(f"{self.root}/{profile}/")

        data = {"profile": profile}
        yield Message.Directory, "", data

        seen = set()
        for num, url in self._items(page, profile):
            if num in seen:
                continue
            seen.add(num)
            data["id"] = num
            data["num"] = num
            yield Message.Url, url, text.nameext_from_url(url, data)


class FapomaniaPhotoExtractor(FapomaniaExtractor):
    """Extractor for fapomania photo pages"""
    subcategory = "photo"
    pattern = util.re_compile(
        BASE_PATTERN + r"/(?!(?:" + "|".join(STATIC_PAGES) +
        r")(?:/|$))([^/?#]+)/(\d+)/?$")
    example = "https://fapomania.com/MODEL/12345/"

    def items(self):
        profile, photo_id = self.groups
        url = f"{self.root}/{profile}/{photo_id}/"
        page = self._html(url)

        block = text.extr(page, '<div class="hugmophorake">', "</div>")
        src = text.extr(block, '<img src="', '"')
        if not src:
            raise self.exc.NotFoundError("photo", photo_id)

        data = {
            "profile": profile,
            "id"     : text.parse_int(photo_id),
            "num"    : text.parse_int(photo_id),
        }
        text.nameext_from_url(src, data)

        yield Message.Directory, "", data
        yield Message.Url, src, data
