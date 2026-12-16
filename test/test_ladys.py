# -*- coding: utf-8 -*-

# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License version 2 as
# published by the Free Software Foundation.

from unittest import TestCase

from gallery_dl import extractor
from gallery_dl.extractor import ladys
from gallery_dl.extractor.common import Message

PHOTO = "https://xxx-photos.ladys.one/porn-anna-ioannova-onlyfans-208042.webp"
OTHER = "https://xxx-photos.ladys.one/porn-other-model-208099.webp"

MODEL_PAGE = """<html><body>
<div class="profile">
<a href="https://ladys.one/xxx/u-anna-ioannova">Anna Ioannova</a>
<img src="https://xxx-images.ladys.one/user/profile/avatar/x.webp">
</div>
<div class="feed">
<a href="https://ladys.one/xxx/a-anna-ioannova-onlyfans">
<img src="{photo}"></a>
<a href="/xxx/a-anna-ioannova-pornhub"><img src="{other}"></a>
<a href="https://ladys.one/xxx/a-anna-ioannova-onlyfans#comments">0</a>
<a href="https://ladys.one/xxx/a-ellison-g-bright-gallery">other</a>
</div>
</body></html>""".format(photo=PHOTO, other=OTHER)

POST_PAGE = """<html><body>
<article>
<img src="{photo}">
</article>
<section class="more">
<a href="/xxx/a-ellison-g-bright-gallery"><img src="{other}"></a>
</section>
</body></html>""".format(photo=PHOTO, other=OTHER)

MODEL_URL = "https://ladys.one/xxx/u-anna-ioannova"
POST_URL = "https://ladys.one/xxx/a-anna-ioanna-onlyfans"


class TestLadysExtractor(TestCase):

    def test_posts(self):
        posts = ladys.LadysExtractor._posts(MODEL_PAGE, "anna-ioannova")
        self.assertEqual(list(posts),
                         ["anna-ioannova-onlyfans", "anna-ioannova-pornhub"])

    def test_media(self):
        media = ladys.LadysExtractor._media(POST_PAGE, "x")
        self.assertEqual(list(media), [PHOTO, OTHER])

    def test_model_items(self):
        extr = ladys.LadysModelExtractor.from_url(MODEL_URL)
        extr._html = lambda url: MODEL_PAGE
        msgs = [msg for msg in extr.items() if msg[0] == Message.Url]
        self.assertEqual(len(msgs), 2)
        self.assertEqual(msgs[0][1],
                         "https://ladys.one/xxx/a-anna-ioannova-onlyfans")
        self.assertEqual(msgs[0][2]["model"], "anna-ioannova")
        self.assertEqual(msgs[0][2]["slug"], "anna-ioannova-onlyfans")
        self.assertEqual(msgs[1][1],
                         "https://ladys.one/xxx/a-anna-ioannova-pornhub")

    def test_post_items(self):
        extr = ladys.LadysPostExtractor.from_url(
            "https://ladys.one/xxx/a-anna-ioannova-onlyfans")
        extr._html = lambda url: POST_PAGE
        msgs = [msg for msg in extr.items() if msg[0] == Message.Url]
        self.assertEqual(len(msgs), 2)
        self.assertEqual(msgs[0][1], PHOTO)
        self.assertEqual(msgs[0][2]["num"], 1)
        self.assertEqual(msgs[0][2]["slug"], "anna-ioannova-onlyfans")
        self.assertEqual(msgs[1][1], OTHER)
        self.assertEqual(msgs[1][2]["num"], 2)

    def test_patterns(self):
        tests = [
            (MODEL_URL, ladys.LadysModelExtractor),
            ("https://ladys.one/xxx/u-anna-ioannova/",
             ladys.LadysModelExtractor),
            ("https://ladys.one/xxx/a-anna-ioannova-onlyfans",
             ladys.LadysPostExtractor),
            ("https://www.ladys.one/xxx/a-anna-ioannova-onlyfans",
             ladys.LadysPostExtractor),
            ("https://ladys.one/xxx/", None),
            ("https://ladys.one/", None),
            ("https://ladys.one/xxx/a-", None),
            ("https://ladys.one/xxx/u-", None),
            ("https://ladys.one/xxx/tags/foo", None),
        ]
        for url, cls in tests:
            extr = extractor.find(url)
            if cls is None:
                self.assertIsNone(extr, url)
            else:
                self.assertEqual(type(extr), cls, url)
