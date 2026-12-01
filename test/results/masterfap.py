# -*- coding: utf-8 -*-

# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License version 2 as
# published by the Free Software Foundation.

from gallery_dl.extractor import masterfap


__tests__ = (
{
    "#url"     : "https://www.masterfap.net/profile/dasha-doshik/",
    "#class"   : masterfap.MasterfapProfileExtractor,
    "#range"   : "1-241",
    "#count"   : 241,

    "extension": "webp",
    "filename" : str,
    "profile"  : "dasha-doshik",
    "num"      : range(1, 241),
},

{
    "#url"     : "https://www.masterfap.net/profile/dasha-doshik/?page=2",
    "#class"   : masterfap.MasterfapProfileExtractor,
    "#count"   : range(1, 241),

    "extension": "webp",
    "profile"  : "dasha-doshik",
},

{
    "#url"     : "https://www.masterfap.net/profile/dasha-doshik/photos/qrac3HeUOC/dasha-doshik.webp",
    "#class"   : masterfap.MasterfapPhotoExtractor,
    "#results" : "https://www.masterfap.net/profile/dasha-doshik/photos/qrac3HeUOC/dasha-doshik.webp",

    "extension": "webp",
    "filename" : "dasha-doshik",
    "profile"  : "dasha-doshik",
    "id"       : "qrac3HeUOC",
    "num"      : 1,
},

)
