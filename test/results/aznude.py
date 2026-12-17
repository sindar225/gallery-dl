# -*- coding: utf-8 -*-

# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License version 2 as
# published by the Free Software Foundation.

from gallery_dl.extractor import aznude


__tests__ = (
{
    "#url"     : "https://www.aznude.com/view/story/g/gerihalliwellnudeandsexycollection.html",
    "#category": ("", "aznude", "story"),
    "#class"   : aznude.AznudeStoryExtractor,
    "#pattern" : r"https://user-uploads\.aznude\.com/data/azncdn/"
                 r"gerihalliwell/[^/]+/[^/]+\.jpg",
    "#count"   : 149,

    "slug"     : "gerihalliwellnudeandsexycollection",
},

{
    "#url"     : "https://www.aznude.com/view/celeb/g/gerihalliwell.html",
    "#category": ("", "aznude", "celeb"),
    "#class"   : aznude.AznudeCelebExtractor,
    "#pattern" : r"https://(?:user-uploads|cdn[12])\.aznude\.com/",
    "#count"   : 16,

    "slug"     : "gerihalliwell",
},

)
