# -*- coding: utf-8 -*-

# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License version 2 as
# published by the Free Software Foundation.

from unittest import TestCase

from gallery_dl import extractor
from gallery_dl.extractor import elitebabes
from gallery_dl.extractor.common import Message

CDN = "https://cdn.elitebabes.com/content/"
GAL = CDN + "230856/"
THUMB = GAL + "362328_masonry_400.jpg"

PAGE = """<html><body>
<div class="slider"><img src="{thumb}"></div>
<h1>Anna Ioanovna in Katya Clover set Indivisibility</h1>
<p><a href="{tb}">bikini</a></p>
<ul class="list-gallery static css" data-title="Katya Clover"
 data-url="https://www.elitebabes.com/katya-clover/">
<li style="--w: 400; --h: 600;"><a href="{a1}" data-width="1067">
<img src="{a1w400}" srcset="{a1w800} 800w, {a1w400} 400w"></a></li>
<li style="--w: 400; --h: 600;"><a href="{a2}" data-width="1067">
<img src="{a2w400}"></a></li>
<li style="--w: 400; --h: 600;"><a href="{a1w400}"><img src="x"></a></li>
</ul>
<ul class="list-gallery static css slider">
<li><a href="{other}"><img src="{other}"></a></li></ul>
</body></html>""".format(
    thumb=THUMB, tb=GAL + "0009-01.jpg",
    a1=GAL + "0009-01.jpg", a1w400=GAL + "0009-01_w400.jpg",
    a1w800=GAL + "0009-01_w800.jpg",
    a2=GAL + "0009-02.jpg", a2w400=GAL + "0009-02_w400.jpg",
    other=CDN + "240883/0003-01.jpg",
)

URL = ("https://www.elitebabes.com/"
       "anna-ioanovna-strips-down-her-purple-bikini-86177/")


class TestElitebabesExtractor(TestCase):

    def test_media(self):
        media = elitebabes.ElitebabesExtractor._media(PAGE, "230856")
        self.assertEqual(list(media),
                         [GAL + "0009-01.jpg", GAL + "0009-02.jpg"])

    def test_items(self):
        extr = elitebabes.ElitebabesGalleryExtractor.from_url(URL)
        extr._html = lambda url: PAGE
        msgs = [msg for msg in extr.items() if msg[0] == Message.Url]
        self.assertEqual(len(msgs), 2)
        self.assertEqual(msgs[0][1], GAL + "0009-01.jpg")
        self.assertEqual(msgs[0][2]["gallery_id"], 86177)
        self.assertEqual(msgs[0][2]["model"], "Katya Clover")
        self.assertEqual(msgs[0][2]["num"], 1)
        self.assertEqual(msgs[1][1], GAL + "0009-02.jpg")
        self.assertEqual(msgs[1][2]["num"], 2)
        self.assertEqual(msgs[1][2]["extension"], "jpg")

    def test_patterns(self):
        tests = [
            (URL, elitebabes.ElitebabesGalleryExtractor),
            (URL.replace("https://www.", "https://"),
             elitebabes.ElitebabesGalleryExtractor),
            ("https://www.elitebabes.com/katya-clover/", None),
            ("https://www.elitebabes.com/model/anna-ioanovna/", None),
            ("https://www.elitebabes.com/tag/babe/", None),
            ("https://www.elitebabes.com/collections/actual-10s/", None),
            ("https://www.elitebabes.com/", None),
        ]
        for url, cls in tests:
            extr = extractor.find(url)
            if cls is None:
                self.assertIsNone(extr, url)
            else:
                self.assertIsInstance(extr, cls, url)
