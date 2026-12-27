// Turns the research report on the evidence for and against the hypothesis into the reference the writing desk shows beside
// the draft: one JSON file with the report's Markdown and any numbered notes, and the
// pictures it uses copied to public/reference/.
//
// The Markdown file stays the only source of the text. Run by `npm run reference`,
// which `npm run dev` and `npm run build` call first.
import { cpSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { basename, dirname, join, posix, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const here = dirname(fileURLToPath(import.meta.url));
const repo = resolve(here, '../../..');
const sourcePath = 'research/reports/jewish-mystical-handbook-evidence.md';
const sourceDir = posix.dirname(sourcePath);
const publicRepo = 'https://github.com/karimifarzam/Voynich-Manuscript/blob/main/';

/** Repository-relative links become links to the public repository. */
function absolute(target) {
  if (/^(https?:|#)/.test(target)) return target;
  const [path, anchor] = target.split('#');
  return publicRepo + posix.normalize(posix.join(sourceDir, path)) + (anchor ? '#' + anchor : '');
}

function relink(markdown) {
  return markdown.replace(/(?<!!)\[([^\]]+)\]\(([^)\s]+)\)/g, (_, text, target) => `[${text}](${absolute(target)})`);
}

const text = readFileSync(join(repo, sourcePath), 'utf8');
const [bodyPart, notesPart = ''] = text.split(/^## Sources\s*$/m);

// Pictures: copy each one and point the Markdown at the copy.
const outImages = resolve(here, '../public/reference');
mkdirSync(outImages, { recursive: true });
let body = bodyPart.replace(/!\[([^\]]*)\]\(([^)\s]+)\)/g, (_, alt, target) => {
  const name = basename(target);
  cpSync(join(repo, sourceDir, target), join(outImages, name));
  return `![${alt}](reference/${name})`;
});

// Note markers: <sup>[7](#n7)</sup> becomes [^7], which the reader draws as a button.
body = relink(body.replace(/<sup>\[(\d+)\]\(#n\1\)<\/sup>/g, '[^$1]')).trim();

const notes = [];
for (const line of notesPart.split('\n')) {
  const match = line.match(/^(\d+)\.\s+<a id="n\d+"><\/a>(.*)$/);
  if (match) notes.push({ number: Number(match[1]), markdown: relink(match[2].trim()) });
}

const title = (body.match(/^# (.+)$/m) || [, 'Reference'])[1];
const subtitle = (body.match(/^\*(.+)\*$/m) || [, ''])[1];
const sections = [...body.matchAll(/^## (.+)$/gm)].map((m) => m[1]);
const words = body.replace(/[#*>\[\]()!]/g, ' ').split(/\s+/).filter(Boolean).length;

const out = resolve(here, '../src/generated');
mkdirSync(out, { recursive: true });
writeFileSync(
  join(out, 'reference.json'),
  JSON.stringify({ id: 'evidence-report', title, subtitle, sourcePath, sections, words, markdown: body, notes }, null, 1),
);
console.log(`reference: “${title}”, ${words} words, ${sections.length} sections, ${notes.length} notes`);
