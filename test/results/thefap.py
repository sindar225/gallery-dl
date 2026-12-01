# -*- coding: utf-8 -*-

# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License version 2 as
# published by the Free Software Foundation.

from gallery_dl.extractor import thefap


__tests__ = (
{
    "#url"     : "https://thefap.net/tatted-mamma-979518/twpornstars/i1",
    "#class"   : thefap.ThefapPostExtractor,
    "#results" : "https://pbs.twimg.com/media/GFmqJn2a8AAAtKu.jpg:orig",

    "extension" : "jpg:orig",
    "filename"  : "GFmqJn2a8AAAtKu",
    "kind"      : "twpornstars",
    "model"     : "tatted-mamma",
    "model_id"  : 979518,
    "model_name": "tatted_mamma",
    "num"       : 1,
    "post_id"   : 1,
},

{
    "#url"     : "https://thefap.net/zoey.curly-374261/",
    "#class"   : thefap.ThefapModelExtractor,
    "#range"   : "1-53",
    "#count"   : 53,

    "extension" : {"jpeg", "jpg"},
    "filename"  : str,
    "model"     : "zoey.curly",
    "model_id"  : 374261,
    "model_name": "Zoey Curly",
    "num"       : range(1, 53),
},

{
    "#url"     : "https://thefap.net/analovesbananaas-979268/",
    "#class"   : thefap.ThefapModelExtractor,
    "#results" : (
        "https://i0.wp.com/i.redd.it/aqilnkbgi8dg1.jpg",
    ),

    "extension" : "jpg",
    "filename"  : str,
    "model"     : "analovesbananaas",
    "model_id"  : 979268,
    "model_name": "analovesbananaas",
    "num"       : 1,
},

)
