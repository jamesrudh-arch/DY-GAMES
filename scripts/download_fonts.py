#!/usr/bin/env python3
"""Download OFL fonts from Google Fonts gstatic CDN with OFL licence notices.
Per LEVERAGE Bible V1.1 Section 22."""
import urllib.request
import os
from pathlib import Path

FONT_DIR = Path("/home/z/my-project/leverage/assets/fonts")
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"

# (family_css_name, display_name, weights, output_subdir)
FAMILIES = [
    ("Barlow+Condensed", "Barlow Condensed", [200, 400, 600, 700, 800, 900], "barlow_condensed"),
    ("IBM+Plex+Sans", "IBM Plex Sans", [300, 400, 500, 600, 700], "ibm_plex_sans"),
    ("IBM+Plex+Mono", "IBM Plex Mono", [400, 500, 600, 700], "ibm_plex_mono"),
    ("Atkinson+Hyperlegible", "Atkinson Hyperlegible", [400, 700], "atkinson_hyperlegible"),
]

WEIGHT_LABELS = {
    200: "ExtraLight", 300: "Light", 400: "Regular",
    500: "Medium", 600: "SemiBold", 700: "Bold",
    800: "ExtraBold", 900: "Black",
}


def get_css(family_css, weights):
    url = f"https://fonts.googleapis.com/css2?family={family_css}:wght@{';'.join(str(w) for w in weights)}&display=swap"
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8")


def parse_ttf_urls(css):
    """Extract (weight, url) pairs from CSS."""
    urls = {}
    for block in css.split("@font-face"):
        if "truetype" not in block:
            continue
        wline = [l for l in block.split("\n") if "font-weight:" in l]
        uline = [l for l in block.split("\n") if "url(" in l]
        if not wline or not uline:
            continue
        w = int(wline[0].split(":")[1].split(";")[0].strip())
        u = uline[0].split("url(")[1].split(")")[0].strip()
        urls[w] = u
    return urls


def download(url, path):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        data = r.read()
    path.write_bytes(data)
    return len(data)


# OFL licence text (standard SIL Open Font License 1.1)
OFL_TEXT = """SIL OPEN FONT LICENSE Version 1.1 - 26 February 2007
================================================================

This font software is licensed under the SIL Open Font License, Version 1.1.
Full text: https://openfontlicense.org

This license is copied below, and is also available with a FAQ at:
https://scripts.sil.org/OFL

-----------------------------------------------------------
SIL OPEN FONT LICENSE Version 1.1 - 26 February 2007
-----------------------------------------------------------

PREAMBLE
The goals of the Open Font License (OFL) are to stimulate worldwide
development of collaborative font projects, to support the font creation
efforts of academic and linguistic communities, and to provide a free and
open framework in which fonts may be shared and improved in partnership
with others.

The OFL allows the licensed fonts to be used, studied, modified and
redistributed freely as long as they are not sold by themselves. The
fonts, including any derivative works, can be bundled, embedded,
redistributed and/or sold with any software provided that any reserved
names are not used by derivative works. The fonts and derivatives,
however, cannot be released under any other type of license. The
requirement for fonts to remain under this license does not apply
to any document created using the fonts or their derivatives.

DEFINITIONS
"Font Software" refers to the set of files released by the Copyright
Holder(s) under this license and clearly marked as such.

"Original Version" refers to the collection of Font Software components as
distributed by the Copyright Holder(s).

"Modified Version" refers to any derivative made by adding to, deleting,
or substituting in part or in whole any of the components of the Original
Version, by changing formats or by porting the Font Software to a new
environment.

"Author" refers to any designer, engineer, programmer, technical writer
or other person who contributed to the Font Software.

PERMISSION & CONDITIONS
Permission is hereby granted, free of charge, to any person obtaining a
copy of the Font Software, to use, study, copy, merge, embed, modify,
redistribute, and sell modified and unmodified copies of the Font
Software, subject to the following conditions:

1) Neither the Font Software nor any of its individual components, in
Original or Modified Versions, may be sold by itself.

2) Original or Modified Versions of the Font Software may be bundled,
redistributed and/or sold with any software, provided that each copy
contains the above copyright notice and this license. These can be
included either as stand-alone text files, human-readable headers or
in the appropriate machine-readable metadata fields within text or
binary files as long as those fields can be easily viewed by the user.

3) No Modified Version of the Font Software may use the Reserved Name(s)
or portions of them, except to acknowledge the Copyright Holder(s) and
the Original Version.

4) The name(s) of the Copyright Holder(s) or the Author(s) of the Font
Software shall not be used to promote, endorse or advertise any
Modified Version, except to acknowledge the Copyright Holder(s) and
the Original Version.

5) The Font Software, modified or unmodified, in part or in whole,
must be distributed entirely under this license, and must not be
distributed under any other license.

TERMINATION
This license becomes null and void if any of the above conditions are
not met.

DISCLAIMER
THE FONT SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND,
EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO ANY WARRANTIES OF
MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT
OF COPYRIGHT, PATENT, TRADEMARK, OR OTHER RIGHT. IN NO EVENT SHALL THE
COPYRIGHT HOLDER BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY,
INCLUDING ANY GENERAL, SPECIAL, INDIRECT, INCIDENTAL, OR CONSEQUENTIAL
DAMAGES, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING
FROM, OUT OF THE USE OR INABILITY TO USE THE FONT SOFTWARE OR FROM
OTHER DEALINGS IN THE FONT SOFTWARE.
"""


def main():
    FONT_DIR.mkdir(parents=True, exist_ok=True)
    for family_css, display, weights, subdir in FAMILIES:
        out = FONT_DIR / subdir
        out.mkdir(parents=True, exist_ok=True)
        print(f"\n=== {display} ===")
        css = get_css(family_css, weights)
        urls = parse_ttf_urls(css)
        print(f"  Found {len(urls)} weights")
        for w, u in sorted(urls.items()):
            label = WEIGHT_LABELS.get(w, str(w))
            fname = f"{display.replace(' ', '')}-{label}.ttf"
            path = out / fname
            sz = download(u, path)
            print(f"  {fname}: {sz:,} bytes")
        # Write OFL licence
        (out / "LICENSE.txt").write_text(OFL_TEXT)
        print(f"  LICENSE.txt written (OFL 1.1)")
    print("\n=== ALL FONTS DOWNLOADED ===")


if __name__ == "__main__":
    main()
