# -*- coding: utf-8 -*-

# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License version 2 as
# published by the Free Software Foundation.

from gallery_dl.extractor import boombo


__tests__ = (
{
    "#url"     : "https://boombo.biz/en/naked-girls/45061-anna-ioannova-nude.html",
    "#category": ("", "boombo", "post"),
    "#class"   : boombo.BoomboPostExtractor,
    "#pattern" : r"https://boombo\.biz/en/uploads/posts/2022-09/"
                 r"[^/]+\.jpg",
    "#count"   : 42,

    "post_id"  : 45061,
    "slug"     : "anna-ioannova-nude",
    "title"    : "Anna Ioannova nude",
},

)
