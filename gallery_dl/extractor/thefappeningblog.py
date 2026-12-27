# -*- coding: utf-8 -*-

# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License version 2 as
# published by the Free Software Foundation.

"""Extractors for https://thefappeningblog.com/"""

from .common import Extractor, Message
from .. import text, util

LOCALES = (
    "ca", "co", "de", "es", "fr", "gb", "it", "pt", "ru", "us",
)
BASE_PATTERN = (r"(?:https?://)?(?:www\.|(?:" + "|".join(LOCALES) +
                r")\.)?thefappeningblog\.com")
STATIC_PAGES = (
    "2257", "assets", "contacts", "dmca", "forum", "list-celebritiez",
    "privacy", "report", "search", "tag", "updates", "wp-content",
)


class ThefappeningblogExtractor(Extractor):
    """Base class for thefappeningblog extractors"""
    category = "thefappeningblog"
    root = "https://thefappeningblog.com"
    directory_fmt = ("{category}", "{model}")
    filename_fmt = "{model}_{num:>04}.{extension}"
    archive_fmt = "{model}_{num}"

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
        """Turn a '<name>_0030_350px.jpg' thumbnail into its full-size URL"""
        base, sep, ext = url.rpartition(".")
        stem, sep, size = base.rpartition("_")
        if sep and size.endswith("px") and size[:-2].isdigit():
            return f"{stem}.{ext}"

        # wordpress uploads: '<name>-1024x1536.jpg' -> '<name>.jpg'
        stem, sep, size = base.rpartition("-")
        width, _, height = size.partition("x")
        if (sep and width.isdigit() and height.isdigit() and
                len(width) >= 3 and len(height) >= 3):
            return f"{stem}.{ext}"
        return url

    @staticmethod
    def _media(page, model):
        """Yield (num, url) for every file of `model` in an HTML page"""
        seen = set()
        prefix = f"/data/{model[0]}/{model[1]}/{model}/"
        for chunk in page.split("<img ")[1:]:
            url = text.extr(chunk, 'src="', '"')
            if prefix not in url or "_avatar." in url:
                continue
            url = ThefappeningblogExtractor._fullsize(text.unescape(url))
            num = text.parse_int(
                url.rpartition("/")[2].rpartition("_")[2].partition(".")[0])
            if num in seen:
                continue
            seen.add(num)
            yield num, url


class ThefappeningblogGalleryExtractor(ThefappeningblogExtractor):
    """Extractor for thefappeningblog.com galleries"""
    subcategory = "gallery"
    pattern = util.re_compile(
        BASE_PATTERN + r"/gallery/(?!(?:" + "|".join(STATIC_PAGES) +
        r")(?:/|$))([^/?#]+)(?:/(?:page-)?(\d+))?/?$")
    example = "https://thefappeningblog.com/gallery/MODEL/"

    def items(self):
        model, pnum = self.groups
        pnum = text.parse_int(pnum, 1)

        data = {"model": model}
        yield Message.Directory, "", data

        seen = set()
        while True:
            if pnum == 1:
                url = f"{self.root}/gallery/{model}/"
            else:
                url = f"{self.root}/gallery/{model}/page-{pnum}/"
            try:
                page = self._html(url)
            except self.exc.NotFoundError:
                return
            except self.exc.HttpError as exc:
                if exc.status == 404 and pnum > 1:
                    return
                raise

            new = 0
            for num, url in self._media(page, model):
                if num in seen:
                    continue
                seen.add(num)
                new += 1
                data["num"] = num
                data["id"] = num
                msg = text.nameext_from_url(url, data.copy())
                yield Message.Url, url, msg

            if not new:
                return
            pnum += 1


class ThefappeningblogPostExtractor(ThefappeningblogExtractor):
    """Extractor for thefappeningblog.com posts"""
    subcategory = "post"
    pattern = util.re_compile(
        BASE_PATTERN + r"/(?!(?:gallery|wp-content|" +
        "|".join(STATIC_PAGES) + r")(?:/|$))([^/?#]+)/?$")
    example = "https://thefappeningblog.com/MODEL-SEXY-9-PHOTOS/"

    def items(self):
        slug = self.groups[0]
        page = self._html(f"{self.root}/{slug}/")

        data = {"model": slug}
        yield Message.Directory, "", data

        entry = text.extr(page, '<div class="entry-content', '</article>')

        num = 0
        seen = set()
        for chunk in entry.split("<img ")[1:]:
            url = text.extr(chunk, 'src="', '"')
            if "/wp-content/uploads/" not in url:
                continue
            url = self._fullsize(text.unescape(url))
            if url in seen:
                continue
            seen.add(url)
            num += 1
            data["num"] = num
            data["id"] = num
            msg = text.nameext_from_url(url, data.copy())
            yield Message.Url, url, msg

        if not num:
            raise self.exc.NotFoundError("post", slug)
