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

)
