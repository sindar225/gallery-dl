# -*- coding: utf-8 -*-

# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License version 2 as
# published by the Free Software Foundation.

import unittest

from gallery_dl.extractor import fapellas
from gallery_dl.extractor.common import Message
from gallery_dl import extractor

PHOTO = "https://fapellas.com/data/y/o/yoo-seorin/1000/yoo-seorin_0001.jpg"
THUMB = "https://fapellas.com/data/m/a/maxy-may/1000/maxy-may_0036.jpg"
VIDEO = "https://fapellas.com/data/m/a/maxy-may/1000/maxy-may_0035.mp4"
POSTER = "https://fapellas.com/data/m/a/maxy-may/1000/maxy-may_0035.jpg"

LISTING = """
<div class="content-item">
    <a href="https://fapellas.com/maxy-may/36/">
        <img src="{thumb}">
    </a>
    <a href="https://fapellas.com/maxy-may/36/">#36</a>
</div>
<div class="content-item">
    <a href="https://fapellas.com/maxy-may/35/">
        <img src="{poster}">
    </a>
</div>
<div class="content-item">
    <a href="https://fapellas.com/other-model/7/">
        <img src="https://fapellas.com/data/o/t/other-model/1000/x.jpg">
    </a>
    <a href="https://fapellas.com/data/m/a/maxy-may/1000/maxy-may_0035.jpg">
        <img src="{poster}">
    </a>
</div>
""".format(poster=POSTER, thumb=THUMB)

PAGE_PHOTO = """
<div class="ui-block features-video">
    <div style="width: 100%; text-align:center">
        <a href="{photo}" target="_blank">
            <img src="{photo}" alt="Yoo Seorin Nude Leaks Photo #1">
        </a>
    </div>
</div>
""".format(photo=PHOTO)

PAGE_VIDEO = """
<div class="ui-block features-video">
    <div style="width: 100%; text-align:center">
        <video poster="{poster}" preload="metadata" controls="controls">
            <source type="video/mp4" src="{video}" />
        </video>
    </div>
</div>
""".format(poster=POSTER, video=VIDEO)


class TestFapellasExtractor(unittest.TestCase):

    def test_model_items(self):
        extr = fapellas.FapellasModelExtractor.from_url(
            "https://fapellas.com/maxy-may/")

        def html(url):
            if url.endswith("page-1/"):
                return LISTING
            return ""

        extr._html = html
        msgs = [msg for msg in extr.items() if msg[0] == Message.Queue]
        self.assertEqual([msg[1] for msg in msgs], [
            "https://fapellas.com/maxy-may/36/",
            "https://fapellas.com/maxy-may/35/",
        ])
        self.assertIs(msgs[0][2]["_extractor"],
                      fapellas.FapellasPostExtractor)

    def test_photo_items(self):
        extr = fapellas.FapellasPostExtractor.from_url(
            "https://fapellas.com/yoo-seorin/1/")
        extr._html = lambda url: PAGE_PHOTO

        msgs = list(extr.items())
        self.assertEqual(msgs[-1][0], Message.Url)
        self.assertEqual(msgs[-1][1], PHOTO)
        self.assertEqual(msgs[-1][2]["type"], "photo")
        self.assertEqual(msgs[-1][2]["extension"], "jpg")

    def test_video_items(self):
        extr = fapellas.FapellasPostExtractor.from_url(
            "https://fapellas.com/maxy-may/35/")
        extr._html = lambda url: PAGE_VIDEO

        msgs = list(extr.items())
        self.assertEqual(msgs[-1][0], Message.Url)
        self.assertEqual(msgs[-1][1], VIDEO)
        data = msgs[-1][2]
        self.assertEqual(data["type"], "video")
        self.assertEqual(data["extension"], "mp4")
        self.assertEqual(data["thumbnail"], POSTER)
        self.assertEqual(data["model"], "maxy-may")
        self.assertEqual(data["id"], 35)

    def test_patterns(self):
        model = fapellas.FapellasModelExtractor
        post = fapellas.FapellasPostExtractor

        for url in ("https://fapellas.com/yoo-seorin/",
                    "https://fapellas.com/yoo-seorin",
                    "https://www.fapellas.com/yoo-seorin/"):
            self.assertIs(extractor.find(url).__class__, model, url)

        for url in ("https://fapellas.com/yoo-seorin/1/",
                    "https://fapellas.com/maxy-may/35/"):
            self.assertIs(extractor.find(url).__class__, post, url)

        for url in ("https://fapellas.com/",
                    "https://fapellas.com/videos/",
                    "https://fapellas.com/search/yoo/",
                    "https://fapellas.com/terms/",
                    "https://fapellas.com/2257/",
                    "https://fapellas.com/login/",
                    "https://fapellas.com/maxy-may/page-2/"):
            self.assertIsNone(extractor.find(url), url)


if __name__ == "__main__":
    unittest.main()
