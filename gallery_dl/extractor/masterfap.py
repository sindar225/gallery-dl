# -*- coding: utf-8 -*-

# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License version 2 as
# published by the Free Software Foundation.

"""Extractors for https://www.masterfap.net/"""

from .common import Extractor, Message
from .. import text

BASE_PATTERN = r"(?:https?://)?(?:www\.)?masterfap\.net"


class MasterfapExtractor(Extractor):
    """Base class for masterfap extractors"""
    category = "masterfap"
    root = "https://www.masterfap.net"
    directory_fmt = ("{category}", "{profile}")
    filename_fmt = "{profile}_{num:>03}.{extension}"
    archive_fmt = "{profile}_{id}"
    referer = False

    def _init(self):
        # the listing returns '403' for requests without browser headers
        self.headers = {
            "Accept": ("text/html,application/xhtml+xml,application/xml;q=0.9,"
                       "image/avif,image/webp,*/*;q=0.8"),
            "Accept-Language": "en-US,en;q=0.9",
        }

    @staticmethod
    def _images(page, seen):
        """Yield full-size image URLs from a listing page

        The grid only carries '<id>-thumbnail.webp' URLs; the full-size
        image lives at the same path without the '-thumbnail' suffix.
        A shared 'seen' set is required: the site repeats some entries
        across pages, so per-page deduplication is not enough.
        """
        for url in text.extract_iter(page, 'src="', '"'):
            if "/photos/" not in url or not url.endswith("-thumbnail.webp"):
                continue
            url = url[:-len("-thumbnail.webp")] + ".webp"
            if url not in seen:
                seen.add(url)
                yield url

    def _photo_id(self, url):
        parts = url.split("/photos/")
        return parts[1].split("/")[0] if len(parts) > 1 else ""


class MasterfapProfileExtractor(MasterfapExtractor):
    """Extractor for masterfap.net profile pages"""
    subcategory = "profile"
    pattern = (BASE_PATTERN +
               r"/profile/([^/?#]+)(?:/?$|/?\?page=(\d+))")
    example = "https://www.masterfap.net/profile/PROFILE/"

    def items(self):
        profile, pnum = self.groups
        url = f"{self.root}/profile/{profile}/"
        pnum = text.parse_int(pnum, 1)

        data = {
            "profile": text.unquote(profile),
            "_http_headers": {"Referer": self.root + "/"},
        }
        yield Message.Directory, "", data

        data["num"] = 0
        seen = set()

        while True:
            try:
                page = self.request(url, params={"page": pnum}).text
            except self.exc.HttpError as exc:
                if exc.status == 404:
                    return
                raise
            data["page"] = pnum

            count = data["num"]
            for img in self._images(page, seen):
                data["num"] += 1
                data["id"] = self._photo_id(img)
                yield Message.Url, img, text.nameext_from_url(img, data)

            if data["num"] == count:
                return
            pnum += 1


class MasterfapPhotoExtractor(MasterfapExtractor):
    """Extractor for individual masterfap.net photos"""
    subcategory = "photo"
    pattern = BASE_PATTERN + r"/profile/([^/?#]+)/photos/([^/?#]+)"
    example = "https://www.masterfap.net/profile/PROFILE/photos/PHOTOID"

    def items(self):
        profile, photo_id = self.groups
        url = f"{self.root}/profile/{profile}/photos/{photo_id}/{profile}.webp"

        data = {
            "profile": text.unquote(profile),
            "id"     : photo_id,
            "num"    : 1,
        }
        data["_http_headers"] = {"Referer": self.root + "/"}
        yield Message.Directory, "", data
        yield Message.Url, url, text.nameext_from_url(url, data)
