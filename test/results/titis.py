# -*- coding: utf-8 -*-

# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License version 2 as
# published by the Free Software Foundation.

from gallery_dl.extractor import titis


__tests__ = (
{
    "#url"     : "https://titis.org/23355-anna-ioannova-nude.html",
    "#category": ("", "titis", "post"),
    "#class"   : titis.TitisPostExtractor,
    "#pattern" : r"https://titis\.org/uploads/posts/2022-05/"
                 r"[^/]+\.(?:jpg|png)",
    "#count"   : 71,

    "post_id"  : 23355,
    "slug"     : "anna-ioannova-nude",
},

)
