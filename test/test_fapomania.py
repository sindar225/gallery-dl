# -*- coding: utf-8 -*-

# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License version 2 as
# published by the Free Software Foundation.

import unittest

from gallery_dl.extractor import fapomania
from gallery_dl.extractor.common import Message
from gallery_dl import extractor

THUMB = ("https://fapomania.com/content2/n/a/natalia-olednik/1000/"
         "natalia-olednik_0013_300px.jpg")
FULL = ("https://fapomania.com/content2/n/a/natalia-olednik/1000/"
        "natalia-olednik_0013.jpg")
OTHER = ("https://fapomania.com/content2/a/i/aika-sawaguchi/1000/"
         "aika-sawaguchi_0051_300px.jpg")

LISTING = """<div class="previzako">
    <a href="https://fapomania.com/natalia-olednik/13/">
        <div class="previzakoimag">
            <img src="{thumb}" alt="">
        </div>
    </a>
</div>
<div class="previzako">
    <a href="https://fapomania.com/aika-sawaguchi/51/">
        <div class="previzakoimag">
            <img src="{other}" alt="Aika Sawaguchi">
        </div>
    </a>
</div>
<div class="previzako">
    <a href="https://join3.bannedsextapes.com/track/xyz">
        <div class="previzakoimag">
            <img src="https://fapomania.com/assets/images/icloud.png">
        </div>
    </a>
</div>
""".format(thumb=THUMB, other=OTHER)

PHOTO = """<div class="hugmophorake">
    <a href="https://fapomania.com/natalia-olednik/13/">
        <img src="{full}" alt="Natalia Olednik / natalia.olednik">
    </a>
</div>
""".format(full=FULL)


class TestFapomaniaExtractor(unittest.TestCase):

    def test_fullsize(self):
        fullsize = fapomania.FapomaniaExtractor._fullsize
        self.assertEqual(fullsize(THUMB), FULL)
        self.assertEqual(fullsize(FULL), FULL)
        self.assertEqual(
            fullsize("https://fapomania.com/a/b/1000/b_0007_300px.jpg"),
            "https://fapomania.com/a/b/1000/b_0007.jpg")

    def test_model_items(self):
        extr = fapomania.FapomaniaModelExtractor.from_url(
            "https://fapomania.com/natalia-olednik/")
        extr._html = lambda url: LISTING

        urls = [msg[1] for msg in extr.items() if msg[0] == Message.Url]
        self.assertEqual(urls, [FULL])

    def test_model_metadata(self):
        extr = fapomania.FapomaniaModelExtractor.from_url(
            "https://ru.fapomania.com/natalia-olednik/")
        extr._html = lambda url: LISTING

        data = list(extr.items())[-1][2]
        self.assertEqual(data["profile"], "natalia-olednik")
        self.assertEqual(data["id"], 13)
        self.assertEqual(data["num"], 13)
        self.assertEqual(data["extension"], "jpg")
        self.assertEqual(data["filename"], "natalia-olednik_0013")

    def test_photo_items(self):
        extr = fapomania.FapomaniaPhotoExtractor.from_url(
            "https://fapomania.com/natalia-olednik/1/")
        extr._html = lambda url: PHOTO

        msgs = list(extr.items())
        self.assertEqual(msgs[-1][0], Message.Url)
        self.assertEqual(msgs[-1][1], FULL)
        self.assertEqual(msgs[-1][2]["profile"], "natalia-olednik")
        self.assertEqual(msgs[-1][2]["id"], 1)
        self.assertEqual(msgs[-1][2]["num"], 1)

    def test_patterns(self):
        model = fapomania.FapomaniaModelExtractor
        photo = fapomania.FapomaniaPhotoExtractor

        for url in ("https://fapomania.com/natalia-olednik/",
                    "https://fapomania.com/natalia-olednik",
                    "https://ru.fapomania.com/natalia-olednik/",
                    "https://de.fapomania.com/natalia-olednik/"):
            self.assertIs(extractor.find(url).__class__, model, url)

        self.assertIs(extractor.find(
            "https://fapomania.com/natalia-olednik/5/").__class__, photo)

        for url in ("https://fapomania.com/",
                    "https://fapomania.com/list/",
                    "https://fapomania.com/terms",
                    "https://fapomania.com/dmca/",
                    "https://fapomania.com/assets/css/styles.css?4"):
            self.assertIsNone(extractor.find(url), url)


if __name__ == "__main__":
    unittest.main()
