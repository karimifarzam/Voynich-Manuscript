import type { Editor, JSONContent } from '@tiptap/core';
import type { PageFont } from '../domain/types';
import { toMarkdown } from '../editor/markdown';

const FONT_STACKS: Record<PageFont, string> = {
  serif: 'Georgia, "Times New Roman", serif',
  sans: 'system-ui, -apple-system, "Segoe UI", Helvetica, Arial, sans-serif',
  mono: 'ui-monospace, "SF Mono", Menlo, Consolas, monospace',
};

function escapeHtml(text: string): string {
  return text.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
}

async function asDataAddress(src: string): Promise<string | null> {
  try {
    const blob = await (await fetch(src)).blob();
    return await new Promise((done, fail) => {
      const reader = new FileReader();
      reader.onload = () => done(String(reader.result));
      reader.onerror = () => fail(reader.error);
      reader.readAsDataURL(blob);
    });
  } catch {
    return null;
  }
}

/** The document as Markdown, with its title as the top heading. */
export function exportMarkdown(editor: Editor, title: string): string {
  const body = toMarkdown(editor);
  return `${title ? `# ${title}\n\n` : ''}${body}\n`;
}

/**
 * The document as one web page that opens anywhere: its own small style sheet,
 * pictures carried inside the file, and footnotes numbered and linked both ways.
 */
export async function exportHtml(editor: Editor, title: string, font: PageFont): Promise<string> {
  const parsed = new DOMParser().parseFromString(`<article>${editor.getHTML()}</article>`, 'text/html');
  const article = parsed.body.firstElementChild as HTMLElement;

  const notes: string[] = [];
  for (const marker of article.querySelectorAll('sup[data-footnote]')) {
    notes.push(marker.getAttribute('data-footnote') ?? '');
    const number = notes.length;
    const link = parsed.createElement('a');
    link.href = `#fn-${number}`;
    link.id = `fnref-${number}`;
    link.textContent = String(number);
    const sup = parsed.createElement('sup');
    sup.append(link);
    marker.replaceWith(sup);
  }

  for (const element of article.querySelectorAll('[class], [contenteditable], [data-id], colgroup')) {
    if (element.tagName === 'COLGROUP') element.remove();
    element.removeAttribute('class');
    element.removeAttribute('contenteditable');
    element.removeAttribute('data-id');
  }

  for (const image of article.querySelectorAll('img')) {
    const src = image.getAttribute('src') ?? '';
    if (src.startsWith('data:') || /^https?:/.test(src)) continue;
    const address = await asDataAddress(src);
    if (address) image.setAttribute('src', address);
  }

  const noteList = notes.length
    ? `\n<hr>\n<ol class="notes">\n${notes.map((text, index) => `<li id="fn-${index + 1}">${escapeHtml(text)} <a href="#fnref-${index + 1}" aria-label="Back to text">↩</a></li>`).join('\n')}\n</ol>`
    : '';

  return `<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>${escapeHtml(title || 'Untitled')}</title>
<style>
  body { font: 18px/1.65 ${FONT_STACKS[font]}; color: #1b1f1d; background: #fff; max-width: 42rem; margin: 3rem auto; padding: 0 1.25rem; }
  h1, h2, h3 { line-height: 1.25; margin: 2em 0 0.5em; text-wrap: balance; }
  h1 { font-size: 2em; margin-top: 0; } h2 { font-size: 1.45em; } h3 { font-size: 1.2em; }
  blockquote { margin: 1.2em 0; padding-left: 1em; border-left: 3px solid #b4bcb8; color: #49524e; }
  img { max-width: 100%; height: auto; display: block; margin: 1.5em auto; }
  pre { background: #f1f3f2; padding: 0.9em 1em; overflow-x: auto; font-size: 0.85em; border-radius: 6px; }
  code { font-family: ui-monospace, Menlo, Consolas, monospace; font-size: 0.9em; }
  table { border-collapse: collapse; width: 100%; margin: 1.5em 0; }
  th, td { border: 1px solid #c9d0cc; padding: 0.4em 0.6em; text-align: left; vertical-align: top; }
  th { background: #eef1ef; }
  ul[data-type="taskList"] { list-style: none; padding-left: 0; }
  ul[data-type="taskList"] li { display: flex; gap: 0.5em; }
  ul[data-type="taskList"] li > div > p { margin: 0; }
  a { color: #1f6f5c; }
  sup a { text-decoration: none; }
  hr { border: 0; border-top: 1px solid #c9d0cc; margin: 2.5em 0; }
  .notes { font-size: 0.85em; color: #49524e; }
  @media (prefers-color-scheme: dark) {
    body { background: #15191a; color: #e3e8e5; }
    blockquote, .notes { color: #a9b3af; } blockquote, hr, th, td { border-color: #3a4441; }
    pre, th { background: #20262a; } a { color: #5cc0a4; }
  }
</style>
</head>
<body>
${title ? `<h1>${escapeHtml(title)}</h1>\n` : ''}${article.innerHTML}${noteList}
</body>
</html>
`;
}

function textOf(node: JSONContent, notes: string[]): string {
  if (node.type === 'text') return node.text ?? '';
  if (node.type === 'hardBreak') return '\n';
  if (node.type === 'footnote') {
    notes.push(String(node.attrs?.text ?? ''));
    return `[${notes.length}]`;
  }
  return (node.content ?? []).map((child) => textOf(child, notes)).join('');
}

function textBlocks(nodes: JSONContent[], notes: string[], indent = ''): string[] {
  const out: string[] = [];
  for (const node of nodes) {
    if (node.type === 'bulletList' || node.type === 'orderedList' || node.type === 'taskList') {
      const lines: string[] = [];
      (node.content ?? []).forEach((item, index) => {
        const mark = node.type === 'orderedList' ? `${index + 1}. ` : node.type === 'taskList' ? (item.attrs?.checked ? '[x] ' : '[ ] ') : '- ';
        const inner = textBlocks(item.content ?? [], notes, `${indent}  `);
        lines.push(`${indent}${mark}${(inner[0] ?? '').trimStart()}`, ...inner.slice(1));
      });
      out.push(lines.join('\n'));
    } else if (node.type === 'blockquote') {
      out.push(...textBlocks(node.content ?? [], notes, `${indent}> `));
    } else if (node.type === 'horizontalRule') {
      out.push(`${indent}* * *`);
    } else if (node.type === 'image') {
      out.push(`${indent}[Picture${node.attrs?.alt ? `: ${node.attrs.alt}` : ''}]`);
    } else if (node.type === 'table') {
      out.push((node.content ?? []).map((row) => indent + (row.content ?? []).map((cell) => textOf(cell, notes).trim()).join('\t')).join('\n'));
    } else {
      const text = textOf(node, notes);
      if (text.trim()) out.push(indent + text.split('\n').join(`\n${indent}`));
    }
  }
  return out;
}

/** The document's words alone, with lists, quotations and footnotes kept readable. */
export function exportText(title: string, content: JSONContent): string {
  const notes: string[] = [];
  const body = textBlocks(content.content ?? [], notes).join('\n\n');
  const tail = notes.length ? `\n\n${notes.map((text, index) => `[${index + 1}] ${text}`).join('\n')}` : '';
  return `${title ? `${title}\n\n` : ''}${body}${tail}\n`;
}
