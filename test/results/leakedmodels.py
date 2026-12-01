# -*- coding: utf-8 -*-

# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License version 2 as
# published by the Free Software Foundation.

from gallery_dl.extractor import leakedmodels


__tests__ = (
{
    "#url"     : "https://rs.leakedmodels.com/rocksy-light/",
    "#class"   : leakedmodels.LeakedmodelsModelExtractor,
    "#range"   : "1-1529",
    "#count"   : 1529,

    "extension": "jpg",
    "model"    : "rocksy-light",
},

{
    "#url"     : "https://rs.leakedmodels.com/rocksy-light/page-2/",
    "#class"   : leakedmodels.LeakedmodelsModelExtractor,
    "#count"   : range(1, 1529),

    "extension": "jpg",
    "model"    : "rocksy-light",
},

)
