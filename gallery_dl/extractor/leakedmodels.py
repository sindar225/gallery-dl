# -*- coding: utf-8 -*-

# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License version 2 as
# published by the Free Software Foundation.

"""Extractors for https://rs.leakedmodels.com/"""

from .common import Extractor, Message
from .. import text

import re

BASE_PATTERN = r"(?:https?://)?(?:www\.)?rs\.leakedmodels\.com"

THUMB_PATTERN = re.compile(r'_(\d+)_thb\.(\w+)')


class LeakedmodelsExtractor(Extractor):
    """Base class for leakedmodels extractors"""
    category = "leakedmodels"
    root = "https://rs.leakedmodels.com"
    directory_fmt = ("{category}", "{model}")
    filename_fmt = "{model}_{num:>04}.{extension}"
    archive_fmt = "{model}_{num}"

    @staticmethod
    def _images(page, model):
        """Yield (num, full-size URL) pairs from a listing page

        Listing images carry a '_thb' (thumbnail) suffix; the full-size
        image lives at the same path without it. Sidebars and 'related'
        blocks link to other models, so only URLs whose basename carries
        the model name are accepted.
        """
        seen = set()
        for url in text.extract_iter(page, 'src="', '"'):
            if "/" + model + "_" not in url:
                continue
            match = THUMB_PATTERN.search(url)
            if not match:
                continue
            num = match.group(1)
            if num in seen:
                continue
            seen.add(num)
            yield num, url.replace("_thb.", ".")


class LeakedmodelsModelExtractor(LeakedmodelsExtractor):
    """Extractor for leakedmodels.com model pages"""
    subcategory = "model"
    pattern = BASE_PATTERN + r"/([^/?#]+)(?:/?$|/page-(\d+)/?$)"
    example = "https://rs.leakedmodels.com/MODEL/"

    def items(self):
        model, pnum = self.groups
        base = f"{self.root}/{model}/"
        pnum = text.parse_int(pnum, 1)

        data = {"model": text.unquote(model)}
        yield Message.Directory, "", data

        seen = set()

        while True:
            url = base if pnum == 1 else f"{base}page-{pnum}/"
            page = self.request(url).text

            count = 0
            for num, img in self._images(page, model):
                # pagination wraps around: the page after the last one
                # repeats the previous page instead of returning 404
                if num in seen:
                    continue
                seen.add(num)
                count += 1
                data["num"] = text.parse_int(num)
                yield Message.Url, img, text.nameext_from_url(img, data)

            if not count:
                return
            pnum += 1
