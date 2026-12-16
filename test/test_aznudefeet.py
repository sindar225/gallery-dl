# -*- coding: utf-8 -*-

# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License version 2 as
# published by the Free Software Foundation.

from unittest import TestCase

from gallery_dl import extractor
from gallery_dl.extractor import aznudefeet
from gallery_dl.extractor.common import Message

BASE = "https://cdn.aznudefeet.com/celeb_pictures/46129/"

PHOTO = BASE + "3c970986-a378-43ee-a20e-78402c6ab71e"
OTHER = BASE + "00000000-0000-0000-0000-000000000000"

ITEM = """<div class="media-list-item media-item" >
<a href="{logo}" class="picture tt show-pic">
<img src="{thumb}" class="class-x" alt="" loading="lazy">
</a></div>""".format(logo=PHOTO + "_logo.jpg", thumb=PHOTO + "_thumb.jpg")

PAGE = "{item}{item}{other}{listing}".format(
    item=ITEM,
    other=ITEM.replace(PHOTO, OTHER),
    listing="""<div class="media-list-item media-item"  >
<a href="https://cdn.aznude.com/aznudefeet/46129_200.jpg">
<img src="https://cdn.aznude.com/aznudefeet/46129_200.jpg"></a></div>""",
)

URL = "https://www.aznudefeet.com/view/celeb/s/46129/shannahbarrett.html"


class TestAznudefeetExtractor(TestCase):

    def test_media(self):
        media = aznudefeet.AznudefeetExtractor._media(PAGE, "46129")
        self.assertEqual(list(media), [
            "3c970986-a378-43ee-a20e-78402c6ab71e",
            "00000000-0000-0000-0000-000000000000",
        ])

    def test_media_other_celeb(self):
        self.assertEqual(
            list(aznudefeet.AznudefeetExtractor._media(PAGE, "99999")), [])

    def test_celeb_items(self):
        extr = aznudefeet.AznudefeetCelebExtractor.from_url(URL)
        extr._html = lambda url: PAGE
        msgs = [msg for msg in extr.items() if msg[0] == Message.Url]
        self.assertEqual(len(msgs), 2)
        self.assertEqual(msgs[0][1], PHOTO + ".jpg")
        self.assertEqual(msgs[1][1], OTHER + ".jpg")
        self.assertEqual(msgs[0][2]["celeb"], "shannahbarrett")
        self.assertEqual(msgs[0][2]["celeb_id"], 46129)
        self.assertEqual(msgs[0][2]["extension"], "jpg")

    def test_patterns(self):
        tests = [
            (URL, aznudefeet.AznudefeetCelebExtractor, 46129),
            (URL.replace("https://www.", "https://"),
             aznudefeet.AznudefeetCelebExtractor, 46129),
            (URL.replace("/s/", "/v/"),
             aznudefeet.AznudefeetCelebExtractor, 46129),
            ("https://www.aznudefeet.com/browse/celebs/a-z/s/1.html",
             None, None),
            ("https://www.aznudefeet.com/", None, None),
        ]
        for url, cls, _ in tests:
            extr = extractor.find(url)
            if cls is None:
                self.assertIsNone(extr, url)
            else:
                self.assertIsInstance(extr, cls, url)
