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
    edges { node { ...ARTWORK } }
  }
}
"""

QUERY_USER_ARTWORKS = """\
query($id: ID!, $after: String) {
  artworks(authorId: $id, first: 50, after: $after) {
    pageInfo { hasNextPage endCursor }
    edges { node { ...ARTWORK } }
  }
}
"""

FRAGMENT_ARTWORK = """\
fragment ARTWORK on Artwork {
  id
  title
  createdAt
  media { id type width height urls { variant url } }
}
"""

QUERY_USER = """\
query($id: ID) {
  user(id: $id) { id username displayName }
}
"""

QUERY_USER_BY_NAME = """\
query($username: String!) {
  user(username: $username) { id username displayName }
}
"""

QUERY_ARTWORK = """\
query($id: ID!) {
  artwork(id: $id) {
    id
    title
    createdAt
    media { id type width height urls { variant url } }
    author { id username displayName }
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

    def _artworks(self, artwork_id, query=QUERY_ARTWORKS):
        """Iterate over artworks filtered by `artwork_id`"""
        query = query + "\n" + FRAGMENT_ARTWORK
        after = None
        while True:
            data = self._gql(query, {"id": artwork_id, "after": after})
            artworks = data["artworks"]
            yield from (edge["node"] for edge in artworks["edges"])
            page = artworks["pageInfo"]
            if not page["hasNextPage"]:
                return
            after = page["endCursor"]

    def _yield_artworks(self, artworks, data):
        """Yield Message.Url for a sequence of artwork objects"""
        for artwork in artworks:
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

        yield from self._yield_artworks(self._artworks(model_id), data)


class PixaiUserExtractor(PixaiExtractor):
    """Extractor for pixai user profiles"""
    subcategory = "user"
    directory_fmt = ("{category}", "users", "{user_id}")
    pattern = (BASE_PATTERN +
               r"(?:/@(?:user-(\d+)|([\w-]+))"
               r"|/user/(\d+))"
               r"(?:/(?:artworks|images|animation))?/?(?:$|[?#])")
    example = "https://pixai.art/@user-1925062240516973640"

    def items(self):
        user_id, name, uid2 = self.groups
        user_id = user_id or uid2

        if user_id:
            user = self._gql(QUERY_USER, {"id": user_id})["user"]
        else:
            user = self._gql(QUERY_USER_BY_NAME, {"username": name})["user"]
            user_id = user["id"]

        data = {
            "user_id"     : user_id,
            "username"    : user.get("displayName") or "",
            "user"        : user,
        }
        yield Message.Directory, "", data

        yield from self._yield_artworks(
            self._artworks(user_id, QUERY_USER_ARTWORKS), data)


class PixaiArtworkExtractor(PixaiExtractor):
    """Extractor for single pixai artworks"""
    subcategory = "artwork"
    directory_fmt = ("{category}", "users", "{user_id}")
    archive_fmt = "{artwork_id}"
    pattern = BASE_PATTERN + r"/artwork/(\d+)/?(?:$|[?#])"
    example = "https://pixai.art/artwork/1925162974649305010"

    def items(self):
        artwork_id = self.groups[0]

        artwork = self._gql(QUERY_ARTWORK, {"id": artwork_id})["artwork"]
        author = artwork.get("author") or {}
        data = {
            "user_id" : author.get("id") or "",
            "username": author.get("displayName") or "",
            "author"  : author,
        }
        yield Message.Directory, "", data
        yield from self._yield_artworks((artwork,), data)
