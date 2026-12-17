# -*- coding: utf-8 -*-

# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License version 2 as
# published by the Free Software Foundation.

from unittest import TestCase

from gallery_dl import extractor
from gallery_dl.extractor import aznude
from gallery_dl.extractor.common import Message

BASE = ("https://user-uploads.aznude.com/data/azncdn/geri/M5SXE======/")
FULL_A = BASE + "geri-halliwell--106339-_.jpg"
FULL_B = BASE + "geri-halliwell-body-27422-_.jpg"
THUMB = ("https://user-uploads.aznude.com/data/thumbs/geri/M5SXE======/"
         "geri-halliwell--106339-_.jpg")
CDN = "https://cdn2.aznude.com/geri/movie/geri_halliwell_9b4f65.jpg"
VIDEO = ("https://www.aznude.com/azncdn/"
         "9d531ba065994b53849d72ffc43c0bba/"
         "9d531ba065994b53849d72ffc43c0bba-hd.html")

ITEM = """<div class="media-list-item media-item" > <a href="{href}"
 class="picture tt show-pic" data-type="pic" lightbox="X"><img
 src="{thumb}" class="class-x" alt="" loading="lazy"></a></div>"""

VIDEO_ITEM = """<div class="media-list-item video-list-item"
 data-video-id="1" > <a href="{video}" data-type="video"><img
 src="{cdn}"></a></div>"""

PAGE = "".join((
    VIDEO_ITEM.format(video=VIDEO, cdn=CDN),
    ITEM.format(href=FULL_A, thumb=THUMB),
    ITEM.format(href=FULL_A, thumb=THUMB),
    ITEM.format(href=FULL_B, thumb=THUMB),
    ITEM.format(href=CDN, thumb=CDN),
))

STORY_URL = ("https://www.aznude.com/view/story/g/"
             "gerihalliwellnudeandsexycollection.html")
CELEB_URL = "https://www.aznude.com/view/celeb/g/gerihalliwell.html"


class TestAznudeExtractor(TestCase):

    def test_media(self):
        media = list(aznude.AznudeExtractor._media(PAGE))
        self.assertEqual(
            [id for _, id in media],
            ["geri-halliwell--106339", "geri-halliwell-body-27422",
             "geri_halliwell_9b4f65"])
        self.assertEqual(media[0][0], FULL_A)
        self.assertEqual(media[2][0], CDN)

    def test_story_items(self):
        extr = aznude.AznudeStoryExtractor.from_url(STORY_URL)
        extr._html = lambda url: PAGE
        msgs = [msg for msg in extr.items() if msg[0] == Message.Url]
        self.assertEqual(len(msgs), 3)
        self.assertEqual(msgs[0][1], FULL_A)
        self.assertEqual(msgs[0][2]["slug"],
                         "gerihalliwellnudeandsexycollection")
        self.assertEqual(msgs[0][2]["num"], 1)
        self.assertEqual(msgs[0][2]["extension"], "jpg")
        self.assertEqual(msgs[1][2]["num"], 2)

    def test_celeb_items(self):
        extr = aznude.AznudeCelebExtractor.from_url(CELEB_URL)
        extr._html = lambda url: PAGE
        msgs = [msg for msg in extr.items() if msg[0] == Message.Url]
        self.assertEqual(len(msgs), 3)
        self.assertEqual(msgs[0][2]["slug"], "gerihalliwell")

    def test_patterns(self):
        tests = [
            (STORY_URL, aznude.AznudeStoryExtractor),
            (STORY_URL.replace("https://www.", "https://"),
             aznude.AznudeStoryExtractor),
            (CELEB_URL, aznude.AznudeCelebExtractor),
            ("https://www.aznude.com/", None),
            ("https://www.aznude.com/view/movie/s/spiceexposed.html", None),
            (VIDEO, None),
            ("https://www.aznude.com/browse/celebs/a/1.html", None),
        ]
        for url, cls in tests:
            extr = extractor.find(url)
            if cls is None:
                self.assertIsNone(extr, url)
            else:
                self.assertIsInstance(extr, cls, url)
