# -*- coding: utf-8 -*-

# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License version 2 as
# published by the Free Software Foundation.

import unittest

from gallery_dl.extractor import thefappeningblog
from gallery_dl.extractor.common import Message
from gallery_dl import extractor, text


GALLERY_URL = "https://thefappeningblog.com/gallery/nancey-miriama-kunkelova/"
POST_URL = "https://thefappeningblog.com/kaya-scodelario-sexy-9-photos/"
UPLOAD = ("https://thefappeningblog.com/wp-content/uploads/2026/12/"
          "kaya-scodelario-hot-106971-thefappeningblog.com_.jpg")
UPLOAD_SIZED = ("https://thefappeningblog.com/wp-content/uploads/2020/05/"
                "Tatiana-Dieteman-Sexy-1024x1536.jpg")


POST_PAGE = """
<article>
<div class="entry-content">
    <p><a href="{upload}"><noscript><img src="{upload}"></noscript></a></p>
    <img src="{upload}">
    <img class="lazyload" src="data:image/gif;base64,R0lGODlhAQABAIAAAP">
    <img src="{sized}">
</div>
</article>
<aside><img src="https://thefappeningblog.com/wp-content/uploads/x-other.jpg">
</aside>
""".format(upload=UPLOAD, sized=UPLOAD_SIZED)


class Response():
    def __init__(self, status, url):
        self.status_code = status
        self.reason = "Not Found"
        self.url = url


BASE = "https://thefappeningblog.com/data/n/a/nancey-miriama-kunkelova/1000/"
THUMB = BASE + "nancey-miriama-kunkelova_0030_350px.jpg"
FULL = BASE + "nancey-miriama-kunkelova_0030.jpg"
OTHER = ("https://thefappeningblog.com/data/t/h/thedaremilf/1000/"
         "thedaremilf_0040_350px.jpg")

PAGE = """
<div class="entry-content" style="text-align:center">
    <div class="avatarx">
        <img src="{avatar}">
    </div>
    <div class="item_content">
        <a href="{thumb}">
            <img src="{thumb}" alt="Nancey Photo 30">
        </a>
    </div>
</div>
</article>
<aside class="widget widget_text">
    <a href="https://thefappeningblog.com/gallery/thedaremilf/">
        <img title="thedaremilf" src="{other}">
    </a>
</aside>
""".format(avatar=BASE + "nancey-miriama-kunkelova_0030_avatar.jpg",
           thumb=THUMB, other=OTHER)


class TestThefappeningblogExtractor(unittest.TestCase):

    def test_fullsize(self):
        fullsize = thefappeningblog.ThefappeningblogExtractor._fullsize
        self.assertEqual(fullsize(THUMB), FULL)
        self.assertEqual(fullsize(FULL), FULL)
        self.assertEqual(
            fullsize("https://x.com/data/a/b/abc/1000/abc_0007_350px.jpg"),
            "https://x.com/data/a/b/abc/1000/abc_0007.jpg")
        upload = "https://x.com/wp-content/uploads/"
        self.assertEqual(fullsize(upload + "2026/12/img-1024x1536.jpg"),
                         upload + "2026/12/img.jpg")
        self.assertEqual(fullsize(upload + "2018/04/a-69-1024x683.jpg"),
                         upload + "2018/04/a-69.jpg")

    def test_media(self):
        media = thefappeningblog.ThefappeningblogExtractor._media
        self.assertEqual(
            list(media(PAGE, "nancey-miriama-kunkelova")), [(30, FULL)])
        self.assertEqual(
            list(media(PAGE, "thedaremilf")),
            [(40, OTHER.replace("_350px", ""))])

    def test_gallery_items(self):
        extr = thefappeningblog.ThefappeningblogGalleryExtractor.from_url(
            "https://thefappeningblog.com/gallery/nancey-miriama-kunkelova/")

        seen_urls = []

        def html(url):
            seen_urls.append(url)
            last = url.rstrip("/").rpartition("/")[2]
            pnum = (text.parse_int(last.partition("-")[2], 1)
                    if last.startswith("page-") else 1)
            if pnum > 3:
                raise extr.exc.NotFoundError("gallery", url)
            thumb = THUMB.replace("0030", "%04d" % pnum)
            return '<img src="%s">' % thumb

        extr._html = html
        msgs = [msg for msg in extr.items() if msg[0] == Message.Url]
        self.assertEqual(len(msgs), 3)
        self.assertEqual(seen_urls, [
            "https://thefappeningblog.com/gallery/nancey-miriama-kunkelova/",
            "https://thefappeningblog.com/gallery/nancey-miriama-kunkelova"
            "/page-2/",
            "https://thefappeningblog.com/gallery/nancey-miriama-kunkelova"
            "/page-3/",
            "https://thefappeningblog.com/gallery/nancey-miriama-kunkelova"
            "/page-4/",
        ])
        self.assertEqual(msgs[0][1], FULL.replace("0030", "0001"))
        self.assertEqual(msgs[0][2]["model"], "nancey-miriama-kunkelova")
        self.assertEqual(msgs[0][2]["id"], 1)
        self.assertEqual(msgs[0][2]["extension"], "jpg")
        self.assertEqual(msgs[-1][2]["num"], 3)

    def test_post_items(self):
        extr = thefappeningblog.ThefappeningblogPostExtractor.from_url(
            POST_URL)

        def html(url):
            return POST_PAGE

        extr._html = html
        msgs = [msg for msg in extr.items() if msg[0] == Message.Url]
        self.assertEqual(len(msgs), 2)
        self.assertEqual(msgs[0][1], UPLOAD)
        self.assertEqual(msgs[0][2]["num"], 1)
        self.assertEqual(msgs[1][1],
                         UPLOAD_SIZED.replace("-1024x1536", ""))
        self.assertEqual(msgs[1][2]["num"], 2)

    def test_post_no_media(self):
        extr = thefappeningblog.ThefappeningblogPostExtractor.from_url(
            POST_URL)
        extr._html = lambda url: "<html></html>"
        self.assertRaises(extr.exc.NotFoundError, list, extr.items())

    def test_patterns(self):
        gallery = thefappeningblog.ThefappeningblogGalleryExtractor

        for url in (GALLERY_URL, GALLERY_URL.rstrip("/"),
                    GALLERY_URL.replace("https://", "https://www.")):
            self.assertIs(extractor.find(url).__class__, gallery, url)

        extr = extractor.find(
            "https://thefappeningblog.com/gallery/nancey-miriama-kunkelova/5/")
        self.assertIs(extr.__class__, gallery)
        self.assertEqual(extr.groups[1], "5")

        extr = extractor.find(
            "https://thefappeningblog.com/gallery/nancey-miriama-kunkelova"
            "/page-2/")
        self.assertIs(extr.__class__, gallery)
        self.assertEqual(extr.groups[1], "2")

        for url in ("https://thefappeningblog.com/",
                    "https://thefappeningblog.com/forum/",
                    "https://thefappeningblog.com/dmca/",
                    "https://thefappeningblog.com/gallery/search/",
                    "https://thefappeningblog.com/gallery/"):
            self.assertIsNone(extractor.find(url), url)


if __name__ == "__main__":
    unittest.main()
