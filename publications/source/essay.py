"""Typeset the hypothesis essay as a web page.

The text lives in research/hypothesis/essay.md. This program turns that one file into
a self-contained page fragment (title, styles and content, without an outer <html>
wrapper) and copies the pictures it uses beside it.

Run from the repository root:
    python publications/source/essay.py
The page is written to build/essay/a-book-for-the-bride.html with its images in build/essay/img/.
"""
import html
import posixpath
import re
import shutil
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / 'research' / 'hypothesis' / 'essay.md'
OUT = ROOT / 'build' / 'essay'
REPO = 'https://github.com/karimifarzam/Voynich-Manuscript/blob/main/'
CHIPS = {'Observed': 'seen', 'Measured': 'seen', 'Suggestive': 'lead', 'Not yet found': 'open',
         'Tested, and failed': 'fail'}


def link(target):
    """Repository-relative links become links to the public repository."""
    if target.startswith(('http://', 'https://', '#')):
        return target
    path, _, anchor = target.partition('#')
    resolved = posixpath.normpath(posixpath.join('research/hypothesis', path))
    return REPO + resolved + ('#' + anchor if anchor else '')


SEEN = set()


def reference(match):
    """A numbered source link; only its first use carries the anchor the source list links back to."""
    number = match[1]
    anchor = '' if number in SEEN else f' id="r{number}"'
    SEEN.add(number)
    return f'<sup><a class="fn" href="#n{number}"{anchor}>{number}</a></sup>'


def inline(text):
    text = re.sub(r'<sup>\[(\d+)\]\(#n\1\)</sup>', '\x00\\1\x00', text)
    text = html.escape(text, quote=False)
    text = re.sub('\x00(\\d+)\x00', reference, text)
    text = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', lambda m: f'<a href="{link(m[2])}">{m[1]}</a>', text)
    text = re.sub(r'\*\*([^*]+)\*\*', r'<strong>\1</strong>', text)
    return re.sub(r'\*([^*]+)\*', r'<em>\1</em>', text)


def picture(alt, source):
    name = Path(source).name
    (OUT / 'img').mkdir(parents=True, exist_ok=True)
    with Image.open((SOURCE.parent / source).resolve()) as im:
        im = im.convert('RGB')
        im.thumbnail((1500, 1500), Image.Resampling.LANCZOS)
        im.save(OUT / 'img' / name, quality=84, optimize=True)
        width, height = im.size
    shape = 'plate' if name.endswith('-plate.jpg') else 'wide' if width / height > 1.6 else 'tall' if width / height < .9 else 'mid'
    return (f'<figure class="{shape}"><img src="img/{name}" alt="{html.escape(alt)}" width="{width}" '
            f'height="{height}"><figcaption>{html.escape(alt)}</figcaption></figure>')


def table(lines):
    rows = [[c.strip() for c in line.strip().strip('|').split('|')] for line in lines]
    body = ''
    for claim, status in rows[2:]:
        body += (f'<tr><td>{inline(claim)}</td><td><span class="chip {CHIPS.get(status, "open")}">'
                 f'{inline(status)}</span></td></tr>')
    return f'<div class="scroll"><table><tbody>{body}</tbody></table></div>'


def convert(text):
    total = len(re.findall(r'^## \d\. ', text, re.M))
    body, notes = text.split('## Sources', 1)
    blocks = [b.strip() for b in re.split(r'\n\s*\n', body) if b.strip()]
    title = blocks.pop(0).lstrip('# ').strip()
    dek = blocks.pop(0).strip('*')
    hero = re.fullmatch(r'!\[([^\]]*)\]\(([^)]+)\)', blocks.pop(0))
    parts, closing = [], False
    for block in blocks:
        image = re.fullmatch(r'!\[([^\]]*)\]\(([^)]+)\)', block)
        if block.startswith('<a id='):
            continue
        if block == '---':
            closing = True
        elif image:
            parts.append(picture(image[1], image[2]))
        elif block.startswith('## '):
            heading = block[3:]
            number = re.match(r'(\d)\. (.+)', heading)
            slug = re.sub(r'[^a-z0-9]+', '-', heading.lower()).strip('-')
            if number:
                parts.append(f'<h2 id="{slug}"><span class="no">Evidence {number[1]} of {total}</span>{inline(number[2])}</h2>')
            else:
                parts.append(f'<h2 id="{slug}">{inline(heading)}</h2>')
        elif block.startswith('>'):
            quote = ' '.join(line.lstrip('> ') for line in block.splitlines())
            parts.append(f'<blockquote><p>{inline(quote)}</p></blockquote>')
        elif block.startswith('|'):
            parts.append(table(block.splitlines()))
        else:
            cls = ' class="coda"' if closing else ''
            parts.append(f'<p{cls}>{inline(" ".join(block.splitlines()))}</p>')
    items = ''
    for number, note in re.findall(r'^(\d+)\. <a id="n\d+"></a>(.+)$', notes, re.M):
        items += f'<li id="n{number}">{inline(note)} <a class="back" href="#r{number}" aria-label="Back to the text">↩</a></li>'
    return title, dek, picture(hero[1], hero[2]), '\n'.join(parts), items


