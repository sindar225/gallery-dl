# -*- coding: utf-8 -*-

# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License version 2 as
# published by the Free Software Foundation.

from gallery_dl.extractor import ladys


__tests__ = (
{
    "#url"     : "https://ladys.one/xxx/u-anna-ioannova",
    "#category": ("", "ladys", "model"),
    "#class"   : ladys.LadysModelExtractor,
    "#pattern" : r"https://ladys\.one/xxx/a-",
    "#auth"    : True,
    "#count"   : 1,

    "model"    : "anna-ioannova",
},

{
    "#url"     : "https://ladys.one/xxx/a-anna-ioannova-onlyfans",
    "#category": ("", "ladys", "post"),
    "#class"   : ladys.LadysPostExtractor,
    "#pattern" : r"https://xxx-photos\.ladys\.one/",
    "#auth"    : True,

    "slug"     : "anna-ioannova-onlyfans",
},

)
