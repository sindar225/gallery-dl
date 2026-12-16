# -*- coding: utf-8 -*-

# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License version 2 as
# published by the Free Software Foundation.

from gallery_dl.extractor import aznudefeet


__tests__ = (
{
    "#url"     : "https://www.aznudefeet.com/view/celeb/s/46129/shannahbarrett.html",
    "#category": ("", "aznudefeet", "celeb"),
    "#class"   : aznudefeet.AznudefeetCelebExtractor,
    "#pattern" : r"https://cdn\.aznudefeet\.com/celeb_pictures/46129/"
                 r"[\da-f-]+\.jpg",
    "#count"   : 285,

    "celeb"    : "shannahbarrett",
    "celeb_id" : 46129,
},

{
    "#url"     : "https://www.aznudefeet.com/view/celeb/s/49437/sepathamerkerson.html",
    "#category": ("", "aznudefeet", "celeb"),
    "#class"   : aznudefeet.AznudefeetCelebExtractor,
    "#count"   : 52,

    "celeb"    : "sepathamerkerson",
    "celeb_id" : 49437,
},

)
