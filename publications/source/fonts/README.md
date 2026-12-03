# Typefaces for the visual guide

The visual guide is set in Inter and JetBrains Mono. The files are kept here so that the guide typesets identically offline. Both families may be redistributed with their licences.

| File | Family and source | Licence |
|---|---|---|
| `Inter-*.ttf`, `InterDisplay-SemiBold.ttf` | Inter 4.1, static TrueType files from the official release archive `Inter-4.1.zip`, folder `extras/ttf` ([rsms/inter](https://github.com/rsms/inter/releases/tag/v4.1)) | SIL Open Font License 1.1, [LICENSE-Inter.txt](LICENSE-Inter.txt) |
| `JetBrainsMono-Regular.ttf` | JetBrains Mono, as packaged by Debian `fonts-jetbrains-mono` ([JetBrains/JetBrainsMono](https://github.com/JetBrains/JetBrainsMono)) | Apache License 2.0 as recorded by the package, [LICENSE-JetBrainsMono.txt](LICENSE-JetBrainsMono.txt) |

TrueType outlines matter: Chromium embeds them as subset TrueType fonts, while the CFF-flavoured OpenType files of some system packages become Type 3 glyphs in the PDF.
