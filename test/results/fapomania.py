# -*- coding: utf-8 -*-

# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License version 2 as
# published by the Free Software Foundation.

from gallery_dl.extractor import fapomania


__tests__ = (
{
    "#url"    : "https://fapomania.com/natalia-olednik/",
    "#class"  : fapomania.FapomaniaModelExtractor,
    "#pattern": r"https://fapomania\.com/content2/n/a/natalia-olednik/1000/"
                r"natalia-olednik_\d{4}\.jpg",
    "#count"  : 12,

    "extension": "jpg",
    "filename" : r"re:natalia-olednik_\d{4}",
    "profile"  : "natalia-olednik",
    "num"      : range(1, 14),
},

{
    "#url"    : "https://ru.fapomania.com/natalia-olednik/",
    "#class"  : fapomania.FapomaniaModelExtractor,
    "#count"  : 12,
},

{
    "#url"    : "https://fapomania.com/natalia-olednik/5/",
    "#class"  : fapomania.FapomaniaPhotoExtractor,
    "#results": ("https://fapomania.com/content2/n/a/natalia-olednik/1000/"
                 "natalia-olednik_0005.jpg"),

    "extension": "jpg",
    "filename" : "natalia-olednik_0005",
    "profile"  : "natalia-olednik",
    "id"       : 5,
    "num"      : 5,
},

)