PAGE = '''<title>The Voynich Manuscript</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Inter+Tight:wght@600&family=Newsreader:ital,opsz,wght@0,6..72,400;0,6..72,500;1,6..72,400&display=swap">
<style>
/* One reading column of about 66 characters; pictures and the score table step outside it. */
:root {
  --bg: #ffffff; --fg: #1d1d1f; --soft: #424245; --muted: #6e6e73; --rule: #e3e3e8; --surface: #f5f5f7;
  --accent: #5E5CE6; --link: #4745c9;
  --seen-fg: #1E7B36; --seen-bg: #E4F5E9; --lead-fg: #A85B00; --lead-bg: #FDF1DD;
  --open-fg: #5F6368; --open-bg: #EEEEF0; --fail-fg: #C0362C; --fail-bg: #FCE9E7;
  --display: "Inter Tight", "Inter", -apple-system, "Helvetica Neue", Arial, sans-serif;
  --text: "Newsreader", "Iowan Old Style", Georgia, "Times New Roman", serif;
  --ui: "Inter", -apple-system, "Helvetica Neue", Arial, sans-serif;
}
@media (prefers-color-scheme: dark) {
  :root:not([data-theme="light"]) {
    --bg: #0b0b0d; --fg: #f5f5f7; --soft: #d2d2d7; --muted: #a1a1a6; --rule: #2c2c2e; --surface: #1c1c1e;
    --accent: #9B99FF; --link: #b3b1ff;
    --seen-fg: #6BE08F; --seen-bg: #173322; --lead-fg: #FFC466; --lead-bg: #3a2a10;
    --open-fg: #C7C7CC; --open-bg: #2c2c2e; --fail-fg: #FF8A80; --fail-bg: #3a1c19; color-scheme: dark;
  }
}
:root[data-theme="dark"] {
  --bg: #0b0b0d; --fg: #f5f5f7; --soft: #d2d2d7; --muted: #a1a1a6; --rule: #2c2c2e; --surface: #1c1c1e;
  --accent: #9B99FF; --link: #b3b1ff;
  --seen-fg: #6BE08F; --seen-bg: #173322; --lead-fg: #FFC466; --lead-bg: #3a2a10;
  --open-fg: #C7C7CC; --open-bg: #2c2c2e; --fail-fg: #FF8A80; --fail-bg: #3a1c19; color-scheme: dark;
}
* { box-sizing: border-box; }
body { background: var(--bg); color: var(--fg); font-family: var(--text); font-size: 1.25rem; line-height: 1.62;
  -webkit-font-smoothing: antialiased; text-rendering: optimizeLegibility; }
.wrap { padding-left: max(20px, env(safe-area-inset-left, 0px)); padding-right: max(20px, env(safe-area-inset-right, 0px));
  padding-block: 3.5rem 5rem; }
.col { max-width: 41rem; margin-inline: auto; }
.col > * { margin: 0; }
.col > * + * { margin-top: 1.35em; }
a { color: var(--link); text-decoration-thickness: 1px; text-underline-offset: 3px; }
a:focus-visible { outline: 2px solid var(--accent); outline-offset: 2px; border-radius: 3px; }
.eyebrow { font-family: var(--ui); font-size: .8125rem; font-weight: 600; color: var(--accent); letter-spacing: .01em; }
.head { max-width: 60rem; margin-inline: auto; }
.head > * { margin: 0; }
h1 { font-family: var(--display); font-weight: 600; font-size: clamp(2.5rem, 7.4vw, 5.25rem); line-height: 1.02; letter-spacing: -.035em;
  text-wrap: balance; margin-top: .6rem !important; }
.dek { font-family: var(--ui); font-size: clamp(1.15rem, 2.4vw, 1.5rem); line-height: 1.4; color: var(--muted); letter-spacing: -.012em;
  text-wrap: pretty; margin-top: 1.1rem !important; }
.by { font-family: var(--ui); font-size: .8125rem; color: var(--muted); margin-top: 1.2rem !important; }
h2 { font-family: var(--display); font-weight: 600; font-size: clamp(1.7rem, 4.4vw, 2.3rem); line-height: 1.12; letter-spacing: -.025em;
  text-wrap: balance; margin-top: 3.2rem !important; scroll-margin-top: 1.5rem; }
h2 .no { display: block; font-family: var(--ui); font-size: .8125rem; font-weight: 600; letter-spacing: .01em; color: var(--accent);
  margin-bottom: .55rem; }
h2 + p, h2 + blockquote { margin-top: 1rem !important; }
p { text-wrap: pretty; }
strong { font-weight: 500; font-family: var(--ui); font-size: .94em; letter-spacing: -.01em; }
sup { line-height: 0; }
.fn { font-family: var(--ui); font-size: .68em; font-weight: 500; text-decoration: none; padding: 0 .12em; color: var(--accent); }
.col > figure { margin-inline: auto; margin-top: 2.4rem !important; margin-bottom: 2.4rem !important; }
figure img { display: block; width: 100%; height: auto; max-width: 100%; border-radius: 14px; background: var(--surface); }
.col > figure.wide { max-width: 60rem; width: calc(100% + min(19rem, max(0px, 100vw - 44rem))); margin-left: 50%; transform: translateX(-50%); }
figure.mid { max-width: 34rem; }
figure.tall { max-width: 26rem; }
figure.plate img { border-radius: 16px; box-shadow: 0 0 0 1px var(--rule); background: #fff; }
figcaption { font-family: var(--ui); font-size: .8125rem; line-height: 1.45; color: var(--muted); margin-top: .7rem; }
blockquote { margin-top: 1.8rem !important; margin-bottom: 1.8rem !important; padding-left: 1.4rem; border-left: 0; }
blockquote p { font-style: italic; font-size: 1.22em; line-height: 1.42; color: var(--fg); margin: 0; }
.scroll { overflow-x: auto; margin-top: 1.4rem !important; }
table { width: 100%; border-collapse: collapse; font-family: var(--ui); font-size: .95rem; line-height: 1.4; }
td { padding: .7rem .75rem .7rem 0; border-bottom: 1px solid var(--rule); vertical-align: middle; color: var(--soft); }
tr:first-child td { border-top: 1px solid var(--rule); }
td:last-child { text-align: right; padding-right: 0; white-space: nowrap; }
.chip { display: inline-block; font-size: .75rem; font-weight: 600; line-height: 1; padding: .42rem .65rem; border-radius: 2rem; }
.chip.seen { color: var(--seen-fg); background: var(--seen-bg); }
.chip.lead { color: var(--lead-fg); background: var(--lead-bg); }
.chip.open { color: var(--open-fg); background: var(--open-bg); }
.chip.fail { color: var(--fail-fg); background: var(--fail-bg); }
.coda { font-family: var(--ui); font-size: .95rem; line-height: 1.55; color: var(--muted); border-top: 1px solid var(--rule);
  padding-top: 1.6rem; margin-top: 3rem !important; }
.sources { max-width: 41rem; margin: 3.5rem auto 0; }
.sources h2 { font-size: 1.25rem; letter-spacing: -.015em; margin: 0 0 1rem !important; }
.sources ol { margin: 0; padding-left: 1.6rem; font-family: var(--ui); font-size: .875rem; line-height: 1.55; color: var(--muted); }
.sources li { margin-top: .7rem; padding-left: .2rem; overflow-wrap: anywhere; scroll-margin-top: 1.5rem; }
.sources li:target { color: var(--fg); }
.sources em { font-style: italic; }
.back { text-decoration: none; margin-left: .25rem; }
@media (max-width: 30rem) { body { font-size: 1.125rem; } .wrap { padding-block: 2.2rem 4rem; } blockquote { padding-left: 1rem; } }
@media (prefers-reduced-motion: no-preference) { html { scroll-behavior: smooth; } }
</style>
<main class="wrap">
<header class="head">
<div class="eyebrow">Essay</div>
<h1>@@TITLE@@</h1>
<p class="dek">@@DEK@@</p>
<p class="by">1 December 2026 · About @@MINUTES@@ minutes</p>
</header>
<article class="col">
@@HERO@@
@@BODY@@
</article>
<section class="sources" aria-labelledby="sources-h">
<h2 id="sources-h">Sources</h2>
<ol>@@NOTES@@</ol>
</section>
</main>
'''


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    title, dek, hero, body, notes = convert(SOURCE.read_text(encoding='utf-8'))
    # Reading time at about 230 words a minute, counted on the text without its notes.
    words = len(re.findall(r'[A-Za-z0-9’-]+', re.sub(r'<sup>.*?</sup>|<[^>]+>', ' ', body)))
    page = (PAGE.replace('@@TITLE@@', inline(title)).replace('@@DEK@@', inline(dek)).replace('@@HERO@@', hero)
            .replace('@@BODY@@', body).replace('@@NOTES@@', notes).replace('@@MINUTES@@', str(round(words / 230))))
    target = OUT / 'a-book-for-the-bride.html'
    target.write_text(page, encoding='utf-8')
    print(f'{target.relative_to(ROOT)}: {len(page) // 1024} KB, {len(list((OUT / "img").iterdir()))} images')


if __name__ == '__main__':
    main()
