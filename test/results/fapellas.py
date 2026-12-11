# -*- coding: utf-8 -*-

# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License version 2 as
# published by the Free Software Foundation.

from gallery_dl.extractor import fapellas


__tests__ = (
{
    "#url"     : "https://fapellas.com/yoo-seorin/1/",
    "#category": ("", "fapellas", "post"),
    "#class"   : fapellas.FapellasPostExtractor,
    "#pattern" : r"https://fapellas\.com/data/y/o/yoo-seorin/1000/"
                 r"yoo-seorin_0001\.jpg",
    "#count"   : 1,

    "model"    : "yoo-seorin",
    "id"       : 1,
    "type"     : "photo",
    "extension": "jpg",
},

{
    "#url"     : "https://fapellas.com/maxy-may/35/",
    "#category": ("", "fapellas", "post"),
    "#class"   : fapellas.FapellasPostExtractor,
    "#pattern" : r"https://fapellas\.com/data/m/a/maxy-may/1000/"
                 r"maxy-may_0035\.mp4",
    "#count"   : 1,

    "model"    : "maxy-may",
    "id"       : 35,
    "type"     : "video",
    "extension": "mp4",
    "thumbnail": "https://fapellas.com/data/m/a/maxy-may/1000/"
                 "maxy-may_0035.jpg",
},

{
    "#url"     : "https://fapellas.com/yoo-seorin/",
    "#category": ("", "fapellas", "model"),
    "#class"   : fapellas.FapellasModelExtractor,
    "#pattern" : r"https://fapellas\.com/yoo-seorin/\d+/$",
    "#range"   : "1-6",
    "#count"   : 6,
},

{
    "#url"     : "https://fapellas.com/maxy-may/",
    "#category": ("", "fapellas", "model"),
    "#class"   : fapellas.FapellasModelExtractor,
    "#pattern" : r"https://fapellas\.com/maxy-may/\d+/$",
    "#range"   : "1-35",
    "#count"   : 35,
},

)
