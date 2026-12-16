# -*- coding: utf-8 -*-

# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License version 2 as
# published by the Free Software Foundation.

from unittest import TestCase

from gallery_dl import extractor
from gallery_dl.extractor import titis
from gallery_dl.extractor.common import Message

BASE = "https://titis.org/uploads/posts/2022-05/"
THUMB = BASE + "thumbs/1652047463_1-p-x-1.jpg"
FULL_A = BASE + "1652047463_1-p-x-1.jpg"
FULL_PNG = BASE + "1652047450_14-p-x-14.png"
OTHER = "https://titis.org/uploads/posts/2023-01/other.jpg"

PAGE = """<html><body>
<div class="full"><div class="title"><h1>Anna Ioannova nude</h1></div>
<div class="body">
<!--TBegin:/uploads/posts/2022-05/1652047463_1-p-x-1.jpg||x-->
<a href="/uploads/posts/2022-05/1652047463_1-p-x-1.jpg" class="highslide"
 target="_blank"><div class="fotocontext">
<img data-src="{thumb}" alt="x"></div></a>
<div class="opisaka">x</div><!--TEnd--><br>
<!--TBegin:/uploads/posts/2022-05/1652047450_14-p-x-14.png||x-->
<img data-src="{thumb}" alt="x">
<a href="/uploads/posts/2022-05/1652047450_14-p-x-14.png" class="highslide"
 target="_blank"><div class="fotocontext"></div></a>
<!--TEnd-->
<a href="/uploads/posts/2022-05/1652047463_1-p-x-1.jpg"
   download><span title="Download"></span></a>
<a href="/uploads/posts/2022-05/thumbs/1652047463_1-p-x-1.jpg"
   class="highslide">thumb anchor</a>
<a href="{other}">other post</a>
</div></div>
<div class="catsfull"><a href="/uploads/posts/2024-01/rel.jpg"></a></div>
</body></html>""".format(thumb=THUMB, other=OTHER)

URL = "https://titis.org/23355-anna-ioannova-nude.html"


class TestTitisExtractor(TestCase):

    def test_media(self):
        page = PAGE.partition('<div class="full"')[2]
        media = titis.TitisExtractor._media(page)
        self.assertEqual(list(media), [FULL_A, FULL_PNG])

    def test_items(self):
        extr = titis.TitisPostExtractor.from_url(URL)
        extr._html = lambda url: PAGE
        msgs = [msg for msg in extr.items() if msg[0] == Message.Url]
        self.assertEqual(len(msgs), 2)
        self.assertEqual(msgs[0][1], FULL_A)
        self.assertEqual(msgs[0][2]["post_id"], 23355)
        self.assertEqual(msgs[0][2]["slug"], "anna-ioannova-nude")
        self.assertEqual(msgs[0][2]["num"], 1)
        self.assertEqual(msgs[0][2]["extension"], "jpg")
        self.assertEqual(msgs[1][1], FULL_PNG)
        self.assertEqual(msgs[1][2]["extension"], "png")

    def test_patterns(self):
        tests = [
            (URL, titis.TitisPostExtractor),
            (URL.replace("https://", ""), titis.TitisPostExtractor),
            ("https://titis.org/", None),
            ("https://titis.org/page/2/", None),
            ("https://titis.org/uploads/", None),
            ("https://titis.org/nude-girls/", None),
            ("https://titis.org/src.php?src=/uploads/posts/x.jpg", None),
        ]
        for url, cls in tests:
            extr = extractor.find(url)
            if cls is None:
                self.assertIsNone(extr, url)
            else:
                self.assertIsInstance(extr, cls, url)
