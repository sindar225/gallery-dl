# -*- coding: utf-8 -*-

# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License version 2 as
# published by the Free Software Foundation.

"""Extractors for https://www.twpornstars.com/"""

from .common import Extractor, Message
from .. import text

BASE_PATTERN = r"(?:https?://)?(?:www\.|[a-z]{2}\.)?twpornstars\.com"

SIZES = ("orig", "large", "medium", "small", "thumb")


class TwpornstarsExtractor(Extractor):
    """Base class for twpornstars extractors"""
    category = "twpornstars"
    root = "https://www.twpornstars.com"
    directory_fmt = ("{category}", "{profile}")
    filename_fmt = "{profile}_{id}.{extension}"
    archive_fmt = "{profile}_{id}"

    def _init(self):
        # listing pages answer '403' to requests without browser headers
        self.headers = {
            "Accept": ("text/html,application/xhtml+xml,application/xml;q=0.9,"
                       "image/avif,image/webp,*/*;q=0.8"),
            "Accept-Language": "en-US,en;q=0.9",
        }

    def _html(self, url):
        try:
            page = self.request(url).text
        except self.exc.HttpError as exc:
            if exc.status == 403:
                raise self.exc.AbortExtraction(
                    "Cloudflare challenge - export cookies from a browser"
                ) from exc
            raise
        if "cf_chl_opt" in page:
            raise self.exc.AbortExtraction(
                "Cloudflare challenge - export cookies from a browser")
        return page

    @staticmethod
    def _media_url(url):
        """Return the full-size version of a thumbnail URL

        Media URLs in the listing lose their scheme ('https:///'), and
        the size suffix selects a resized copy.
        """
        if url.startswith("https:///"):
            url = "https://" + url[9:]
        base, sep, size = url.rpartition(":")
        return base + ":orig" if sep and size in SIZES else url

    @staticmethod
    def _thumbs(page):
        """Yield (id, is_video, image URL) for every post in a listing"""
        seen = set()
        for chunk in page.split('<div class="thumb"')[1:]:
            post_id = text.extr(chunk, 'data-post-id="', '"')
            if not post_id or post_id in seen:
                continue
            seen.add(post_id)
            img = text.extr(chunk, 'class="thumb__img" src="', '"')
            if img:
                yield post_id, 'data-isvideo="1"' in chunk[:96], img

    @staticmethod
    def _mp4(page):
        for url in text.extract_iter(page, '<source src="', '"'):
            if ".mp4" in url:
                return text.unescape(url)
        return ""

    @staticmethod
    def _post_media(page):
        """Return the video or image URL of a post page"""
        if url := TwpornstarsExtractor._mp4(page):
            return url
        for url in text.extract_iter(page, 'class="thumb__img" src="', '"'):
            return TwpornstarsExtractor._media_url(url)
        return ""

    def _video(self, post_id):
        try:
            page = self._html(f"{self.root}/p/{post_id}")
        except self.exc.HttpError:
            return ""
        return self._mp4(page)


class TwpornstarsUserExtractor(TwpornstarsExtractor):
    """Extractor for twpornstars user pages"""
    subcategory = "user"
    pattern = (BASE_PATTERN +
               r"/(?!(?:p|pages|hashtag|popular|allpornstars|videos)"
               r"(?:[/?#]|$))([^/?#]+)/?(?:\?page=(\d+))?$")
    example = "https://www.twpornstars.com/PROFILE"

    def items(self):
        profile, pnum = self.groups
        pnum = text.parse_int(pnum, 1)
        base = f"{self.root}/{profile}"

        data = {
            "profile"     : profile,
            "profile_name": "",
        }
        yield Message.Directory, "", data

        data["num"] = 0
        seen = set()

        while True:
            url = base if pnum == 1 else f"{base}?page={pnum}"
            try:
                page = self._html(url)
            except self.exc.HttpError as exc:
                if exc.status == 404:
                    return
                raise

            if not data["profile_name"]:
                title = text.extr(page, "<title>", "</title>")
                name = text.unescape(title).partition("TW Pornstars - ")[2]
                data["profile_name"] = name.partition(".")[0] or profile

            count = 0
            for post_id, video, img in self._thumbs(page):
                if post_id in seen:
                    continue
                seen.add(post_id)
                count += 1

                media = self._video(post_id) if video else ""
                if not media:
                    media = self._media_url(img)

                data["num"] += 1
                data["id"] = post_id
                yield Message.Url, media, text.nameext_from_url(media, data)

            if not count:
                return
            pnum += 1


class TwpornstarsPostExtractor(TwpornstarsExtractor):
    """Extractor for individual twpornstars posts"""
    subcategory = "post"
    pattern = BASE_PATTERN + r"/p/(\d+)"
    example = "https://www.twpornstars.com/p/12345"

    def items(self):
        post_id = self.groups[0]
        page = self._html(f"{self.root}/p/{post_id}")

        media = self._post_media(page)
        if not media:
            raise self.exc.NotFoundError("post")

        block = text.extr(page, '<span class="post post-page">', "</span>")
        profile = text.extr(
            block, 'href="https://www.twpornstars.com/', '"')

        data = {
            "profile": profile or "posts",
            "id"     : post_id,
            "num"    : 1,
        }
        yield Message.Directory, "", data
        yield Message.Url, media, text.nameext_from_url(media, data)
