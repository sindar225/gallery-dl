# -*- coding: utf-8 -*-

# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License version 2 as
# published by the Free Software Foundation.

from gallery_dl.extractor import thefappeningblog


__tests__ = (
{
    "#url"     : "https://thefappeningblog.com/gallery/nancey-miriama-kunkelova/",
    "#category": ("", "thefappeningblog", "gallery"),
    "#class"   : thefappeningblog.ThefappeningblogGalleryExtractor,
    "#pattern" : r"https://thefappeningblog\.com/data/n/a/"
                 r"nancey-miriama-kunkelova/1000/"
                 r"nancey-miriama-kunkelova_\d{4}\.jpg",
    "#count"   : 29,

    "model"    : "nancey-miriama-kunkelova",
},

{
    "#url"     : "https://ru.thefappeningblog.com/gallery/nancey-miriama-kunkelova/",
    "#category": ("", "thefappeningblog", "gallery"),
    "#class"   : thefappeningblog.ThefappeningblogGalleryExtractor,
    "#count"   : 29,

    "model"    : "nancey-miriama-kunkelova",
},

{
    "#url"     : "https://thefappeningblog.com/gallery/nancey-miriama-kunkelova/5/",
    "#category": ("", "thefappeningblog", "gallery"),
    "#class"   : thefappeningblog.ThefappeningblogGalleryExtractor,
    "#range"   : "1-5",
    "#count"   : 5,

    "model"    : "nancey-miriama-kunkelova",
},

{
    "#url"     : "https://thefappeningblog.com/kaya-scodelario-sexy-9-photos/",
    "#category": ("", "thefappeningblog", "post"),
    "#class"   : thefappeningblog.ThefappeningblogPostExtractor,
    "#pattern" : r"https://thefappeningblog\.com/wp-content/uploads/"
                 r"\d{4}/\d{2}/kaya-scodelario-[\w.-]+\.jpg",
    "#count"   : 9,

    "model"    : "kaya-scodelario-sexy-9-photos",
},

)
