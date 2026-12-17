# -*- coding: utf-8 -*-

# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License version 2 as
# published by the Free Software Foundation.

"""Extractors for https://pixai.art/"""

from .common import Extractor, Message
from .. import util

BASE_PATTERN = r"(?:https?://)?(?:www\.)?pixai\.art"

API_URL = "https://api.pixai.art/v1/graphql"

QUERY_MODEL = """\
query($id: ID!) {
  generationModel(id: $id) {
    id
    title
    media { id type width height urls { variant url } }
  }
}
"""

QUERY_ARTWORKS = """\
query($id: ID!, $after: String) {
  artworks(loraId: $id, first: 50, after: $after) {
    pageInfo { hasNextPage endCursor }
    edges {
      node {
        id
        title
        createdAt
        media { id type width height urls { variant url } }
      }
    }
  }
}
"""


class PixaiExtractor(Extractor):
    """Base class for pixai extractors"""
    category = "pixai"
    root = "https://pixai.art"
    directory_fmt = ("{category}", "{model_id}")
    filename_fmt = "{artwork_id}.{extension}"
    archive_fmt = "{artwork_id}"

    def _init(self):
        self.headers = {
            "Accept"     : "*/*",
            "Content-Type": "application/json",
            "Origin"     : self.root,
            "Referer"    : self.root + "/",
        }

    def _gql(self, query, variables):
        data = self.request(
            API_URL, method="POST", json={
                "query": query, "variables": variables}).text
        return util.json_loads(data)["data"]

    @staticmethod
    def _media(media):
        """Return the best available URL and a file extension"""
        urls = {u["variant"]: u["url"] for u in media.get("urls") or ()}
        url = urls.get("PUBLIC") or urls.get("THUMBNAIL")
        if not url:
            return None, ""
        if "/gi/" in url:
            ext = "webp"
        elif "/images/" in url:
            ext = "png"
        else:
            ext = ""
        return url, ext

    def _artworks(self, model_id):
        """Iterate over every artwork referencing `model_id`"""
        after = None
        while True:
            data = self._gql(QUERY_ARTWORKS, {"id": model_id, "after": after})
            artworks = data["artworks"]
            yield from (edge["node"] for edge in artworks["edges"])
            page = artworks["pageInfo"]
            if not page["hasNextPage"]:
                return
            after = page["endCursor"]


class PixaiModelExtractor(PixaiExtractor):
    """Extractor for pixai model pages"""
    subcategory = "model"
    pattern = BASE_PATTERN + r"/model/(\d+)(?:/[^/?#]+)?/?(?:$|[?#])"
    example = "https://pixai.art/model/1965012474638663205"

    def items(self):
        model_id = self.groups[0]

        model = self._gql(QUERY_MODEL, {"id": model_id})["generationModel"]

        data = {
            "model_id": model_id,
            "title"   : model.get("title") or "",
            "model"   : model,
        }
        yield Message.Directory, "", data

        media = model.get("media") or {}
        url, ext = self._media(media)
        if url:
            data["artwork_id"] = media.get("id")
            data["media_id"] = media.get("id")
            data["extension"] = ext
            yield Message.Url, url, data.copy()

        for artwork in self._artworks(model_id):
            media = artwork.get("media")
            if not media:
                continue
            url, ext = self._media(media)
            if not url:
                continue
            data["artwork_id"] = artwork["id"]
            data["artwork_title"] = artwork.get("title") or ""
            data["media_id"] = media["id"]
            data["extension"] = ext
            data["artwork_date"] = self.parse_datetime_iso(
                artwork["createdAt"])
            yield Message.Url, url, data.copy()
