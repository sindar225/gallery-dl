# -*- coding: utf-8 -*-

# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License version 2 as
# published by the Free Software Foundation.

"""Extractors for https://leakgallery.com"""

from .common import Extractor, Message
from .. import text

BASE_PATTERN = r"(?:https?://)?(?:www\.)?leakgallery\.com"

LOCALES = (
    "en", "fr", "es", "de", "it", "ru", "zh",
    "ja", "pt", "nl", "hi", "th",
)
LANG_PATTERN = r"(?:(?:" + "|".join(LOCALES) + r")/)?"
RESERVED = (
    "2257", "about-leakgallery", "add-media", "affiliate", "comments",
    "contact", "creator-program", "creator-terms", "daily-search-ranking",
    "discover", "discussions", "dmca", "earn", "edit-profile", "faq", "feed",
    "forgot-password", "giveaway", "legal-notice", "licensing", "login",
    "manager", "most-liked", "most-searched", "new-models", "notifications",
    "partner-stats", "preferences", "premium", "privacy-policy", "profile",
    "random", "register", "reset-password", "search", "search-advanced",
    "subscriptions", "tag", "tags", "terms", "tiktok",
    "top-subscribed-models",
    "trending-medias", "trending-profiles", "trust-and-safety",
    "upload-rules", "user-posts", "verify-age", "verify-email", "welcome",
    "welcome-to-leakgallery", "what-is-leakgallery",
) + LOCALES
NOT_CREATOR = r"(?!(?:" + "|".join(RESERVED) + r")(?:/|$))"


class LeakgalleryExtractor(Extractor):
    category = "leakgallery"
    root = "https://leakgallery.com"
    api_root = "https://api.leakgallery.com"
    directory_fmt = ("{category}", "{creator}")
    filename_fmt = "{id}_{filename}.{extension}"
    archive_fmt = "{creator}_{id}"

    def _init(self):
        self._app_token = None

    def _token(self, url=None):
        """Return the API's 'X-App-Token' from a page's server state

        Every page ships the token in its '<script id="ng-state">' JSON;
        the API answers '403 MISSING_APP_TOKEN' without it.
        """
        if self._app_token:
            return self._app_token
        page = self.request(url or f"{self.root}/").text
        token = text.extr(page, '"APP_TOKEN":"', '"')
        if not token or token.endswith("..."):
            raise self.exc.AbortExtraction(
                "No app token on the page - layout changed or request blocked")
        self._app_token = token
        return token

    def _query(self, url, params=None):
        token = {"X-App-Token": self._token()}
        try:
            return self.request_json(url, params=params, headers=token)
        except self.exc.HttpError as exc:
            if exc.status not in (401, 403):
                raise
            self.log.debug("app token refused (%s), minting a new one",
                           exc.status)
            self._app_token = None
            return self.request_json(url, params=params,
                                     headers={"X-App-Token": self._token()})

    def _yield_media_items(self, medias, creator=None):
        seen = set()
        for media in medias:
            path = media["file_path"]
            if path in seen:
                continue
            seen.add(path)

            if creator is None:
                try:
                    media["creator"] = \
                        media["profile"]["username"] or "unknown"
                except Exception:
                    media["creator"] = "unknown"
            else:
                media["creator"] = creator

            media["url"] = url = "https://cdn.leakgallery.com/" + path
            text.nameext_from_url(url, media)
            yield Message.Directory, "", media
            yield Message.Url, url, media

    def _pagination(self, type, base, params=None, creator=None, pnum=1):
        while True:
            try:
                data = self._query(base + str(pnum), params)

                if not data:
                    return
                if "medias" in data:
                    data = data["medias"]
                    if not data or not isinstance(data, list):
                        return

                yield from self._yield_media_items(data, creator)
                pnum += 1
            except self.exc.HttpError as exc:
                if exc.status == 404:
                    if pnum == 1:
                        raise self.exc.NotFoundError(type) from exc
                    return
                message = f"{exc.status} {exc.response.reason} for " \
                          f"'{exc.response.url}'"
                if exc.status in (401, 403, 405) and pnum == 1:
                    raise self.exc.AbortExtraction(
                        message + " - the API refuses this client; export "
                        "cookies from a browser or change your IP") from exc
                self.log.error("Failed to retrieve %s page %s: %s",
                               type, pnum, message)
                return
            except Exception as exc:
                self.log.error("Failed to retrieve %s page %s: %s",
                               type, pnum, exc)
                return


class LeakgalleryUserExtractor(LeakgalleryExtractor):
    """Extractor for profile posts on leakgallery.com"""
    subcategory = "user"
    pattern = (
        BASE_PATTERN + "/" + LANG_PATTERN + NOT_CREATOR +
        r"([^/?#]+)"
        r"(?:/(Photos|Videos|All))?"
        r"(?:/(MostRecent|MostViewed|MostLiked))?/?$"
    )
    example = "https://leakgallery.com/creator"

    def items(self):
        creator, mtype, msort = self.groups
        self._token(f"{self.root}/{creator}")
        base = f"{self.api_root}/profile/{creator}/"
        params = {"type": mtype or "All", "sort": msort or "MostRecent",
                  "tag": 0}
        return self._pagination(creator, base, params, creator)


class LeakgalleryTrendingExtractor(LeakgalleryExtractor):
    """Extractor for trending posts on leakgallery.com"""
    subcategory = "trending"
    pattern = BASE_PATTERN + "/" + LANG_PATTERN + \
        r"trending-medias(?:/([\w-]+))?"
    example = "https://leakgallery.com/trending-medias/Week"

    def items(self):
        period = self.groups[0] or "Last-Hour"
        base = f"{self.api_root}/popular/media/{period}/"
        return self._pagination("trending", base)


class LeakgalleryMostlikedExtractor(LeakgalleryExtractor):
    """Extractor for most liked posts on leakgallery.com"""
    subcategory = "mostliked"
    pattern = BASE_PATTERN + "/" + LANG_PATTERN + r"most-liked"
    example = "https://leakgallery.com/most-liked"

    def items(self):
        base = f"{self.api_root}/most-liked/"
        return self._pagination("most-liked", base)


class LeakgalleryPostExtractor(LeakgalleryExtractor):
    """Extractor for individual posts on leakgallery.com"""
    subcategory = "post"
    pattern = BASE_PATTERN + "/" + LANG_PATTERN + NOT_CREATOR + \
        r"([^/?#]+)/(\d+)"
    example = "https://leakgallery.com/CREATOR/12345"

    def items(self):
        creator, post_id = self.groups
        url = f"https://leakgallery.com/{creator}/{post_id}"

        try:
            page = self.request(url).text
            video_urls = text.re(
                r"https://cdn\.leakgallery\.com/content[^/?#]*/"
                r"(?:compressed_)?watermark_[^\"]+\."
                r"(?:mp4|mov|m4a|webm)"
            ).findall(page)
            image_urls = text.re(
                r"https://cdn\.leakgallery\.com/content[^/?#]*/"
                r"watermark_[^\"]+\.(?:jpe?g|png)"
            ).findall(page)

            seen = set()
            for url in video_urls + image_urls:
                if url in seen:
                    continue
                seen.add(url)
                data = {
                    "id": post_id,
                    "creator": creator,
                    "url": url,
                }
                text.nameext_from_url(url, data)
                yield Message.Directory, "", data
                yield Message.Url, url, data
        except Exception as exc:
            self.log.error("Failed to extract post page %s/%s: %s",
                           creator, post_id, exc)
