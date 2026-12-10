# -*- coding: utf-8 -*-

# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License version 2 as
# published by the Free Software Foundation.

import unittest

from gallery_dl.extractor import leakgallery
from gallery_dl.extractor.common import Message

TOKEN = "eyJhbGciOiJIUzI1NiJ9.payload.signature"
PAGE = ('{"APP_TOKEN":"' + TOKEN + '","siteTheme":{},"medias":[]}')
MEDIA = {
    "id"        : 19192774,
    "file_path" : "content6/natalia.olednik/watermark_abc_natalia_1.jpg",
    "is_video"  : False,
}


class Response():
    def __init__(self, status, url):
        self.status_code = status
        self.reason = "Forbidden"
        self.url = url
        self.text = '{"error":"FORBIDDEN"}'


class FakeHttp():
    def __init__(self, text):
        self.text = text


class TestLeakgalleryExtractor(unittest.TestCase):

    def _extractor(self, url="https://leakgallery.com/natalia.olednik"):
        extr = leakgallery.LeakgalleryUserExtractor.from_url(url)
        extr.request = lambda url, **kw: FakeHttp(PAGE)
        extr.initialize()
        return extr

    def test_token(self):
        extr = self._extractor()
        self.assertEqual(extr._token(), TOKEN)
        self.assertEqual(extr._app_token, TOKEN)

    def test_token_missing(self):
        extr = self._extractor()
        extr.request = lambda url, **kw: FakeHttp("<html>nope</html>")
        self.assertRaises(extr.exc.AbortExtraction, extr._token)

    def test_user_items(self):
        extr = self._extractor()
        calls = []

        def request_json(url, params=None, headers=None):
            calls.append((url, params, headers))
            return {"medias": [MEDIA] if url.endswith("/1") else [],
                    "page": "1"}

        extr.request_json = request_json
        items = extr.items()
        first = next(items)

        url, params, headers = calls[0]
        self.assertEqual(
            url,
            "https://api.leakgallery.com/profile/natalia.olednik/1")
        self.assertEqual(headers, {"X-App-Token": TOKEN})
        self.assertEqual(params["tag"], 0)
        self.assertEqual(params["type"], "All")
        self.assertEqual(params["sort"], "MostRecent")
        self.assertEqual(first[0], Message.Directory)
        self.assertEqual(first[1], "")
        self.assertEqual(first[2]["creator"], "natalia.olednik")

        second = next(items)
        self.assertEqual(second[0], Message.Url)
        self.assertEqual(
            second[1],
            "https://cdn.leakgallery.com/" + MEDIA["file_path"])

    def test_pagination_stops_on_empty(self):
        extr = self._extractor()
        pages = {1: [MEDIA], 2: []}
        seen = []

        def request_json(url, params=None, headers=None):
            n = int(url.rsplit("/", 1)[1])
            seen.append(n)
            return {"medias": pages[n], "page": str(n)}

        extr.request_json = request_json
        urls = [m[1] for m in extr.items() if m[0] == Message.Url]
        self.assertEqual(urls, ["https://cdn.leakgallery.com/" +
                                MEDIA["file_path"]])
        self.assertEqual(seen, [1, 2])

    def test_token_renewed_on_403(self):
        extr = self._extractor()
        counts = {"n": 0}

        def request_json(url, params=None, headers=None):
            counts["n"] += 1
            if counts["n"] == 1:
                raise extr.exc.HttpError(response=Response(403, url))
            return [MEDIA]

        extr.request_json = request_json
        data = extr._query("https://api.leakgallery.com/most-liked/1")
        self.assertEqual(data, [MEDIA])
        self.assertEqual(counts["n"], 2)

    def test_locale_patterns(self):
        from gallery_dl import extractor as extractor_module

        user = leakgallery.LeakgalleryUserExtractor
        for url in ("https://leakgallery.com/littletastey",
                    "https://leakgallery.com/littletastey/",
                    "https://leakgallery.com/ru/littletastey",
                    "https://leakgallery.com/en/littletastey",
                    "https://leakgallery.com/zh/littletastey/Photos",
                    "https://leakgallery.com/de/littletastey/Videos",
                    "https://leakgallery.com/ru/littletastey"
                    "/Videos/MostViewed"):
            extr = extractor_module.find(url)
            self.assertIs(extr.__class__, user, url)
            self.assertEqual(extr.groups[0], "littletastey", url)

    def test_locale_other_routes(self):
        from gallery_dl import extractor as extractor_module

        trending = leakgallery.LeakgalleryTrendingExtractor
        mostliked = leakgallery.LeakgalleryMostlikedExtractor
        post = leakgallery.LeakgalleryPostExtractor

        url = "https://leakgallery.com/ru/trending-medias/Week"
        extr = extractor_module.find(url)
        self.assertIs(extr.__class__, trending, url)
        self.assertEqual(extr.groups[0], "Week")

        url = "https://leakgallery.com/de/most-liked"
        self.assertIs(extractor_module.find(url).__class__, mostliked, url)

        url = "https://leakgallery.com/ru/littletastey/21434944"
        extr = extractor_module.find(url)
        self.assertIs(extr.__class__, post, url)
        self.assertEqual(extr.groups[0], "littletastey", url)
        self.assertEqual(extr.groups[1], "21434944", url)

    def test_reserved_segments(self):
        from gallery_dl import extractor as extractor_module

        for path in ("terms", "discover", "faq", "contact", "dmca", "2257",
                     "discussions", "profile", "search-advanced",
                     "user-posts"):
            for url in (f"https://leakgallery.com/{path}",
                        f"https://leakgallery.com/ru/{path}"):
                self.assertIsNone(extractor_module.find(url), url)

    def test_locale_home_is_not_a_creator(self):
        from gallery_dl import extractor as extractor_module

        for url in ("https://leakgallery.com/ru",
                    "https://leakgallery.com/ru/"):
            self.assertIsNone(extractor_module.find(url), url)


if __name__ == "__main__":
    unittest.main()
