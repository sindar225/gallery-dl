# -*- coding: utf-8 -*-

# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License version 2 as
# published by the Free Software Foundation.

"""Extractors for https://nudogram.com/"""

from .common import Extractor, Message
from .. import text

BASE_PATTERN = r"(?:https?://)?(?:[a-z]{2}\.)?nudogram\.com"


class NudogramExtractor(Extractor):
    """Base class for nudogram extractors"""
    category = "nudogram"
    root = "https://nudogram.com"
    directory_fmt = ("{category}", "{model}")
    filename_fmt = "{model}_{num:>04}.{extension}"
    archive_fmt = "{model}_{num}"

    @staticmethod
    def _model_name(page):
        name = text.extr(page, "<title>", "</title>")
        if not name:
            return ""
        name = text.unescape(name)
        return name.partition(" Nude Leaks")[0].strip()

    @staticmethod
    def _images(page, model):
        """Yield (num, full-size URL) pairs from a listing page

        Listing images carry a '_280' thumbnail suffix; the full-size
        image lives at the same path without it. Sidebars and 'related'
        blocks link to other models, so only URLs whose basename carries
        the model name are accepted.
        """
        seen = set()
        key = "/" + model + "_"
        for url in text.extract_iter(page, 'src="', '"'):
            if "/contents/" not in url or key not in url:
                continue
            if not url.endswith("_280.jpg"):
                continue
            url = url[:-8] + ".jpg"
            num = url.rpartition("_")[2].partition(".")[0]
            if num in seen:
                continue
            seen.add(num)
            yield num, url


class NudogramModelExtractor(NudogramExtractor):
    """Extractor for nudogram model pages"""
    subcategory = "model"
    pattern = BASE_PATTERN + r"/models/([^/?#]+)/?(?:s(\d+)/?)?$"
    example = "https://nudogram.com/models/MODEL/"

    def items(self):
        model, pnum = self.groups
        pnum = text.parse_int(pnum, 1)
        base = f"{self.root}/models/{model}/"

        page = self.request(base if pnum == 1 else f"{base}s{pnum}/").text

        data = {
            "model"     : model,
            "model_name": self._model_name(page),
        }
        yield Message.Directory, "", data

        seen = set()

        while True:
            count = 0
            for num, img in self._images(page, model):
                if num in seen:
                    continue
                seen.add(num)
                count += 1
                data["num"] = text.parse_int(num)
                yield Message.Url, img, text.nameext_from_url(img, data)

            if not count:
                return
            pnum += 1
            try:
                page = self.request(f"{base}s{pnum}/").text
            except self.exc.HttpError as exc:
                if exc.status == 404:
                    return
                raise


class NudogramPhotoExtractor(NudogramExtractor):
    """Extractor for nudogram photos"""
    subcategory = "photo"
    pattern = BASE_PATTERN + r"/models/([^/?#]+)/(\d+)/?$"
    example = "https://nudogram.com/models/MODEL/12345/"

    def items(self):
        model, num = self.groups
        url = f"{self.root}/models/{model}/{num}/"
        page = self.request(url).text

        key = "/" + model + "_"
        img = ""
        for src in text.extract_iter(page, 'src="', '"'):
            if "/contents/" in src and key in src:
                img = src
                break
        if not img:
            raise self.exc.NotFoundError("photo")

        data = {
            "model"     : model,
            "model_name": self._model_name(page),
            "num"       : text.parse_int(num),
        }
        yield Message.Directory, "", data
        yield Message.Url, img, text.nameext_from_url(img, data)
