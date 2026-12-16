# -*- coding: utf-8 -*-

# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License version 2 as
# published by the Free Software Foundation.

from unittest import TestCase

from gallery_dl import extractor
from gallery_dl.extractor import boombo
from gallery_dl.extractor.common import Message

BASE = "https://boombo.biz/en/uploads/posts/2022-09/"
THUMB = BASE + "thumbs/1662986350_1-boombo-biz-p-x-2.jpg"
FULL_A = BASE + "1662986350_1-boombo-biz-p-x-2.jpg"
FULL_B = BASE + "1662986332_5-boombo-biz-p-x-7.jpg"
OTHER = "https://boombo.biz/en/uploads/posts/2024-01/other.jpg"

PAGE = """<html><body>
<h1 itemprop="headline">Anna Ioannova nude
<span class="post-hero__count">(2 pics)</span></h1>
<div class="gallery-wrapper"><div class="gallery">
<div class='fimg' style="aspect-ratio:940/588"><a href="{full_a}"
 class="highslide" target="_blank"><img data-src="{thumb}"
 alt="x"></a><div class="altus">x</div></div><br>
<div class='fimg' style="aspect-ratio:750/1000"><img
 data-src="/en/uploads/posts/2022-09/{full_b}" alt="x"></div><br>
<div class='fimg'><img data-src="{thumb}" alt="thumb only"></div>
</div></div>
<aside class="other-photos"><a href="{other}"><img
 src="{other}"></a></aside>
</body></html>""".format(
    full_a=FULL_A, thumb=THUMB, full_b=FULL_B.rpartition("/")[2],
    other=OTHER,
)

URL = "https://boombo.biz/en/naked-girls/45061-anna-ioannova-nude.html"


class TestBoomboExtractor(TestCase):

    def test_media(self):
        media = boombo.BoomboExtractor._media(PAGE)
        self.assertEqual(list(media), [FULL_A, FULL_B])

    def test_items(self):
        extr = boombo.BoomboPostExtractor.from_url(URL)
        extr._html = lambda url: PAGE
        msgs = [msg for msg in extr.items() if msg[0] == Message.Url]
        self.assertEqual(len(msgs), 2)
        self.assertEqual(msgs[0][1], FULL_A)
        self.assertEqual(msgs[0][2]["post_id"], 45061)
        self.assertEqual(msgs[0][2]["slug"], "anna-ioannova-nude")
        self.assertEqual(msgs[0][2]["title"], "Anna Ioannova nude")
        self.assertEqual(msgs[0][2]["num"], 1)
        self.assertEqual(msgs[1][1], FULL_B)
        self.assertEqual(msgs[1][2]["num"], 2)
        self.assertEqual(msgs[1][2]["extension"], "jpg")

    def test_patterns(self):
        tests = [
            (URL, boombo.BoomboPostExtractor),
            (URL.replace("https://", ""), boombo.BoomboPostExtractor),
            ("https://boombo.biz/en/", None),
            ("https://boombo.biz/en/naked-girls/", None),
            ("https://boombo.biz/en/naked-girls/page/2/", None),
            ("https://boombo.biz/en/uploads/", None),
            ("https://boombo.biz/en/page/2/", None),
            ("https://boombo.biz/en/search/foo.html", None),
        ]
        for url, cls in tests:
            extr = extractor.find(url)
            if cls is None:
                self.assertIsNone(extr, url)
            else:
                self.assertIsInstance(extr, cls, url)
