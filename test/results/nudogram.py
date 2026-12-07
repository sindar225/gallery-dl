# -*- coding: utf-8 -*-

# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License version 2 as
# published by the Free Software Foundation.

from gallery_dl.extractor import nudogram


__tests__ = (
{
    "#url"     : "https://nudogram.com/models/mandy-ohmandy/",
    "#class"   : nudogram.NudogramModelExtractor,
    "#range"   : "1-24",
    "#count"   : 24,

    "extension" : "jpg",
    "filename"  : str,
    "model"     : "mandy-ohmandy",
    "model_name": "Mandy Ohmandy / mandysophie / ohmandy.22",
    "num"       : range(1, 25),
},

{
    "#url"     : "https://nudogram.com/models/mandy-ohmandy/7/",
    "#class"   : nudogram.NudogramPhotoExtractor,
    "#results" : "https://nudogram.com/contents/m/a/mandy-ohmandy/1000/mandy-ohmandy_0007.jpg",

    "extension" : "jpg",
    "filename"  : "mandy-ohmandy_0007",
    "model"     : "mandy-ohmandy",
    "model_name": "Mandy Ohmandy / mandysophie / ohmandy.22",
    "num"       : 7,
},

)
