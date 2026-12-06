# Source imagery, rights position and X (Twitter) posting specifications for a 30-second Voynich promo video

Research date: 6 December 2026. "Read directly" means I fetched the page or file myself on that date. "As quoted by" means the official X page could not be opened from this environment (help.x.com and business.x.com returned HTTP 403, and web.archive.org and archive.ph were unreachable), so the figure comes from a dated third-party page that quotes or paraphrases the official one. Repo files are cited by absolute path.

## 1. Where is the highest-resolution imagery of Beinecke MS 408, and how is it fetched?

### Takeaway
Yale's own IIIF server gives the best public images: the 2014 scans at native size (single leaves about 2,790 × 3,750 px, the Rosettes foldout 7,925 × 7,268 px) as JPEG, PNG or an uncompressed 8-bit TIFF, with no login and no size cap, and it was reachable by plain `curl` on 6 December 2026. The Internet Archive item `voynich` mirrors the same 213 scans at the same pixel size; the repo's PDF and the Wikimedia Commons numbered series are an older, 2.5× to 5× smaller scan set.

### Cited Findings

**Yale Digital Collections (primary source)**
- The Yale IIIF Presentation 3 manifest for object 2002046 lists 213 canvases (the 209 page images that match the repo PDF, plus head, tail, fore-edge and spine views) and a whole-object PDF rendering at `https://collections.library.yale.edu/pdfs/2002046.pdf`. Read directly 6 Dec 2026 — [Yale manifest](https://collections.library.yale.edu/manifests/2002046)
- Each canvas offers two downloads: "Full size" JPEG at `https://collections.library.yale.edu/iiif/2/{oid}/full/full/0/default.jpg` and "Full size original" TIFF at `https://collections.library.yale.edu/download/tiff/{oid}`, where `{oid}` is the child image number (for example 1006214 for f78r). The viewer address for a page is `https://collections.library.yale.edu/catalog/2002046?child_oid={oid}` — [Yale manifest](https://collections.library.yale.edu/manifests/2002046)
- The image service is IIIF Image API 2, compliance level 2. The `info.json` for a page lists output formats tif, jpg, gif and png, 512-px tiles, and support for pixel and percentage regions, arbitrary sizes, rotation and mirroring. `maxArea` equals the full image area, so there is no forced downscale (Rosettes: 57,598,900 = 7,925 × 7,268) — [info.json for f78r](https://collections.library.yale.edu/iiif/2/1006214/info.json); [info.json for the Rosettes](https://collections.library.yale.edu/iiif/2/1006231/info.json)
- Pixel sizes read from the manifest: single leaves have a median of 2,793 × 3,752 px (range about 2,559 to 3,028 wide and 3,693 to 3,865 high). Foldouts: f67r1/r2 4,972 × 3,738; f67v2/v1 5,059 × 3,753; f68r1/r2/r3 7,993 × 3,828; f68v3/v2/v1 8,135 × 3,843; f69v/f70r1/f70r2 8,886 × 3,876; f70v2 (Pisces) 3,945 × 3,772; f70v1 (Aries) 2,979 × 3,700; f71v/f72r1/r2/r3 8,865 × 3,018; f72v3/v2 5,976 × 3,794; f85r2/f86v4/f86v6 7,754 × 3,890; f86v5/f86v3 4,897 × 3,788; Rosettes 7,925 × 7,268 — [Yale manifest](https://collections.library.yale.edu/manifests/2002046)
- The catalogue record gives the leaf size as 225 × 160 mm and the citation "Cipher manuscript (Voynich manuscript). General Collection, Beinecke Rare Book and Manuscript Library, Yale University." — [Yale catalogue record 2002046](https://collections.library.yale.edu/catalog/2002046)
- Beinecke's own page says "High-resolution images of the entire manuscript are available" with an option to download all of the files — [Beinecke Voynich highlight page](https://beinecke.library.yale.edu/collections/highlights/voynich-manuscript)

**Download test, 6 December 2026 (host reachable by direct `curl`, no Exa needed)**
- JPEG of f78r: HTTP 200, 2,440,887 bytes, 2,793 × 3,761 px, sRGB — [f78r full-size JPEG](https://collections.library.yale.edu/iiif/2/1006214/full/full/0/default.jpg)
- TIFF of f78r: HTTP 200, 31,546,928 bytes, uncompressed 8-bit RGB, 2,793 × 3,761 px, embedded sRGB IEC61966-2.1 profile. The TIFF has exactly the same pixel dimensions as the JPEG, so it adds freedom from JPEG artefacts but no extra resolution. The endpoint ignored an HTTP Range request and sent the whole file — [f78r TIFF](https://collections.library.yale.edu/download/tiff/1006214)
- `.../full/max/0/default.jpg`, `default.png` and `default.tif` on the IIIF path also returned HTTP 200 — [IIIF service for f78r](https://collections.library.yale.edu/iiif/2/1006214/info.json)
- The two sample files are in `/tmp/claude-0/s/859468265488/scratchpad/vms-sample/` (`f78r_full.jpg`, `f78r_1006214.tif`); nothing was saved in the repository.

**Download recipe (each line tested or built from the tested pattern)**

```bash
# Whole folio, native resolution, JPEG (about 2.4 MB per single leaf)
curl -fL -o f78r.jpg "https://collections.library.yale.edu/iiif/2/1006214/full/full/0/default.jpg"
# Same pixels without JPEG compression (PNG from the IIIF server)
curl -fL -o f78r.png "https://collections.library.yale.edu/iiif/2/1006214/full/full/0/default.png"
# Uncompressed TIFF master (about 31.5 MB per single leaf)
curl -fL -o f78r.tif "https://collections.library.yale.edu/download/tiff/1006214"
# Pixel crop at native scale: {x},{y},{w},{h}  (here the two pools of f78r)
curl -fL -o f78r_pools.jpg "https://collections.library.yale.edu/iiif/2/1006214/1061,0,1647,3610/full/0/default.jpg"
# Mirror: Internet Archive copy of the same 2014 scan, file number = PDF page
curl -fL -o 141.jpg "https://archive.org/download/voynich/141.jpg"
```

- The repo already has a working script built on this pattern, with the template `https://collections.library.yale.edu/iiif/2/{yale_oid}/{x},{y},{w},{h}/{size}/0/default.jpg` — [fetch.py](/home/user/Voynich-Manuscript/research/visual-sources/hypothesis/fetch.py)
- The folio-to-OID and folio-to-PDF-page mapping for all 209 pages is in the repo scan register (columns `pdf_page`, `folio_or_panels`, `yale_image_record`) — [scan-register.csv](/home/user/Voynich-Manuscript/inputs/facsimile/scan-register.csv)
- Ready-made pixel rectangles on the Yale images already exist in the repo for the crowned figure on f80r (OID 1006218: 1759,1388,712,545), the pools of f78r (1006214: 1061,0,1647,3610), ten zodiac emblems (see section 3), the moon of f68r2 (1006196: 3231,535,650,650), the central face of f67r1 (1006194: 545,1121,1495,1495), a whole plant on f2r (1006078: 323,113,2233,3544) and the Rosettes — [crops.csv](/home/user/Voynich-Manuscript/research/visual-sources/hypothesis/crops.csv)

**How the other sources compare**
- The manuscript was digitised twice by the Beinecke: in 2004 (MrSID files, also released as JPEGs) and in 2014 (PNG and JPEG). Yale's digital library now shows the 2014 set. Page updated 16 Dec 2024 — [voynich.nu gallery](https://www.voynich.nu/gallery.html)
- Repo facsimile PDF: 56,222,755 bytes; embedded page images are about 1,094 to 1,240 × 1,536 px for a single leaf and 1,536 × 1,494 px for the Rosettes — [Voynich_Manuscript.pdf](/home/user/Voynich-Manuscript/inputs/facsimile/Voynich_Manuscript.pdf)
- That PDF is the Internet Archive item `TheVoynichManuscript`, uploaded 9 March 2008 and marked with a public-domain licence URL — [Internet Archive, 2008 item](https://archive.org/details/TheVoynichManuscript)
- Internet Archive item `voynich` ("Voynich Manuscript - High Resolution Scans", added 5 Aug 2017): 213 JPEGs described as "Original 2014 scan jp2 files downloaded from brbl-dl.library.yale.edu ... Converted to jpg at original quality", 2,186,689,783 bytes in total, 8 to 9 MB per leaf. I checked three file headers: `005.jpg` 2,691 × 3,770, `141.jpg` 2,793 × 3,761, `158.jpg` 7,925 × 7,268 (49.4 MB). File number equals the repo PDF page number for the pages checked — [Internet Archive, 2017 item](https://archive.org/details/voynich)
- Wikimedia Commons: the numbered series "Voynich Manuscript (N).jpg" matches the 2008 PDF pages at the same low resolution (for example (141) is 1,152 × 1,536 and (158) is 1,536 × 1,494), tagged `PD-Art|PD-old-auto-1923`, source Beinecke. There are subcategories for bathing women and for details — [Commons category](https://commons.wikimedia.org/wiki/Category:Voynich_manuscript); [example file page](https://commons.wikimedia.org/wiki/File:Voynich_Manuscript_(141).jpg)
- voynich.nu shows small images and links out to Yale; it is the reference for page descriptions, not an image source. Its notice allows free use of site material with acknowledgement — [voynich.nu gallery](https://www.voynich.nu/gallery.html); [voynich.nu roadmap and notice](https://www.voynich.nu/roadmap.html)
- Jason Davies's Voynich Voyager zoom viewer uses the 2004 scan set, in which the Leo emblem is only partly visible — [voynich.nu gallery](https://www.voynich.nu/gallery.html); [Voynich Voyager](https://www.jasondavies.com/voynich/)
- voynichese.com's data set is word-position XML for the text, not imagery — [voynichese DataSets wiki](https://github.com/voynichese/voynichese/blob/wiki/DataSets.md)
- Multispectral images: the Lazarus Project team imaged ten pages in 2014 (f1r, f8r, f17r, f26r, f47r, f70v1, f71r, f93r, f102v1, f116v) and the files were made public in 2024 in a Google Drive folder holding true-colour TIFFs, processed images, 16-bit raw TIFFs and true-colour JPEGs. Requested credit: "The Lazarus Project and The Chester F. Carlson Center for Imaging Science at Rochester Institute of Technology", citing "Beinecke Rare Book & Manuscript Library MS 408" with the folio — [Lisa Fagin Davis, 8 Sept 2024](https://manuscriptroadtrip.wordpress.com/2024/09/08/multispectral-imaging-and-the-voynich-manuscript/); [voynich.nu gallery](https://www.voynich.nu/gallery.html); [Google Drive folder](https://drive.google.com/drive/folders/1mNQGKQDSCR4M_c2M2JrsU5soghvYwMig?usp=sharing)
- A set of "paint removed" line-art versions of all pages by the forum member oshfdk was published in December 2024 — [voynich.nu gallery](https://www.voynich.nu/gallery.html); [oshfdk line-art site](https://oshfdkbw.pages.dev/)
- GitHub: `sunkencity999/voynich-atlas` (commit c8e292f, 26 Sep 2026) holds 1,600-px quality-82 derivatives of the 213 scans in `images/web/` plus 320-px thumbnails, and states that full-resolution originals are not in the repository — [voynich-atlas](https://github.com/sunkencity999/voynich-atlas)

**Host reachability from this sandbox on 6 December 2026 (differs from the task brief)**
- Reachable by direct `curl`: collections.library.yale.edu, library.yale.edu, beinecke.library.yale.edu, web.library.yale.edu, www.voynich.nu, archive.org, commons.wikimedia.org (API), docs.x.com, raw.githubusercontent.com. Not reachable: help.x.com and business.x.com (HTTP 403), web.archive.org, archive.ph, lux.collections.yale.edu (no connection), upload.wikimedia.org (HTTP 429) — tested against, for example, [Yale manifest](https://collections.library.yale.edu/manifests/2002046) and [X developer docs](https://docs.x.com/x-api/media/quickstart/best-practices)

### Inferences
- Fetch only the shortlisted folios (section 3) from Yale at `full/full`. Use `default.png` or the TIFF when a drawing will be cut out and scaled, because JPEG blocking shows at the edges of masked cut-outs; use the JPEG when the page is shown whole.
- Scan scale is roughly 400 pixels per inch: 3,752 px of image height covers a 225 mm leaf plus a little background, which gives about 420 ppi as an upper bound.
- Against the repo PDF the Yale image is about 2.45× larger on each side for a single leaf (3,761 against 1,536 px high) and about 5× larger for the Rosettes (7,925 against 1,536 px wide).
- A whole single leaf fills a 1,080 × 1,920 vertical frame with about 2× spare resolution, so slow pushes to about 2× are clean. Small details are the limit: a zodiac emblem is only about 520 to 600 px square at native scale, one pool on f78r is about 1,500 × 940 px, and a single nymph is about 250 px tall. Filling a 1,080-px-wide frame with one emblem or one figure needs 2× to 4× upscaling or a redraw.
- The 2004 scan set (repo PDF, Commons series, Voynich Voyager) should not be used for the zodiac scene: on the repo PDF the Cancer panel is folded under on page 130 and Leo is partly hidden on page 131, and many pages show translucent restraining straps. The 2014 Yale images show all ten emblems.
- The multispectral set is of little use for this video. Of the ten pages only f70v1 and f71r (the two Aries wheels) and four plant pages overlap the three scenes, and ordinary colour is what the video needs.

### Gaps
- The native pixel size of the 2004 MrSID scans was not found; only the reduced JPEGs inside the 2008 PDF were measured.
- I did not confirm whether Yale holds higher-resolution or 16-bit capture masters beyond the 8-bit "Full size original" TIFF served publicly. The 2014 source files were JPEG 2000 according to the Internet Archive description, but I did not see them.
- The Internet Archive file-number-to-PDF-page match was checked on three files only (005, 141, 158); check pixel size against the scan register before batch use.
- Rate limits on the Yale IIIF server are not published as far as I found; two full downloads and several small requests met no throttling.

## 2. What is the rights position for using these images commercially or promotionally?

### Takeaway
The manuscript is a 15th-century work in the public domain, and Yale's Open Access Policy says its digital images of public-domain works "may be used by anyone for any purpose" without permission or fee; the Beinecke asks for the credit line "Beinecke Rare Book and Manuscript Library, Yale University". Yale gives no warranty, the catalogue record carries only a generic US-copyright notice with no machine-readable public-domain mark, and a few countries (notably Spain and most Nordic states) may still protect plain reproduction photographs, so the position is very safe in the United States and most of the EU but not formally guaranteed everywhere.

### Cited Findings
- Rights text on the Yale record and in the manifest: "The use of this image may be subject to the copyright law of the United States (Title 17, United States Code) or to site license or other rights management terms and conditions. The person using the image is liable for any infringement." Access is "Public". The manifest has no `rights` URI (no CC0 or Public Domain Mark) — [Yale catalogue record 2002046](https://collections.library.yale.edu/catalog/2002046); [Yale manifest](https://collections.library.yale.edu/manifests/2002046)
- Yale Library's reuse page says materials are offered with no warranty, the user is solely responsible for determining rights, and access is provided "in accordance with Yale University Policy on Open Access to Digital Representations of Works in the Public Domain from Museum, Library, and Archive Collections" — [Yale Library reuse policy](https://library.yale.edu/policies/reuse)
- Yale's Open Access FAQ (21 March 2012): the policy "provides license- and royalty- free access to digital images of public domain materials in Yale collections. Open access digital images may be used by anyone for any purpose." Also: "Does Yale place any restrictions on open access material? No. As far as Yale is concerned, digital images which fall under the Open Access Policy may be used for any purpose." and "You do not need to ask for permission from Yale" — [Yale Open Access FAQ, PDF](https://web.library.yale.edu/sites/default/files/files/faq_oatodigitalrepresentations_pdworks_21mar2012.pdf)
- The same FAQ says "you are encouraged to identify and credit works provided by Yale museums and libraries", that Yale makes no warranties on rights status, and that "The use of the Yale name or trademarks for any purpose outside of crediting works or images to Yale's collections requires the prior approval of the Yale University Licensing Program." — [Yale Open Access FAQ, PDF](https://web.library.yale.edu/sites/default/files/files/faq_oatodigitalrepresentations_pdworks_21mar2012.pdf)
- The Beinecke's copyright page says the library generally does not hold copyright in its collections and cannot grant or deny permission; "Yale University claims no rights in public domain works"; and "For any use of the materials or content on the Beinecke and its online resources, you must cite the Beinecke as the source of the original material with the credit line ... Beinecke Rare Book and Manuscript Library, Yale University" — [Beinecke copyright questions](https://beinecke.library.yale.edu/research-teaching/copyright-questions)
- United States: under Bridgeman Art Library v. Corel Corp. (1999) faithful photographic reproductions of two-dimensional public-domain works lack the originality needed for copyright; the Wikimedia Foundation's stated position is that such reproductions are public domain; Commons notes the rule is settled only for the US — [Commons: When to use the PD-Art tag](https://commons.wikimedia.org/wiki/Commons:When_to_use_the_PD-Art_tag)
- Other countries, as summarised by Commons: Germany is fine in most cases since 7 June 2021; the Netherlands and Italy are fine (Article 14 of the EU copyright directive of 2019 removes protection from reproductions of public-domain visual art); Austria is fine in most cases; Spain protects "mere photographs" for 25 years; the Nordic countries generally have a neighbouring right in simple photographs (Sweden exempts reproductions of public-domain artworks); France, Canada and Australia are listed as inconclusive — [Commons: Reuse of PD-Art photographs](https://commons.wikimedia.org/wiki/Commons:Reuse_of_PD-Art_photographs)
- Commons tags its own copies of the Beinecke scans `PD-Art|PD-old-auto-1923`, and the Internet Archive's 2008 item is marked public domain — [Commons file page](https://commons.wikimedia.org/wiki/File:Voynich_Manuscript_(141).jpg); [Internet Archive, 2008 item](https://archive.org/details/TheVoynichManuscript)
- Lazarus Project multispectral images carry a separate requested credit (see section 1) — [Lisa Fagin Davis, 8 Sept 2024](https://manuscriptroadtrip.wordpress.com/2024/09/08/multispectral-imaging-and-the-voynich-manuscript/)
- An earlier AI-made Voynich film credited the pages as "Beinecke Rare Book & Manuscript Library, Yale University, MS 408, public domain" — [Making The Book I Cannot Read, 18 Sept 2026](https://the-book-i-cannot-read.netlify.app/)

### Inferences
- Suggested statement for the report: "Images of the Voynich Manuscript are faithful reproductions of a public-domain 15th-century work, published by Yale under its Open Access Policy, which permits any use without permission. Credit: Beinecke Rare Book and Manuscript Library, Yale University (MS 408)."
- The credit is a request (the FAQ says "encouraged") that the Beinecke page words as a requirement ("must cite"). A line in the post text or a small end card meets it; it does not need to sit on the title frame.
- Using Yale's name beyond a plain credit, for example "in partnership with Yale" or the Yale logo, needs approval from Yale's licensing office, so the video should credit and nothing more.
- The 2021 German change and the EU directive make an animated derivative low-risk across most of the EU. The residual risk sits in Spain and the Nordic states under photograph rights, where the holder would be Yale, which disclaims rights in public-domain works. The practical risk is therefore small.
- New animation, upscaled or redrawn artwork and the edit itself are new creative work that the video's maker can own, even though the source images are free.

### Gaps
- The 2011 Yale Open Access Policy page itself (on a Yale host that would not connect) was not read; the wording above comes from Yale's FAQ and reuse page.
- The UK position on reproduction photographs was not extracted from a primary source in this session.
- Yale's record shows the generic notice and not an explicit "public domain" or "No Copyright" statement; I found no page where Yale applies the Open Access Policy to MS 408 by name. The link is by policy scope (public-domain works in Yale collections).
- This is a research summary and not legal advice; no lawyer's opinion was consulted.

## 3. Which folios are best for each of the three scenes, with PDF page numbers?

### Takeaway
The manuscript has more than enough strong pages for all three scenes: about forty distinctive page-filling plants for the garden, nineteen illustrated bathing pages in quire 13 (f78r, f75r, f81r, f84r and f75v have the clearest pools), and for the sky ten surviving zodiac emblems (Pisces to Sagittarius, with Aries and Taurus twice) plus sun, moon and star diagrams on f67 to f70, f85r2, f86v4 and the Rosettes foldout. Capricorn and Aquarius are lost with the missing folio 74, and most zodiac emblems share a foldout image with their neighbours, so one Yale file covers several signs.

### Cited Findings

Folio, PDF page and Yale image number in every row below come from the repo scan register — [scan-register.csv](/home/user/Voynich-Manuscript/inputs/facsimile/scan-register.csv). Descriptions follow René Zandbergen's page-by-page notes, linked in each row, checked against the repo PDF pages by eye; colour and layout details are from that viewing. The Yale file for any row is `https://collections.library.yale.edu/iiif/2/{OID}/full/full/0/default.jpg`.

**Scene 1: garden of plants (herbal pages)**

| Folio | PDF page | Yale OID | What it shows | Source |
|---|---|---|---|---|
| f2r | 5 | 1006078 | Page-filling plant with dotted brown flower heads and deep-cut leaves; identified as a centaury or cornflower by several authors | [voynich.nu](https://www.voynich.nu/q01/index.html#f2r) |
| f2v | 6 | 1006079 | One huge round green leaf with a white water flower; "often compared with a water lily", though the source says the flower is closer to an ordinary lily | [voynich.nu](https://www.voynich.nu/q01/index.html#f2v) |
| f3r | 7 | 1006080 | Stack of red, white and green striped leaves on a red root | [voynich.nu](https://www.voynich.nu/q01/index.html#f3r) |
| f3v | 8 | 1006081 | Dark-blue pods, odd lobed leaves, segmented orange root | [voynich.nu](https://www.voynich.nu/q01/index.html#f3v) |
| f5r | 11 | 1006084 | Four broad curled leaves forming a closed loop | [voynich.nu](https://www.voynich.nu/q01/index.html#f5r) |
| f6v | 14 | 1006087 | Seven-pointed star leaves and spiky fruits in green and blue; often compared to the castor-oil plant | [voynich.nu](https://www.voynich.nu/q01/index.html#f6v) |
| f7r | 15 | 1006088 | Page-filling eight-fold star of leaves on a red forked root | [voynich.nu](https://www.voynich.nu/q01/index.html#f7r) |
| f9v | 20 | 1006093 | Viola or pansy with blue flowers; one of the most recognisable plants | [voynich.nu](https://www.voynich.nu/q02/index.html#f9v) |
| f11v | 24 | 1006097 | Dense scaled cone of green and red-brown leaves with a blue flower on top | [voynich.nu](https://www.voynich.nu/q02/index.html#f11v) |
| f13r | 25 | 1006098 | Large round leaves over a red-brown bulb | [voynich.nu](https://www.voynich.nu/q02/index.html#f13r) |
| f14v | 28 | 1006101 | Two large serrated leaves, eye-like flowers, vivid red root | [voynich.nu](https://www.voynich.nu/q02/index.html#f14v) |
| f16r | 31 | 1006104 | Hemp-like star leaves with a seed spike | [voynich.nu](https://www.voynich.nu/q02/index.html#f16r) |
| f16v | 32 | 1006105 | "Unusual" plant: red spiked circular leaves and a blue flower in bright colour | [voynich.nu](https://www.voynich.nu/q02/index.html#f16v) |
| f17r | 33 | 1006106 | Thin horizontal leaves, three dark-blue flowers, eyes in the roots | [voynich.nu](https://www.voynich.nu/q03/index.html#f17r) |
| f22v | 44 | 1006117 | Striped leaves over a thorned red root | [voynich.nu](https://www.voynich.nu/q03/index.html#f22v) |
| f25v | 50 | 1006123 | Star of leaves with a small dragon-like animal eating the bottom leaf | [voynich.nu](https://www.voynich.nu/q04/index.html#f25v) |
| f33r | 65 | 1006138 | Green flowers; faces in the roots | [voynich.nu](https://www.voynich.nu/q05/index.html#f33r) |
| f33v | 66 | 1006139 | Two huge flower heads, starry leaves, roots "that look like sea mines"; often mistaken for the sunflower page | [voynich.nu](https://www.voynich.nu/q05/index.html#f33v) |
| f34r | 67 | 1006140 | Tufted leaves on long pink roots | [voynich.nu](https://www.voynich.nu/q05/index.html#f34r) |
| f34v | 68 | 1006141 | Tree-like plant; roots shaped like two animals face to face | [voynich.nu](https://www.voynich.nu/q05/index.html#f34v) |
| f35r | 69 | 1006142 | Cup-shaped ochre leaf with a green rim | [voynich.nu](https://www.voynich.nu/q05/index.html#f35r) |
| f35v | 70 | 1006143 | Oak-like tree with a climbing ivy | [voynich.nu](https://www.voynich.nu/q05/index.html#f35v) |
| f38v | 76 | 1006149 | Stacked diamond leaves in three colours, blue flower | [voynich.nu](https://www.voynich.nu/q05/index.html#f38v) |
| f39r | 77 | 1006150 | Bed of shoots growing from a flat root "platform" | [voynich.nu](https://www.voynich.nu/q05/index.html#f39r) |
| f39v | 78 | 1006151 | Two composite blue and white flowers on red roots | [voynich.nu](https://www.voynich.nu/q05/index.html#f39v) |
| f40r | 79 | 1006152 | Blue wheel-shaped flower, fringed leaves, looped stem | [voynich.nu](https://www.voynich.nu/q05/index.html#f40r) |
| f40v | 80 | 1006153 | Two matching plants, one with an "enormous flower" | [voynich.nu](https://www.voynich.nu/q05/index.html#f40v) |
| f41v | 82 | 1006155 | Frilled leaves, dotted seed head, two red tubers | [voynich.nu](https://www.voynich.nu/q06/index.html#f41v) |
| f43r | 85 | 1006158 | Row of small plants above a forest of red roots | [voynich.nu](https://www.voynich.nu/q06/index.html#f43r) |
| f44r | 87 | 1006160 | Blue and green fan of leaves | [voynich.nu](https://www.voynich.nu/q06/index.html#f44r) |
| f46v | 92 | 1006165 | Cup flowers on a root shaped like an eagle | [voynich.nu](https://www.voynich.nu/q06/index.html#f46v) |
| f47r | 93 | 1006166 | Two large leaf clusters (also in the multispectral set) | [voynich.nu](https://www.voynich.nu/q06/index.html#f47r) |
| f50r | 99 | 1006172 | Over-sized eye-shaped flower with blue-centred leaves | [voynich.nu](https://www.voynich.nu/q07/index.html#f50r) |
| f50v | 100 | 1006173 | Merged blue flower over oval leaves | [voynich.nu](https://www.voynich.nu/q07/index.html#f50v) |
| f55v | 110 | 1006183 | Huge pointed green leaves round a red stalk and dotted head | [voynich.nu](https://www.voynich.nu/q07/index.html#f55v) |
| f56r | 111 | 1006184 | Blue spiral tendril and blue leaves with green needles | [voynich.nu](https://www.voynich.nu/q07/index.html#f56r) |
| f65r | 117 | 1006190 | Page-filling plant on red bulb roots | [voynich.nu](https://www.voynich.nu/q08/index.html#f65r) |
| f93r | 167 | 1006238 | The famous "sunflower": single stem, crescent leaves, one large dotted head (O'Neill: Helianthus) | [voynich.nu](https://www.voynich.nu/q17/index.html#f93r) |
| f95v1 | 172 | 1006243 | Two stems with fingered leaves in two greens; long stalks of blue flowers arching down to heavily painted bulb roots | [voynich.nu](https://www.voynich.nu/q17/index.html#f95v1) |
| f96r | 173 | 1006244 | "A very large plant drawing": single stem with two swellings, eight large starry leaves, dotted leaf-like roots | [voynich.nu](https://www.voynich.nu/q17/index.html#f96r) |

**Scene 2: bathing section (quire 13, f75r to f84v; PDF pages 135 to 154)**

| Folio | PDF page | Yale OID | What it shows | Source |
|---|---|---|---|---|
| f75r | 135 | 1006208 | Two pools of green water with small female figures (8 and 6 by the repo count), thin channel between | [voynich.nu](https://www.voynich.nu/q13/index.html#f75r) |
| f75v | 136 | 1006209 | Tube ending at a blue canopy; green pool with a row of standing figures; below, a blue pool "densely populated" (10 and 19 figures by the repo count) | [voynich.nu](https://www.voynich.nu/q13/index.html#f75v) |
| f76v | 138 | 1006211 | Four figures down the left margin holding objects | [voynich.nu](https://www.voynich.nu/q13/index.html#f76v) |
| f77r | 139 | 1006212 | Tube with openings across the top; more tubes at left with figures | [voynich.nu](https://www.voynich.nu/q13/index.html#f77r) |
| f77v | 140 | 1006213 | Nymphs in forms "like organs of the human body" across the top and margins | [voynich.nu](https://www.voynich.nu/q13/index.html#f77v) |
| f78r | 141 | 1006214 | Two tube structures from the top and two green pools (7 and 8 figures) joined by a channel; the cleanest large pools | [voynich.nu](https://www.voynich.nu/q13/index.html#f78r) |
| f78v | 142 | 1006215 | Single blue tube into a green bathtub with arcade openings | [voynich.nu](https://www.voynich.nu/q13/index.html#f78v) |
| f79r | 143 | 1006216 | Column of tubes to a green pool; a figure holding a float | [voynich.nu](https://www.voynich.nu/q13/index.html#f79r) |
| f79v | 144 | 1006217 | Green pool across the foot of the page; a woman standing in the mouth of a fish; four other animals | [voynich.nu](https://www.voynich.nu/q13/index.html#f79v) |
| f80r | 145 | 1006218 | Row of figures across the top; blue pool across the middle with figures at both ends; includes the crowned figure cropped in the repo | [voynich.nu](https://www.voynich.nu/q13/index.html#f80r) |
| f80v | 146 | 1006219 | Tube structures in both margins ending in one blue pool with three sub-pools; a prostrate animal | [voynich.nu](https://www.voynich.nu/q13/index.html#f80v) |
| f81r | 147 | 1006220 | Two green bathtub pools, top and bottom, each with a single row of figures, joined by a margin tube | [voynich.nu](https://www.voynich.nu/q13/index.html#f81r) |
| f81v | 148 | 1006221 | Very large green pool with two rows of figures | [voynich.nu](https://www.voynich.nu/q13/index.html#f81v) |
| f82r | 149 | 1006222 | Nymphs joined by tubes; wavy-edged green pool; one figure in a separate blue pool | [voynich.nu](https://www.voynich.nu/q13/index.html#f82r) |
| f82v | 150 | 1006223 | Small blue pools; large green pool with three nymphs and two rainbow-shaped tubes | [voynich.nu](https://www.voynich.nu/q13/index.html#f82v) |
| f83r | 151 | 1006224 | Narrow structure with nymphs; two nymphs joined by a rainbow-shaped tube | [voynich.nu](https://www.voynich.nu/q13/index.html#f83r) |
| f83v | 152 | 1006225 | Two nymphs holding large green globes | [voynich.nu](https://www.voynich.nu/q13/index.html#f83v) |
| f84r | 153 | 1006226 | Roofed green pool across the top with paired figures that "may have crowns"; a middle green pool; a round lower pool crowded with nymphs; a red bucket | [voynich.nu](https://www.voynich.nu/q13/index.html#f84r) |
| f84v | 154 | 1006227 | Two blue pools joined by tubes, both with figures | [voynich.nu](https://www.voynich.nu/q13/index.html#f84v) |

- f76r (PDF page 137, OID 1006210) is text only — [scan-register.csv](/home/user/Voynich-Manuscript/inputs/facsimile/scan-register.csv)
- The repo holds figure counts for the pools of f75r, f75v, f78r, f81r and f84v — [two-pools.csv](/home/user/Voynich-Manuscript/research/visual-sources/hypothesis/two-pools.csv)

**Scene 3: zodiac emblems (crop rectangles are x,y,w,h on the Yale image, from the repo)**

| Sign | Folio | PDF page | Yale OID | Emblem crop | What it shows | Source |
|---|---|---|---|---|---|---|
| Pisces | f70v2 | 127 | 1006200 | 1709,1422,565,565 | Two fish joined by a line to stars; 29 nymphs in tubs, each holding a star | [voynich.nu](https://www.voynich.nu/q10/index.html#f70v2) |
| Aries (dark) | f70v1 | 128 | 1006201 | 1394,1350,518,518 | Sheep or goat eating from a bush, roughly painted dark green; 15 nymphs | [voynich.nu](https://www.voynich.nu/q10/index.html#f70v1) |
| Aries (light) | f71r | 129 | 1006202 | not in repo | Same emblem, animal unpainted, bush green; 15 finely painted nymphs | [voynich.nu](https://www.voynich.nu/q11/index.html#f71r) |
| Taurus (light) | f71v | 130 | 1006203 | not in repo | Bull eating from a manger, very light red; 15 nymphs | [voynich.nu](https://www.voynich.nu/q11/index.html#f71v) |
| Taurus (red) | f72r1 | 130 | 1006203 | 2774,1116,603,603 | Bull at a manger, heavily painted red; 15 nymphs | [voynich.nu](https://www.voynich.nu/q11/index.html#f72r1) |
| Gemini | f72r2 | 130 | 1006203 | 4884,1071,603,603 | Clothed man in green and woman in blue holding hands | [voynich.nu](https://www.voynich.nu/q11/index.html#f72r2) |
| Cancer | f72r3 | 130 | 1006203 | 6763,1177,603,603 | Two lobsters, one light green and one brick red; 30 nymphs, one crowned | [voynich.nu](https://www.voynich.nu/q11/index.html#f72r3) |
| Leo | f72v3 | 131 | 1006204 | 2035,1631,531,531 | Maneless lion, lightly painted blue; 30 nymphs, one with "a conspicuous crown" | [voynich.nu](https://www.voynich.nu/q11/index.html#f72v3) |
| Virgo | f72v2 | 131 | 1006204 | 4306,1460,531,531 | Woman in a blue wide-sleeved gown holding a star on a stick | [voynich.nu](https://www.voynich.nu/q11/index.html#f72v2) |
| Libra | f72v1 | 132 | 1006205 | 1378,1503,519,519 | Balance in equilibrium held by no one; 30 nymphs, one crowned | [voynich.nu](https://www.voynich.nu/q11/index.html#f72v1) |
| Scorpio | f73r | 133 | 1006206 | 1012,1485,526,526 | Four-legged, curly-tailed animal "more like a lizard than a scorpion", with a star | [voynich.nu](https://www.voynich.nu/q12/index.html#f73r) |
| Sagittarius | f73v | 134 | 1006207 | 1422,1415,521,521 | Man holding a crossbow; 30 nymphs | [voynich.nu](https://www.voynich.nu/q12/index.html#f73v) |

- Crop rectangles come from the repo — [crops.csv](/home/user/Voynich-Manuscript/research/visual-sources/hypothesis/crops.csv)
- A crowned nymph appears on three zodiac pages only: Cancer, Leo and Libra — [voynich.nu, f72v3](https://www.voynich.nu/q11/index.html#f72v3)
- On the repo PDF (2004 scans) the Cancer panel is folded under on page 130 and Leo is partly hidden on page 131; the 2014 Yale images show both — [Voynich_Manuscript.pdf](/home/user/Voynich-Manuscript/inputs/facsimile/Voynich_Manuscript.pdf); [voynich.nu gallery](https://www.voynich.nu/gallery.html)

**Scene 3: sun, moon, stars and cosmological diagrams**

| Folio | PDF page | Yale OID | What it shows | Source |
|---|---|---|---|---|
| f57v | 114 | 1006187 | Four concentric bands of writing round four figures, one holding a ring or sphere | [voynich.nu](https://www.voynich.nu/q08/index.html#f57v) |
| f67r1 | 121 (left) | 1006194 | Face at the centre of a 12-pointed red, blue and white star with small stars in the white segments | [voynich.nu](https://www.voynich.nu/q09/index.html#f67r1) |
| f67r2 | 121 (right) | 1006194 | Twelve segments each with a small moon face; 8-pointed star with clouds in the centre | [voynich.nu](https://www.voynich.nu/q09/index.html#f67r2) |
| f67v1 | 122 (right) | 1006195 | Sun face with wavy rays; 17 segments holding 1 to 3 stars each, three painted blue | [voynich.nu](https://www.voynich.nu/q09/index.html#f67v1) |
| f67v2 | 122 (left) | 1006195 | Green square with a spiral-rayed star or sun in the centre; four corner circles | [voynich.nu](https://www.voynich.nu/q09/index.html#f67v2) |
| f68r1 | 123 (left) | 1006196 | Sun face at top, moon face at bottom, 29 scattered labelled stars | [voynich.nu](https://www.voynich.nu/q09/index.html#f68r1) |
| f68r2 | 123 (centre) | 1006196 | Moon face at top, sun face with blue rays at bottom, a large ring of stars joining them | [voynich.nu](https://www.voynich.nu/q09/index.html#f68r2) |
| f68r3 | 123 (right) | 1006196 | Moon face in the centre; 8 segments of stars; a group of 7 small stars (often read as the Pleiades) joined to the moon by a line | [voynich.nu](https://www.voynich.nu/q09/index.html#f68r3) |
| f68v1 | 124 (right) | 1006197 | Sun face inside a large star of blue segments and star-filled white segments | [voynich.nu](https://www.voynich.nu/q09/index.html#f68v1) |
| f68v2 | 124 (centre) | 1006197 | Blue 8-pointed star with a yellow heart "more like a flower than a star"; 8 star segments | [voynich.nu](https://www.voynich.nu/q09/index.html#f68v2) |
| f68v3 | 124 (left) | 1006197 | Spiral of eight text bands round a T-O map, with a wavy cloud band | [voynich.nu](https://www.voynich.nu/q09/index.html#f68v3) |
| f69r | 125 | 1006198 | Six-pointed star with radiating bars painted blue and green | [voynich.nu](https://www.voynich.nu/q10/index.html#f69r) |
| f69v | 126 (left) | 1006199 | White star on blue with "pipes" ending in oval openings; 28 radial words | [voynich.nu](https://www.voynich.nu/q10/index.html#f69v) |
| f70r1 | 126 (centre) | 1006199 | White six-pointed star in a blue-speckled field | [voynich.nu](https://www.voynich.nu/q10/index.html#f70r1) |
| f70r2 | 126 (right) | 1006199 | Sun face inside a large blue 8-point star with 8 rays | [voynich.nu](https://www.voynich.nu/q10/index.html#f70r2) |
| f85r2 | 156 | 1006229 | Sun surrounded by spiralling blue lines; four half-figures in blue holding objects; plumes into the corners | [voynich.nu](https://www.voynich.nu/q14/index.html#f85r2) |
| f86v4 | 156 | 1006229 | Moon face inside a ring of "bubbles" and pods; four heads holding items | [voynich.nu](https://www.voynich.nu/q14/index.html#f86v4) |
| f86v3 | 157 | 1006230 | Four sprouting forms from the corners; two human figures and two birds, one "a remarkably accurate representation of a flying bird" | [voynich.nu](https://www.voynich.nu/q14/index.html#f86v3) |
| Rosettes | 158 | 1006231 | Nine linked roundels in a 3 × 3 grid; a sun in the top-left and bottom-right corners; a T-O map top right; castle and towers | [voynich.nu](https://www.voynich.nu/q14/index.html#fRos) |

- Conflict: voynich.nu describes the centre of f67r1 as "a moon with a face and crescents on either side", while the repo's crop file labels the same area as a sun — [voynich.nu, f67r1](https://www.voynich.nu/q09/index.html#f67r1); contradicted by [crops.csv](/home/user/Voynich-Manuscript/research/visual-sources/hypothesis/crops.csv)
- The repo's moon crop is f68r2 at 3231,535,650,650 on OID 1006196 — [crops.csv](/home/user/Voynich-Manuscript/research/visual-sources/hypothesis/crops.csv)

### Inferences
- Garden, strongest dozen for instant recognition and colour variety: f2v (water lily), f9v (viola), f93r (sunflower), f33v (two great flower heads), f16v (red and blue), f6v (star leaves), f25v (plant with dragon), f40v (enormous flower), f3r (striped leaves), f11v (cone), f56r (blue spiral tendril), f34v or f35v (tree forms for the back of the garden). Roots with faces or animals (f33r, f17r, f46v) give ground-level detail.
- Baths, strongest five: f78r (two clean pools and jointed pipes, best for a wide establishing shot), f75r (two pools), f81r (two bathtub rows), f84r (three pools down one page, with possibly crowned figures) and f75v (canopy and crowded blue pool). f80r carries the crowned figure, which suits a film about the divine feminine, and f82v and f83r supply the rainbow tubes as a bridge to the sky. f79v (woman in a fish's mouth) is striking but reads as odd and may distract.
- Sky: use all ten emblem crops in zodiac order from Pisces to Sagittarius. Three Yale files (1006203, 1006204 and 1006199) cover Taurus, Gemini, Cancer, Leo, Virgo and three star diagrams. For sun and moon the clearest faces are f68r1 and f68r2 (sun and moon together on one panel), f68v1 and f70r2 (sun in a blue star) and f86v4 (moon in a ring of bubbles). f68r3 gives a ready star field. The Rosettes foldout is the natural final wide image behind the title.
- For the title, the crowned nymphs on the Cancer, Leo and Libra wheels and the blue-gowned Virgo holding a star are the manuscript's own images closest to the film's theme.
- Because of the f67r1 conflict, call that face "sun or moon face" in any on-screen or caption text, or use f68v1 or f70r2 when a certain sun is needed.

### Gaps
- Zodiac crops for the lighter Aries (f71r) and lighter Taurus (f71v) are not in the repo and would need to be measured.
- I viewed pages as contact sheets from the low-resolution repo PDF, not every Yale image at full size; fine condition issues (stains, show-through, fold lines through an emblem) should be checked on the Yale files for the final picks.
- Figure counts for pools other than the five in the repo file were not made.
- Plant identifications are suggestions recorded by voynich.nu, not established facts, and should not be stated as fact in the video.

## 4. What are X's current video upload specifications?

### Takeaway
A 30-second MP4 in H.264 High profile, yuv420p, progressive, closed GOP, 30 fps, with AAC-LC stereo audio, passes every limit X publishes; the binding limits for a free account are 140 seconds and 512 MB on the help page, and free accounts get 720p playback while Premium accounts get 1080p. X's own pages disagree with each other on several numbers (help centre, developer docs and ads specs), and the 4K upload announced for Premium in May 2025 is not reflected in the help page as quoted in late 2026.

### Cited Findings

**Developer documentation (read directly, 6 Dec 2026)**
- Upload limits follow the posting account's status: default Post video 0.5 s to 20 min and 8 GB; Premium or verified 0.5 s to 125 min and 16 GB; the page says "Post-video caps match the X app" — [X developer docs, Media best practices](https://docs.x.com/x-api/media/quickstart/best-practices)
- Recommended: H.264 High Profile; 30 or 60 fps; 1280×720, 720×1280 or 720×720; minimum video bitrate 5,000 kbps; minimum audio bitrate 128 kbps; AAC LC; aspect 16:9 or 1:1. "Subscribed users can upload a 1080p video and get 1080p playback. Unsubscribed users can upload a 720p video and get a 720p playback." — [X developer docs, Media best practices](https://docs.x.com/x-api/media/quickstart/best-practices)
- Hard rules: frame rate up to 60 fps; dimensions between 32×32 and 1280×1024; aspect ratio between 1:3 and 3:1; pixel aspect ratio 1:1; "Only YUV 4:2:0 is supported"; no HE-AAC; mono or stereo only; "Must not have open GOP"; "Must use progressive scan" — [X developer docs, Media best practices](https://docs.x.com/x-api/media/quickstart/best-practices)
- "All uploads are processed for optimization across multiple platforms", so X always re-encodes; a `subtitles` media category exists for caption files — [X developer docs, Media best practices](https://docs.x.com/x-api/media/quickstart/best-practices)

**Help Center page "How to share and watch videos on X" (official page not openable here; as quoted by third parties)**
- Non-Premium accounts: videos up to 140 seconds and 512 MB. Premium: up to about 4 hours at 1080p and 16 GB (2 to 4 hours at 720p). Web upload limits: minimum 32×32, maximum 1920×1200 (and 1200×1900), aspect ratio 1:2.39 to 2.39:1, maximum 40 fps, maximum bitrate 25 Mbps — as quoted by [outfeed.ai, 3 Oct 2026](https://outfeed.ai/blog/upload-video-to-x/); [hubstudio.ai, 14 Oct 2026](https://www.hubstudio.ai/resources/insights/x-image-video-specs); [labs.xo3d.co.uk, 2 Nov 2026](https://labs.xo3d.co.uk/twitter-video-size/); [skedcast.com, 12 Nov 2026](https://skedcast.com/tools/video-length-limits/x); [launchvideomaker.com, 15 Nov 2026](https://launchvideomaker.com/specs/x-video/); official page: [help.x.com](https://help.x.com/en/using-x/x-videos); earlier capture: [archive.ph, 21 Mar 2025](https://archive.ph/PIT63)
- The help page lists no file formats and says the user is prompted if the video is not in a supported format; X's Media Studio FAQ lists MP4 and MOV; X says processing failures happen "most often with .mov files"; no official page mentions HEVC — as quoted by [clapr.app, 16 Sep 2026](https://clapr.app/blog/x-twitter-video-file-size-limit); [tryflshy.com, 5 Nov 2026](https://tryflshy.com/blog/x-video-specs)
- Conflict inside X's own pages: the help page gives 140 s and 512 MB for non-Premium accounts, while the developer docs give 20 min and 8 GB as the default and say the caps "match the X app" — [X developer docs](https://docs.x.com/x-api/media/quickstart/best-practices); contradicted by the help page as quoted by [skedcast.com, 12 Nov 2026](https://skedcast.com/tools/video-length-limits/x)
- Conflict on vertical size: the help page's vertical maximum is quoted as 1200×1900, while X's ads specs list 1080×1920 as a supported 9:16 size — as quoted by [launchvideomaker.com, 15 Nov 2026](https://launchvideomaker.com/specs/x-video/); contradicted by [sizewright.com, 20 Oct 2026](https://sizewright.com/ad-specs/x)

**4K**
- X Engineering said on 29 April 2025 that it was "starting to roll out 4k video uploads for some creators" — [TechCrunch, 30 Apr 2025](https://techcrunch.com/2025/04/30/x-is-rolling-out-support-for-4k-video-uploads/)
- On 15 May 2025 X announced "4k video is here! Uploading now available for @Premium subscribers, watching available globally on web and iOS" — [Social Media Today, May 2025](https://www.socialmediatoday.com/news/x-formerly-twitter-enables-4k-video-uploads/748314/); [looops.net](https://media.looops.net/x-news-8/)
- Conflict: the help page as quoted in October and November 2026 still gives 1920×1200 as the maximum and 1080p for Premium — [hubstudio.ai, 14 Oct 2026](https://www.hubstudio.ai/resources/insights/x-image-video-specs); contradicted by [Social Media Today, May 2025](https://www.socialmediatoday.com/news/x-formerly-twitter-enables-4k-video-uploads/748314/)

**X Ads creative specifications (official page not openable here; as quoted by third parties)**
- File type MP4 or MOV; maximum 1 GB, with under 30 MB strongly recommended; "15 seconds or less is recommended. Up to 2:20 is supported."; 29.97 or 30 fps, up to 60; H.264 Baseline, Main or High with 4:2:0; AAC LC audio; 6,000 to 10,000 kbps at 1080p (6,000 recommended) and 5,000 to 8,000 kbps at 720p — as quoted by [sizewright.com, 20 Oct 2026](https://sizewright.com/ad-specs/x); [filmito.io, 27 Oct 2026](https://filmito.io/en/ads/x); [recruitmentads.com, 16 Aug 2026](https://recruitmentads.com/free-tools/ad-mockup/x); official page: [business.x.com](https://business.x.com/en/help/campaign-setup/creative-ad-specifications)
- Sizes: 1200×1200 (1:1) or 1920×1080 (16:9) recommended; supported ratios 1:1 (1080×1080), 1.91:1, 16:9 (1920×1080), 9:16 (1080×1920), 4:5 (1440×1800) and 2:3 (1080×1620) — as quoted by [sizewright.com, 20 Oct 2026](https://sizewright.com/ad-specs/x); [postinstantly.com, 13 Oct 2026](https://postinstantly.com/sizes/x-image-sizes)
- Videos under 60 seconds loop; a logo should stay in the upper left; "Closed captioning or text overlays are strongly recommended"; thumbnail PNG or JPEG up to 5 MB matching the video's ratio — as quoted by [sizewright.com, 20 Oct 2026](https://sizewright.com/ad-specs/x); [asendify.co, 22 Nov 2026](https://www.asendify.co/blog/how-to-edit-video-ads-for-x-twitter/)
- Vertical video ads: 9:16, 720×1280 to 1080×1920, sound on by default, 5 to 10 Mbps target and 25 Mbps maximum; interface overlays fade after 2 seconds, the call to action appears after 1 second, and the key visual should land by 3 seconds — as quoted by [soloadlab.com, 3 Nov 2026](https://soloadlab.com/guides/first-3-seconds-hook-guidance/); [filmito.io, 27 Oct 2026](https://filmito.io/en/ads/x)
- Pre-roll guidance: "1:1 is recommended as it will always render as square on desktop and mobile, timeline and profile. This and 9:16 (vertical) will take up the same amount of real estate, which is more than 16:9." — as quoted by [bestaivideoagency.com, 16 Oct 2026, from an archived X page of 27 to 29 Sept 2026](https://bestaivideoagency.com/notes/x-video-ads-for-ai-startups/)

**Captions, display and thumbnail**
- The web composer has an "Upload caption file (.srt)" link under an attached video; viewers switch captions on with the CC control; the caption style (white text, black outline) cannot be changed — [Kapwing, 4 Feb 2026](https://www.kapwing.com/resources/how-to-post-videos-on-x-in-2025-vertical-video-tab/); [postinstantly.com, 13 Oct 2026](https://postinstantly.com/sizes/x-image-sizes)
- 16:9 video shows uncropped in the feed but small in the vertical video tab; 9:16 fills the immersive viewer; free accounts play at 720p and Premium at 1080p — [Kapwing, 4 Feb 2026](https://www.kapwing.com/resources/how-to-post-videos-on-x-in-2025-vertical-video-tab/)
- X launched a new immersive video player on iOS in February 2026 (swipe up for the next video). Nikita Bier, then X's head of product, said portrait is the ideal format and that X would stop cropping vertical video: "Sorry, but cropping the video incentivized people to post square videos. We are a mobile company" — [TechCrunch, 18 Feb 2026](https://techcrunch.com/2026/02/18/x-continues-to-bet-on-vertical-video-with-its-latest-update/)
- Unofficial: the web timeline is reported to fit, not crop, vertical video (9:16 appears with side bars) — [pixaly.co, 2026](https://pixaly.co/video-aspect-ratio-tools/x-vertical-instream-video-aspect-ratio-checker/)
- Unofficial: X uses an early frame as the preview image; keep burned-in captions at least 10% above the bottom edge; the immersive player's overlays cover roughly the bottom 400 px and the right 140 px of a 1080×1920 frame — [socialk.it, June 2026](https://socialk.it/en/sizes/x-video-size)

### Inferences
- Export target that satisfies every published limit at once: MP4 container, H.264 High profile, yuv420p, progressive, closed GOP with a keyframe about every 2 seconds, constant 30 fps, square pixels, AAC-LC stereo at 128 kbps or more, video at about 6 to 10 Mbps. At 30 seconds that is about 25 to 40 MB, far below 512 MB.
- Resolution: master at 1080×1920 for 9:16 (or 1080×1350 for 4:5, or 1080×1080 for 1:1). A free account's viewers will see 720p, so text and the title must stay legible at 720×1280: test a 720p downscale before posting.
- Do not upload MOV, HEVC, 10-bit, 4:2:2 or 4:4:4 files, an open-GOP encode, or anything above 40 fps on the web: each is either excluded by a published rule or named by X as a common cause of processing failure.
- Since X always re-encodes, upload a higher bitrate than the final target (8 to 10 Mbps at 1080p) and avoid heavy film grain or fine paper texture in motion, which a second encode turns into blocking. The vellum texture should move slowly or stay still.
- Keep the title and any caption text clear of the bottom fifth and the right edge of a vertical frame, and do not rely on the frame edges in a square or 16:9 version either.
- Make the first frame a presentable image (a plant or the title motif, not black and not a bath scene), because X is reported to use an early frame as the preview and no custom-thumbnail option for ordinary posts was confirmed.
- An `.srt` file is worth uploading only if the video has narration; for a wordless or music-only promo, burned-in text does the work.

### Gaps
- The help.x.com and business.x.com pages were not read directly on 6 Dec 2026; every figure attributed to them comes from dated third-party pages, and a Wayback capture of 19 Nov 2026 exists but could not be opened.
- Whether 4K upload is live for Premium accounts in December 2026, and on which clients, is unresolved (announcement of May 2025 against the help page as quoted).
- The true non-Premium limit is unresolved between 140 s/512 MB (help page) and 20 min/8 GB (developer docs). A 30-second file is inside both.
- X does not publish its playback ladder (the bitrates it serves at 720p and 1080p), an audio sample rate, or timeline safe zones.
- I found no official statement on whether an ordinary post can carry a custom thumbnail outside Media Studio or Ads.

## 5. What aspect ratio, length and posting practices work best for a promo on X in 2026?

### Takeaway
X's own guidance is short video (15 seconds or less recommended), the hook and branding inside the first 3 seconds, captions or on-screen text because most mobile viewing is muted, and vertical or square framing; X's product lead called portrait the ideal format in February 2026. Independent data agree that native video is seen more than link posts and that links in the main post cost reach, while X's published ranking code rewards replies, quotes, shares and dwell and contains no explicit video bonus.

### Cited Findings

**X's own creative guidance**
- From an X briefing on its rebuilt Ads Manager: cap video at 15 seconds; show branding within the first 3 seconds (X cites 30% higher unaided brand recall); keep copy to 50 to 100 characters; about 70% of people read the post copy; most ads play with sound off on mobile so captions are essential; 9:16, 4:5 and 2:3 are now supported — [Herdl, 7 Oct 2026](https://herdl.com/x-overhauled-ads-manager/)
- From X's archived video-ads page: under 15 seconds for higher completion; pre-roll skippable after 6 seconds; captions for sound-off viewing; branding in the first 3 seconds; hashtags and multiple emojis are not allowed in ads — [bestaivideoagency.com, 16 Oct 2026](https://bestaivideoagency.com/notes/x-video-ads-for-ai-startups/)
- X ad specs: "15 seconds or less is recommended. Up to 2:20 is supported."; videos under 60 seconds loop — as quoted by [sizewright.com, 20 Oct 2026](https://sizewright.com/ad-specs/x)
- X's then head of product called portrait the ideal format and said X would stop cropping vertical video in the new immersive player (a later analysis describes him as X's former head of product) — [TechCrunch, 18 Feb 2026](https://techcrunch.com/2026/02/18/x-continues-to-bet-on-vertical-video-with-its-latest-update/)
- X pre-roll guidance says 1:1 always renders square on desktop and mobile and that 1:1 and 9:16 take up more space than 16:9 — as quoted by [bestaivideoagency.com, 16 Oct 2026](https://bestaivideoagency.com/notes/x-video-ads-for-ai-startups/)

**The published ranking code (read directly; file header "last sync 2026-12-04T16:00:31Z")**
- Default scoring weights in `home-mixer/params/param.rs`: like 0.708; reply 5.0; reply between mutual follows boost 15.0; repost 1.0; quote 5.0; share 2.118; share by direct message 5.0; share by copy link 20.0; follow author 4.0; click 0.274; open link 0.2; dwell 0.05; continuous click-dwell time 0.385; continuous dwell time 0.0075; video open 0.0; video quality view 0.0; post-video 0.0; not interested −55.72; report −234.0. Also `MinVideoDurationMs` 10,000 and `CompletionMinVideoDurationMs` 30,000 — [xai-org/x-algorithm](https://github.com/xai-org/x-algorithm)
- The README says weights multiply predicted probabilities of each action (not raw counts), out-of-network posts are discounted, new authors get a boost, and filters include an age filter that removes posts older than 48 hours from the For You candidate set. It also names a transparency tool, "Under the Hood", that shows labels on a post — [xai-org/x-algorithm](https://github.com/xai-org/x-algorithm)
- Independent reading of the code at an October commit: no link-penalty rule, no Premium multiplier and no video-format bonus appear in the code; the mutual-follow reply boost was 20 on 13 July 2026 and was cut to 15 on 24 July 2026 — [meikuio.com, 24 Oct 2026](https://meikuio.com/x-algorithm-2026/)
- Conflict over time: the copy-link share weight was reported as 0.0 in the 12 to 13 November syncs, and I read 20.0 in the 4 December sync, so these weights move from week to week. The same analysis says replies from accounts the viewer does not follow are filtered from For You, the out-of-network factor is 0.75, and X's help page says Premium accounts rank higher in reply threads — [ghostreply.agency, Nov 2026](https://ghostreply.agency/blog/x-algorithm); contradicted on the copy-link weight by [xai-org/x-algorithm](https://github.com/xai-org/x-algorithm)

**Independent studies**
- Buffer, 45 million+ posts: median engagement on X was 3.56% for text, 3.40% for images, 2.96% for video and 2.25% for links — [Buffer, 19 Mar 2026](https://buffer.com/resources/data-best-content-format-social-media/)
- Buffer, 18.8 million posts from 71,000 accounts: link posts from regular (non-Premium) accounts had about 0% median engagement after March 2025; video drew about 0.25% on regular accounts against about 0.85% on Premium; Premium accounts had about 10× the reach — [Buffer, 14 Oct 2025](https://buffer.com/resources/links-on-x/)
- Socialinsider, 3.4 million X posts from January to September 2026: video is the top format for engagement above 10,000 followers and for impressions above 50,000, while GIFs lead for small accounts; its advice is to upload natively, burn in captions and keep cuts tight at around 30 seconds — [Socialinsider, updated 3 Dec 2026](https://www.socialinsider.io/blog/what-to-post-on-social-media/)
- PlayerSells, 1,198,507 original posts from 29 May to 27 August 2026: median views were 22,242 for video, 14,374 for photo, 13,399 for text and 6,281 for a link with no media; within the same account a link costs 16.0% of views and 35.5% of engagement rate; video gives +34.7% views and +90% bookmarks; posts under 71 characters have the highest engagement per view; mentions reduce reach — [PlayerSells, 27 Aug 2026](https://playersells.com/learn/best-time-to-post-on-x-what-the-data-shows)
- Metricool published a 317-million-post study on 2 December 2026, but I extracted no X-specific figures from the press release — [PR Newswire, 2 Dec 2026](https://www.prnewswire.com/news-releases/metricool-analyzes-317-million-social-media-posts-to-reveal-what-drove-performance-in-2026-and-whats-shaping-2027-302954564.html)

### Inferences
- Thirty seconds is twice X's recommended length. Either cut a 15-second version as well, or structure the 30 seconds so the first 3 seconds work alone: the most arresting plant growth plus the name on screen, not a slow fade from black. Since the title "Shekhinah: The Divine Feminine" lands at the end, put a small persistent wordmark or the title text in the opening seconds too, which follows X's "branding in the first 3 seconds" advice.
- Aspect ratio: 9:16 is best for the mobile immersive player, which X is pushing; 1:1 or 4:5 is the safer single file if the desktop timeline matters, because a 9:16 file is reported to show with side bars on the web. If only one file is made, 4:5 (1080×1350) is a reasonable compromise; if two, post 9:16 and keep 1:1 for replies and reposts. This is a judgement, since X publishes no organic reach comparison by ratio.
- Design for muted autoplay: all meaning must be readable without sound, with large burned-in text held long enough to read.
- A 30-second video loops (under 60 seconds), so the last frame should cut cleanly back to the first: ending on the title over the sky and opening on the garden works if the title holds for about 2 seconds and the loop restart is not jarring.
- Post the video natively with short copy (under about 100 characters) and no link in the main post; put the link in the first reply or the profile. The PlayerSells and Buffer figures both show link posts losing reach even though the code has no named link penalty.
- Launch mechanics drawn from the weights: replies and quotes carry about seven times the weight of a like, and replies between mutual follows far more, so asking a question in the copy and answering early replies should help more than chasing likes. The 48-hour age filter means the launch window is two days: pin the post, then re-surface it inside that window with a quote post carrying a different cut or a still, and do not expect the algorithm to push it after that.
- The 30,000 ms completion threshold in the parameters suggests that a video of exactly 30.0 seconds or slightly more is treated as eligible for completion signals, while a 29-second one may not be. The related weights are 0.0 today, so this has no present effect; it costs nothing to make the file 30.0 to 30.5 seconds.
- Premium status of the posting account matters more than any format choice in the Buffer data (about 10× reach, 1080p playback and reply ranking).

### Gaps
- I found no X-published organic (non-ad) best-practice page for 2026 and no X statement on pinning or quote-posting as launch tactics; the advice above is inferred from the ranking code and third-party data.
- No study isolates 9:16 against 1:1 against 16:9 for organic reach on X in 2026.
- No reliable 2026 figure was found for the share of X video views that are muted; X's "most ads play sound-off on mobile" is the only statement.
- The meaning of `MinVideoDurationMs` and `CompletionMinVideoDurationMs` is read from their names, not from documentation.
- Study engagement rates are not comparable with each other (different definitions and samples); they agree in direction only.

## 6. How does X's adult-content and sensitive-media policy apply to drawn historical nudity?

### Takeaway
X's written policy exempts the bathing drawings: "artistic nudity or sexual behavior, including paintings, drawings, sculptures, or statues" is "not considered Adult Content and does not need a content warning". The practical risks are automated classifiers mislabelling the post as sensitive (which hides it from logged-out, under-18 and age-unverified viewers and from some out-of-network surfaces) and X's ads policy, which bars nudity in promoted posts with no art exception that I could find.

### Cited Findings

**Policy text**
- X's Adult Content policy dates from May 2024. Its full text is reproduced in X Corp.'s California terms-of-service report: "Adult Content is any consensually produced and distributed material depicting adult nudity or sexual behavior that is pornographic or intended to cause sexual arousal. This also applies to AI-generated, photographic or animated content such as cartoons, hentai, or anime." — [X Corp. H1 2024 California ToS report, dated 1 Oct 2024](https://oag.ca.gov/sites/default/files/X%20Corp.%20%E2%80%94%C2%A0H1%202024%20California%20TOS%20Report.pdf/X%20Corp.%20%E2%80%94%C2%A0H1%202024%20California%20TOS%20Report.pdf); official page (not openable here): [help.x.com adult content](https://help.x.com/en/rules-and-policies/adult-content)
- A label is required for content showing "visible genitals or anus exposed or focused on or when prominently featured; visible female nipples; fully nude butts" — [X Corp. California ToS report](https://oag.ca.gov/sites/default/files/X%20Corp.%20%E2%80%94%C2%A0H1%202024%20California%20TOS%20Report.pdf/X%20Corp.%20%E2%80%94%C2%A0H1%202024%20California%20TOS%20Report.pdf)
- Exemption: "The following content is not considered Adult Content and does not need a content warning: ... artistic nudity or sexual behavior, including paintings, drawings, sculptures, or statues" — [X Corp. California ToS report](https://oag.ca.gov/sites/default/files/X%20Corp.%20%E2%80%94%C2%A0H1%202024%20California%20TOS%20Report.pdf/X%20Corp.%20%E2%80%94%C2%A0H1%202024%20California%20TOS%20Report.pdf)
- "You can't include Adult Content within areas that are highly visible on X, including in live video, profile pictures, headers, List banners, or Community cover photos"; "Users under 18 or viewers who do not include a birth date on their profile cannot click to view marked content"; "If you continue to fail marking your posts, we will adjust your account settings for you"; appeals are available — [X Corp. California ToS report](https://oag.ca.gov/sites/default/files/X%20Corp.%20%E2%80%94%C2%A0H1%202024%20California%20TOS%20Report.pdf/X%20Corp.%20%E2%80%94%C2%A0H1%202024%20California%20TOS%20Report.pdf)
- A creator-policy guide confirmed on 1 Oct 2026 that the May 2024 text is still the live policy. It gives the settings path (Settings and privacy, Privacy and safety, Your posts, "Mark media you post as containing material that may be sensitive") and the per-post flag with the choices Nudity, Violence or Sensitive; says X "may use automated techniques to label sensitive media"; and says age-assurance rules in the UK, Ireland, the EU and Australia can block labelled media until the viewer's age is established — [SirenCY, 1 Oct 2026](https://www.sirency.com/blog/x-adult-content-policy-for-creators)

**Ads**
- X's ads policy: "X prohibits the promotion of adult sexual content globally", with examples that include "Full and/or partial nudity depiction"; it covers cartoon and computer-generated content and also applies to monetisation — as quoted by [iimagined.ai, read 13 Oct 2026](https://iimagined.ai/blog/onlyfans-advertising-rules); [clikim.com, Nov 2026](https://clikim.com/ai-companion-ad-policies/); official page (not openable here): [business.x.com adult content ads policy](https://business.x.com/en/help/ads-policies/ads-content-policies/adult-or-sexual-products-and-services.html)
- Background on the 2024 policy change and its limits on advertising and monetisation — [Ars Technica, June 2024](https://arstechnica.com/tech-policy/2024/06/x-embraces-adult-content-amid-wave-of-porn-in-bio-bots/); [Social Media + Society, Feb 2025](https://journals.sagepub.com/doi/full/10.1177/20563051251319675)

**How the ranking system treats flagged media (published code, 4 Dec 2026 sync)**
- The repository names adult-media classifiers (`adult-content/`, `pnsfwmedia/` combining image embeddings with account scores, `media-model-proxy/`, `grox/`); visibility filtering returns ALLOW, NOTICE, INTERSTITIAL ("e.g. for adult or graphic media") or DROP; an `OONNsfwSimclustersFilter` removes out-of-network posts from authors flagged for adult content; video-carousel high-risk and medium-risk filters default to on; softer filters for new users and people who do not view such content exist but default to off — [xai-org/x-algorithm](https://github.com/xai-org/x-algorithm)

**Reported cases**
- The Royal Academy's video of a Titian painting was flagged as sensitive on Twitter in March 2020 — [LBC](https://www.lbc.co.uk/article/classic-paintings-banned-on-social-media-nudity-DWyWWK_2/)
- Comics artist Terry Moore reported in December 2023 that X restricted his drawn nude artwork as sensitive and that his appeal went unanswered — [Popverse, Dec 2023](https://www.thepopverse.com/strangers-in-paradises-terry-moore-says-twitter-x-is-censoring-his-artwork)
- On 21 and 22 January 2024 a bug at X labelled many ordinary posts as Sensitive Media — [TechCrunch, 22 Jan 2024](https://techcrunch.com/2024/01/22/x-says-a-bug-caused-numerous-posts-to-be-labeled-as-sensitive-media/)
- An artist's account was banned over implied nudity in a page banner on Twitter, as collected by a campaign that documents art removals — [Don't Delete Art, 2026](https://www.dontdelete.art/free-the-nipple-x-dont-delete-art)

### Inferences
- By the written policy the bathing scene needs no sensitive label: the figures are small 15th-century ink drawings, and drawings are named in the exemption. Marking the post sensitive voluntarily would cut reach (blocked for under-18s, for accounts without a birth date and, in the UK, EU and Australia, for viewers who have not passed an age check), so the better course is not to label it.
- The real exposure is the classifier, not the rule. To lower it: show pools in wide and medium shots with many small figures, not close-ups of single torsos; keep any push-in on faces, crowns, hands and water; do not open on the bath scene or let it be the preview frame; keep the scene short within the 30 seconds.
- Do not use any bath image in the profile picture, header, list banner or community cover, where the policy is stricter and where the one clear ban case occurred.
- Do not plan on paying to promote the cut that contains the bathing scene. The ads policy's "full and/or partial nudity depiction" wording has no stated art exception, so a promoted version should use only the garden and sky scenes or crop the figures to head and shoulders.
- After posting, check the post from a logged-out browser and with the "Under the Hood" tool for a sensitive label; if one appears, appeal citing the artistic-nudity exemption and, as a fallback, repost a cut without figure close-ups.
- The same policy means adding AI-generated or newly drawn nude figures in a more realistic style would move the content away from the "historical drawing" case; staying with the manuscript's own figures keeps it inside the exemption's plain meaning.

### Gaps
- The official help.x.com adult-content page and the business.x.com ads policy were not read directly on 6 Dec 2026. The policy text is taken from X's own filing of October 2024 and a third-party confirmation of October 2026; a change after that date would not be seen here.
- I found no case, for or against, of a museum, library or manuscript account having medieval nude drawings labelled on X in 2025 or 2026, and no data on how often the classifier flags line drawings.
- X does not publish classifier thresholds or state whether an artistic exemption is applied by machine or only on appeal.
- Whether the ads policy has an unwritten tolerance for fine-art nudity (as Meta's does in writing) was not established.

## 7. What notable Voynich animations already exist?

### Takeaway
Several animations of the manuscript's own drawings exist (a 2017 TED-Ed film, Patrick Feaster's turning zodiac rings, a 2009 3D fly-through of the Rosettes, a student title sequence, and in 2026 a widely shared four-minute film made by Claude from the Yale scans), but none found tells a garden-to-baths-to-sky story or uses the Shekhinah framing, so the concept is not taken.

### Cited Findings
- "The Book I Cannot Read": a 4:07 film made on 17 and 18 September 2026 by Claude from a one-line brief by Ethan Mollick; 1920×1080, 30 fps, 7,417 frames painted by a Python program on Skia over 36 Yale folios fetched at 1,600 px wide; narration by a text-to-speech voice; credits the pages as Beinecke MS 408, public domain. It is an argument about the text's statistics, with the pages used mostly as slow pans — [making-of page, 18 Sept 2026](https://the-book-i-cannot-read.netlify.app/); [post on X, 18 Sept 2026](https://x.com/emollick/status/2100767116819325141); [summary](https://meetreference.com/v/book-i-cannot-read-claude-s-4-minute.md)
- An anime-style two-minute remake of that film followed on 24 September 2026 — [post on X, 24 Sept 2026](https://x.com/emollick/status/2103272686570918334); [createmotion.io archive](https://createmotion.io/motions/archive-2103272686570918334/)
- A listing site shows the figure "245,427" beside the film without saying what it measures — [oneshotted.io](https://oneshotted.io/v/voynich-manuscript-explainer-movie)
- Ethan Mollick used Runway Gen-3 on 3 July 2024 to turn famous artworks, the Voynich Manuscript among them, into first-person "video game" clips — [LinkedIn post, July 2024](https://www.linkedin.com/posts/emollick_i-prompted-ai-to-turn-various-famous-works-activity-7214087436790853632-YnK6)
- TED-Ed, "The world's most mysterious book" by Stephen Bax (published 25 May 2017), directed by Lisa LaBracio: it "mixes paper cut out stop motion with After Effects animation that sets into motion high resolution scans of the artwork" — [Lisa LaBracio](https://www.lisalabra.com/ted-ed-the-voynich-manuscript); [TED-Ed lesson](https://ed.ted.com/lessons/the-world-s-most-mysterious-book-stephen-bax); [YouTube](https://www.youtube.com/watch?v=8NS4CbBJQ84)
- Patrick Feaster animated the rings of nymphs on the zodiac pages as if they were frames of a moving picture (for example the inner rings of f70r and f72v) — [precinemahistory.com](https://precinemahistory.com/chapter-three/); [f72v ring animation](https://precinemahistory.com/chapter-three/voynich-manuscript-the-inner-ring-of-72v-animation-patrick-feaster/)
- Rich SantaColoma built a 3D model of the Rosettes foldout in 2009 with a fly-by video that he says had over 45,000 views by February 2021 and was used in a Travel Channel documentary — [proto57 blog, 28 Feb 2021](https://proto57.wordpress.com/2021/02/28/the-voynich-manuscript-in-3d/)
- Ignacio Osorio made a title sequence for a fictitious film by redrawing elements of the Rosettes page by hand and animating them — [Ignacio Osorio](http://ignacioosorio.work/voynich-manuscript)
- A 15-second After Effects "diorama" (1920×1080) cuts drawings from the pages and floats them round a portrait of Wilfrid Voynich, set to "Danse Macabre" — [Lantern Light Design Co., 21 Sept 2022](https://www.lanternlightdesignco.com/voynuch-manuscript-diorama/)
- Miljohn Ruperto and Ulrik Heltoft's "Voynich Botanical Studies" modelled the plants in computer graphics and printed them as photographs (2014 Whitney Biennial); these are stills, not animation — [Whitney Museum](https://whitney.org/exhibitions/2014-biennial/miljohn-ruperto)
- A 2026 AI-video short by the account maya.creates.history tells the manuscript's story with photoreal AI scenes instead of the manuscript's drawings — [alici.ai analysis, 5 Apr 2026](https://alici.ai/formulas/media/maya-creates-history/4203c14d-3eb3-51e5-8434-d64e953e0703-voynich-manuscript-ai-video-tutorial)

### Inferences
- The closest precedent in technique is the TED-Ed film (cut-out animation of the real scans) and in audience is the September 2026 Claude film, which shows that a Voynich video built from Yale scans can travel on X. Its 1,600-px fetches were enough for full-page pans at 1080p, which supports using native-size Yale images when zooming further.
- Feaster's ring animations suggest a ready device for scene 3: turning each zodiac ring so the nymphs appear to walk round the emblem.
- A promo that grows a garden, fills the pools and raises the zodiac into a sky would be new among the works found, and the Shekhinah title has no precedent in them.

### Gaps
- No systematic search of YouTube, TikTok, Instagram or X for AI image-to-video Voynich reels with view counts was completed, so popular short clips from 2024 to 2026 may be missing.
- View and engagement figures for the September 2026 film on X were not retrieved (X pages are not readable from here).
- I did not watch any of these videos; descriptions come from the makers' pages and transcripts.
