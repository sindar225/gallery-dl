# -*- coding: utf-8 -*-

# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License version 2 as
# published by the Free Software Foundation.

"""Extractors for https://ladys.one/"""

from .common import Extractor, Message
from .. import text, util

BASE_PATTERN = r"(?:https?://)?(?:www\.)?ladys\.one"
STATIC_PAGES = (
    "a", "u", "category", "categories", "tag", "tags", "search",
    "page", "login", "register", "privacy", "terms", "dmca", "contact",
    "about", "blog", "faq", "videos", "photos",
)


class LadysExtractor(Extractor):
    """Base class for ladys extractors"""
    category = "ladys"
    root = "https://ladys.one"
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
        """Yield the post slugs of `model` linked in an HTML page"""
        seen = set()
        prefix = "/xxx/a-"
        for href in text.extract_iter(page, 'href="', '"'):
            if prefix not in href:
                continue
            slug = href.split(prefix, 1)[1].split("#", 1)[0].rstrip("/")
            slug = slug.split("/", 1)[0]
            slug = slug.split("?", 1)[0]
            if not slug or slug in seen or not slug.startswith(model):
                continue
                continue
            seen.add(slug)
            yield slug

    @staticmethod
    def _media(page, slug):
        """Yield the picture URLs of a post page"""
        seen = set()
        start = 'src="https://xxx-photos.ladys.one/'
        for url in text.extract_iter(page, start, '"'):
            url = "https://xxx-photos.ladys.one/" + url
            if url in seen:
                continue
            seen.add(url)
            yield url


class LadysModelExtractor(LadysExtractor):
    """Extractor for ladys model pages"""
    subcategory = "model"
    pattern = util.re_compile(BASE_PATTERN + r"/xxx/u-([^/?#]+)/?$")
    example = "https://ladys.one/xxx/u-anna-ioannova"

    def items(self):
        model = self.groups[0]
        page = self._html(self.url)

        data = {"model": model}
        yield Message.Directory, "", data

        for slug in self._posts(page, model):
            url = f"{self.root}/xxx/a-{slug}"
            data["slug"] = slug
            yield Message.Url, url, data.copy()


class LadysPostExtractor(LadysExtractor):
    """Extractor for ladys post pages"""
    subcategory = "post"
    pattern = util.re_compile(BASE_PATTERN + r"/xxx/a-([^/?#]+)/?$")
    example = "https://ladys.one/xxx/a-anna-ioannova-onlyfans"

    def items(self):
        slug = self.groups[0]
        page = self._html(self.url)

        data = {"slug": slug}
        yield Message.Directory, "", data

        num = 0
        for url in self._media(page, slug):
            num += 1
            data["num"] = num
            data["id"] = url.rpartition("/")[2].rpartition(".")[0]
            msg = text.nameext_from_url(url, data.copy())
            yield Message.Url, url, msg
