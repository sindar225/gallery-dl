# -*- coding: utf-8 -*-

# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License version 2 as
# published by the Free Software Foundation.

from gallery_dl.extractor import pixai


__tests__ = (
{
    "#url"     : "https://pixai.art/model/1965012474638663205",
    "#category": ("", "pixai", "model"),
    "#class"   : pixai.PixaiModelExtractor,
    "#pattern" : r"https://images-ng\.pixai\.art/[a-z]+/orig/[^/]+$",
    "#count"   : 106,

    "model_id" : "1965012474638663205",
    "title"    : "Diana (Pragmata)",
},

{
    "#url"     : "https://pixai.art/@user-1925062240516973640",
    "#category": ("", "pixai", "user"),
    "#class"   : pixai.PixaiUserExtractor,
    "#pattern" : r"https://images-ng\.pixai\.art/[a-z]+/orig/[^/]+$",
    "#count"   : 301,

    "user_id"  : "1925062240516973640",
    "username" : "Marvelous Iggy",
},
{
    "#url"     : "https://pixai.art/artwork/1925162974649305010",
    "#category": ("", "pixai", "artwork"),
    "#class"   : pixai.PixaiArtworkExtractor,
    "#pattern" : r"https://images-ng\.pixai\.art/[a-z]+/orig/[^/]+$",
    "#count"   : 1,

    "artwork_id": "1925162974649305010",
    "user_id"   : "1925062240516973640",
},
{
    "#url"     : "https://pixai.art/@weirdwomenlover",
    "#category": ("", "pixai", "user"),
    "#class"   : pixai.PixaiUserExtractor,
    "#pattern" : r"https://images-ng\.pixai\.art/[a-z]+/orig/[^/]+$",
    "#count"   : 733,

    "user_id"  : "1919417215276513199",
    "username" : "Fuck",
},
)
