# -*- coding: utf-8 -*-

# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License version 2 as
# published by the Free Software Foundation.

"""Extractors for https://fapellas.com/"""

from .common import Extractor, Message
from .. import text, util

BASE_PATTERN = r"(?:https?://)?(?:www\.)?fapellas\.com"
STATIC_PAGES = (
    "2257", "ajax", "data", "dmca", "login", "page", "privacy",
    "register", "report", "search", "shuffle", "terms", "top", "videos",
)


class FapellasExtractor(Extractor):
    """Base class for fapellas extractors"""
    category = "fapellas"
    root = "https://fapellas.com"
    directory_fmt = ("{category}", "{model}")
    filename_fmt = "{model}_{id}.{extension}"
    archive_fmt = "{model}_{id}"

    def _init(self):
        self.headers = {
            "Accept": ("text/html,application/xhtml+xml,application/xml;q=0.9,"
                       "image/avif,image/webp,*/*;q=0.8"),
            "Accept-Language": "en-US,en;q=0.9",
        }

    def _html(self, url):
        return self.request(url).text

    @staticmethod
    def _posts(page, model):
        """Yield the post IDs of `model` linked in an HTML listing"""
        seen = set()
        for href in text.extract_iter(page, '<a href="', '"'):
            if "/data/" in href:
                continue
            path = href.split("fapellas.com", 1)[-1].strip("/")
            path_model, _, post_id = path.rpartition("/")
            if path_model != model or not post_id.isdigit():
                continue
            if post_id in seen:
                continue
            seen.add(post_id)
            yield text.parse_int(post_id)


class FapellasPostExtractor(FapellasExtractor):
    """Extractor for individual posts on fapellas.com"""
    subcategory = "post"
    pattern = util.re_compile(
        BASE_PATTERN + r"/(?!(?:" + "|".join(STATIC_PAGES) +
        r")(?:/|$))([^/?#]+)/(\d+)/?$")
    example = "https://fapellas.com/yoo-seorin/12345/"

    def items(self):
        model, post_id = self.groups
        page = self._html(f"{self.root}/{model}/{post_id}/")

        pos = page.find("ui-block features-video")
        if pos < 0:
            raise self.exc.NotFoundError("post", post_id)
        block = page[pos:pos + 2000]

        if "<video" in block:
            url = text.extr(text.extr(block, "<source", ">"), 'src="', '"')
            media = "video"
            thumbnail = text.unescape(text.extr(block, 'poster="', '"'))
        else:
            url = text.extr(block, '<a href="', '"')
            media = "photo"
            thumbnail = ""

        if not url:
            raise self.exc.NotFoundError("post", post_id)

        data = {
            "model"    : model,
            "id"       : text.parse_int(post_id),
            "type"     : media,
            "thumbnail": thumbnail,
        }
        text.nameext_from_url(url, data)

        yield Message.Directory, "", data
        yield Message.Url, url, data


class FapellasModelExtractor(FapellasExtractor):
    """Extractor for all posts of a fapellas model"""
    subcategory = "model"
    pattern = util.re_compile(
        BASE_PATTERN + r"/(?!(?:" + "|".join(STATIC_PAGES) +
        r")(?:/|$))([^/?#]+)/?$")
    example = "https://fapellas.com/yoo-seorin/"

    def items(self):
        model = self.groups[0]
        data = {"model": model}
        yield Message.Directory, "", data

        data = {"_extractor": FapellasPostExtractor}
        num = 1
        while True:
            url = f"{self.root}/ajax/model/{model}/page-{num}/"
            page = self._html(url)
            if not page.strip(" \r\n\t"):
                return

            for post_id in self._posts(page, model):
                url = f"{self.root}/{model}/{post_id}/"
                yield Message.Queue, url, data
            num += 1
