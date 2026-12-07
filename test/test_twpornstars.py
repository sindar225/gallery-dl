# -*- coding: utf-8 -*-

# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License version 2 as
# published by the Free Software Foundation.

import unittest

from gallery_dl.extractor import twpornstars
from gallery_dl.extractor.common import Message
from gallery_dl import extractor

POST_ID = "86413110"
VIDEO_ID = "56449028"

IMAGE_SRC = "https:///pbs.twimg.com/media/HYGMTooWAAA5m2z.jpg"
VIDEO_THUMB = ("https:///pbs.twimg.com/ext_tw_video_thumb/"
               "1740776822759890944/pu/img/vTzKCrX_pWX9c__w.jpg")

IMAGE_URL = "https://pbs.twimg.com/media/HYGMTooWAAA5m2z.jpg:orig"
VIDEO_URL = ("https://video.twimg.com/ext_tw_video/1740776822759890944/"
             "pu/vid/avc1/720x1280/taU9vGXompuRCPip.mp4?tag=12")

LISTING = """<div class="block block-thumbs js-thumbs">
<div class="thumb" data-post-id="{pid}" style="position: absolute;">
    <div class="thumb__inner">
        <a class="thumb__link" href="https://www.twpornstars.com/p/{pid}">
            <img class="thumb__img" src="{img}:small" alt=""/>
        </a>
    </div>
</div>
<div class="thumb" data-isvideo="1" data-post-id="{vid}">
    <div class="thumb__inner">
        <a class="thumb__link" href="https://www.twpornstars.com/p/{vid}">
            <img class="thumb__img" src="{thumb}:small" alt=""/>
            <div class="thumb__video_icon"></div>
        </a>
    </div>
</div>
</div>
""".format(pid=POST_ID, vid=VIDEO_ID, img=IMAGE_SRC, thumb=VIDEO_THUMB)

POST_IMAGE = """<span class="post post-page">
    <h1><div>Post by</div>
        <div><a href="https://www.twpornstars.com/OhMandy56">Mandy</a></div>
    </h1>
</span>
<div class="thumb thumb-post">
    <a title="3 pic." href="#" class="thumb__link js-next-link">
        <img class="thumb__img" src="{0}:large" alt=""/>
    </a>
</div>
""".format(IMAGE_SRC)

POST_VIDEO = """<div class="video video-sized">
    <video class="video-js" id="video_tag" controls>
        <source src="{0}" type="video/mp4"/>
    </video>
</div>
""".format(VIDEO_URL)


class TestTwpornstarsExtractor(unittest.TestCase):

    def test_media_url(self):
        media_url = twpornstars.TwpornstarsExtractor._media_url
        self.assertEqual(
            media_url(IMAGE_SRC + ":small"),
            "https://pbs.twimg.com/media/HYGMTooWAAA5m2z.jpg:orig")
        self.assertEqual(
            media_url("https://pbs.twimg.com/media/ABC.jpg:large"),
            "https://pbs.twimg.com/media/ABC.jpg:orig")
        self.assertEqual(
            media_url("https://pbs.twimg.com/media/ABC.jpg"),
            "https://pbs.twimg.com/media/ABC.jpg")

    def test_thumbs(self):
        items = list(twpornstars.TwpornstarsExtractor._thumbs(LISTING))
        self.assertEqual(len(items), 2)
        self.assertEqual(items[0], (POST_ID, False, IMAGE_SRC + ":small"))
        self.assertEqual(items[1], (VIDEO_ID, True, VIDEO_THUMB + ":small"))

    def test_post_media(self):
        post_media = twpornstars.TwpornstarsExtractor._post_media
        self.assertEqual(post_media(POST_IMAGE), IMAGE_URL)
        self.assertEqual(post_media(POST_VIDEO), VIDEO_URL)

    def test_user_items(self):
        extr = twpornstars.TwpornstarsUserExtractor.from_url(
            "https://www.twpornstars.com/ohmandy56")
        extr._html = lambda url: LISTING
        extr._video = lambda post_id: VIDEO_URL

        urls = [msg[1] for msg in extr.items() if msg[0] == Message.Url]
        self.assertEqual(urls, [IMAGE_URL, VIDEO_URL])

    def test_post_items(self):
        extr = twpornstars.TwpornstarsPostExtractor.from_url(
            "https://www.twpornstars.com/p/86413110")
        extr._html = lambda url: POST_IMAGE

        msgs = list(extr.items())
        self.assertEqual(msgs[-1][1], IMAGE_URL)
        self.assertEqual(msgs[-1][2]["profile"], "OhMandy56")
        self.assertEqual(msgs[-1][2]["id"], POST_ID)

    def test_patterns(self):
        user = twpornstars.TwpornstarsUserExtractor
        post = twpornstars.TwpornstarsPostExtractor

        self.assertIs(extractor.find(
            "https://www.twpornstars.com/ohmandy56").__class__, user)
        self.assertIs(extractor.find(
            "https://www.twpornstars.com/ohmandy56?page=3").__class__, user)
        self.assertIs(extractor.find(
            "https://www.twpornstars.com/p/86413110").__class__, post)

        for url in ("https://www.twpornstars.com/popular",
                    "https://www.twpornstars.com/hashtag/feet",
                    "https://www.twpornstars.com/ohmandy56/videos"):
            self.assertIsNone(extractor.find(url), url)


if __name__ == "__main__":
    unittest.main()
