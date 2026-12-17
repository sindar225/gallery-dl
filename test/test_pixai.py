# -*- coding: utf-8 -*-

# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License version 2 as
# published by the Free Software Foundation.

from unittest import TestCase

from gallery_dl import extractor
from gallery_dl.extractor import pixai
from gallery_dl.extractor.common import Message

MODEL_URL = "https://pixai.art/model/1965012474638663205"


def media(mid, uuid, prefix="gi"):
    base = f"https://images-ng.pixai.art/{prefix}"
    return {
        "id": mid,
        "type": "IMAGE",
        "width": 768,
        "height": 1280,
        "urls": [
            {"variant": "PUBLIC",
             "url": f"{base}/orig/{uuid}"},
            {"variant": "THUMBNAIL",
             "url": f"{base}/thumb/{uuid}"},
            {"variant": "STILL_THUMBNAIL",
             "url": f"{base}/stillThumb/{uuid}"},
        ],
    }


ARTWORK_1 = {
    "id": "2007833597846415344",
    "title": "first",
    "createdAt": "2026-05-04T00:24:10.696Z",
    "media": media("717478080433911222", "aaaa"),
}
ARTWORK_2 = {
    "id": "2008194183747548591",
    "title": "second",
    "createdAt": "2026-05-05T00:17:01.004Z",
    "media": media("717478080555824572", "bbbb"),
}
MODEL = {
    "id": "1965012474638663205",
    "title": "Diana (Pragmata)",
    "media": media("674713073685520500", "cover", prefix="images"),
}


class FakePixaiModelExtractor(pixai.PixaiModelExtractor):
    def __init__(self):
        pass

    def _gql(self, query, variables):
        if query == pixai.QUERY_MODEL:
            return {"generationModel": MODEL}
        if variables["after"] is None:
            return {"artworks": {
                "pageInfo": {"hasNextPage": True, "endCursor": "c1"},
                "edges": [{"node": ARTWORK_1}],
            }}
        return {"artworks": {
            "pageInfo": {"hasNextPage": False, "endCursor": None},
            "edges": [{"node": ARTWORK_2}],
        }}


class FakePixaiUserExtractor(pixai.PixaiUserExtractor):
    def __init__(self):
        pass

    def _gql(self, query, variables):
        if query == pixai.QUERY_USER:
            return {"user": {"id": "1925062240516973640",
                             "username": "user-1925062240516973640",
                             "displayName": "Marvelous Iggy"}}
        if query == pixai.QUERY_USER_BY_NAME:
            return {"user": {"id": "1925062240516973640",
                             "username": "user-1925062240516973640",
                             "displayName": "Marvelous Iggy"}}
        return {"artworks": {
            "pageInfo": {"hasNextPage": False, "endCursor": None},
            "edges": [{"node": ARTWORK_1}],
        }}


class TestPixaiExtractor(TestCase):

    def test_media(self):
        m = media("1", "u")
        self.assertEqual(pixai.PixaiExtractor._media(m),
                         ("https://images-ng.pixai.art/gi/orig/u", "webp"))
        m = media("1", "u", prefix="images")
        self.assertEqual(pixai.PixaiExtractor._media(m),
                         ("https://images-ng.pixai.art/images/orig/u", "png"))
        self.assertEqual(pixai.PixaiExtractor._media({"urls": []}),
                         (None, ""))

    def test_model_items(self):
        extr = FakePixaiModelExtractor()
        extr.groups = ("1965012474638663205",)
        extr.parse_datetime_iso = lambda s: s
        msgs = list(extr.items())

        self.assertEqual(msgs[0][0], Message.Directory)
        self.assertEqual(msgs[0][2]["model_id"], "1965012474638663205")
        self.assertEqual(msgs[0][2]["title"], "Diana (Pragmata)")

        urls = [m for m in msgs if m[0] == Message.Url]
        self.assertEqual(len(urls), 3)
        self.assertEqual(
            urls[0][1],
            "https://images-ng.pixai.art/images/orig/cover")
        self.assertEqual(
            urls[1][1], "https://images-ng.pixai.art/gi/orig/aaaa")
        self.assertEqual(
            urls[2][1], "https://images-ng.pixai.art/gi/orig/bbbb")
        self.assertEqual(urls[1][2]["artwork_id"], "2007833597846415344")
        self.assertEqual(urls[1][2]["media_id"], "717478080433911222")
        self.assertEqual(urls[1][2]["extension"], "webp")
        self.assertEqual(urls[0][2]["extension"], "png")
        self.assertEqual(urls[2][2]["artwork_title"], "second")

    def test_user_items(self):
        extr = FakePixaiUserExtractor()
        extr.groups = ("1925062240516973640", None, None)
        extr.parse_datetime_iso = lambda s: s
        msgs = list(extr.items())

        self.assertEqual(msgs[0][0], Message.Directory)
        self.assertEqual(msgs[0][2]["user_id"], "1925062240516973640")
        self.assertEqual(msgs[0][2]["username"], "Marvelous Iggy")

        urls = [m for m in msgs if m[0] == Message.Url]
        self.assertEqual(len(urls), 1)
        self.assertEqual(
            urls[0][1], "https://images-ng.pixai.art/gi/orig/aaaa")
        self.assertEqual(urls[0][2]["artwork_id"], "2007833597846415344")
        self.assertEqual(urls[0][2]["user_id"], "1925062240516973640")

    def test_user_items_by_name(self):
        extr = FakePixaiUserExtractor()
        extr.groups = (None, "weirdwomenlover", None)
        extr.parse_datetime_iso = lambda s: s
        msgs = list(extr.items())

        self.assertEqual(msgs[0][0], Message.Directory)
        self.assertEqual(msgs[0][2]["user_id"], "1925062240516973640")
        self.assertEqual(len([m for m in msgs if m[0] == Message.Url]), 1)

    def test_patterns(self):
        tests = [
            (MODEL_URL, pixai.PixaiModelExtractor),
            ("https://pixai.art/model/1965012474638663205/",
             pixai.PixaiModelExtractor),
            ("https://pixai.art/model/1965012474638663205/12345",
             pixai.PixaiModelExtractor),
            ("https://pixai.art/artwork/123",
             pixai.PixaiArtworkExtractor),
            ("https://pixai.art/@user-1925062240516973640",
             pixai.PixaiUserExtractor),
            ("https://pixai.art/@user-1925062240516973640/artworks",
             pixai.PixaiUserExtractor),
            ("https://pixai.art/user/1925062240516973640",
             pixai.PixaiUserExtractor),
            ("https://pixai.art/@weirdwomenlover",
             pixai.PixaiUserExtractor),
            ("https://pixai.art/@weirdwomenlover/artworks",
             pixai.PixaiUserExtractor),
            ("https://pixai.art/", None),
        ]
        for url, cls in tests:
            extr = extractor.find(url)
            if cls is None:
                self.assertIsNone(extr, url)
            else:
                self.assertIsInstance(extr, cls, url)
