# -*- coding: utf-8 -*-

# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License version 2 as
# published by the Free Software Foundation.

from gallery_dl.extractor import twpornstars


__tests__ = (
{
    "#url"     : "https://www.twpornstars.com/ohmandy56",
    "#class"   : twpornstars.TwpornstarsUserExtractor,
    "#auth"    : True,
    "#range"   : "1-2",
    "#count"   : 2,

    "category"    : "twpornstars",
    "filename"    : str,
    "profile"     : "ohmandy56",
    "profile_name": "Mandy",
    "num"         : range(1, 2),
},

{
    "#url"     : "https://www.twpornstars.com/p/86413110",
    "#class"   : twpornstars.TwpornstarsPostExtractor,
    "#auth"    : True,
    "#results" : "https://pbs.twimg.com/media/HYGMTooWAAA5m2z.jpg:orig",

    "extension": "jpg:orig",
    "filename" : "OhMandy56_86413110",
    "id"       : "86413110",
    "num"      : 1,
    "profile"  : "OhMandy56",
},

)
