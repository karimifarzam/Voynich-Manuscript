import type { Editor, JSONContent } from '@tiptap/core';
import type { Node as ProseMirrorNode } from '@tiptap/pm/model';
import { buildIndex, type TextIndex, type TextRun } from '../domain/locate';

function walk(node: JSONContent, visit: (node: JSONContent) => void): void {
  visit(node);
  for (const child of node.content ?? []) walk(child, visit);
}

/** The footnote texts of a document, in the order their markers appear. */
export function footnotesOf(content: JSONContent): string[] {
  const notes: string[] = [];
  walk(content, (node) => {
    if (node.type === 'footnote') notes.push(String(node.attrs?.text ?? ''));
  });
  return notes;
}

/**
 * The document as Markdown, with footnotes written the usual way: `[^1]` in the text
 * and `[^1]: …` in a list at the end.
 */
export function toMarkdown(editor: Editor, content: JSONContent = editor.getJSON()): string {
  const copy = structuredClone(content);
  const notes: string[] = [];
  walk(copy, (node) => {
    if (node.type !== 'footnote') return;
    notes.push(String(node.attrs?.text ?? ''));
    node.attrs = { ...node.attrs, number: notes.length };
  });
  const body = (editor.markdown?.serialize(copy) ?? editor.getText()).trim();
  if (!notes.length) return body;
  return `${body}\n\n${notes.map((text, index) => `[^${index + 1}]: ${text.replace(/\s*\n\s*/g, ' ')}`).join('\n')}`;
}

function escapeAttribute(value: string): string {
  return value.replace(/&/g, '&amp;').replace(/"/g, '&quot;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
}

/**
 * Parse Markdown into editor content. Footnote definitions (`[^1]: …`) are folded
 * into their markers, so pasted or imported Markdown keeps its notes.
 */
export function fromMarkdown(editor: Editor, markdown: string): JSONContent {
  const definitions = new Map<string, string>();
  const withoutDefinitions = markdown.replace(/^\[\^([^\]]+)\]:[ \t]*(.*)$/gm, (_, key: string, text: string) => {
    definitions.set(key, text.trim());
    return '';
  });
  const prepared = withoutDefinitions.replace(/\[\^([^\]]+)\]/g, (whole, key: string) =>
    definitions.has(key) ? `<sup data-footnote="${escapeAttribute(definitions.get(key) ?? '')}"></sup>` : whole,
  );
  const parsed = editor.markdown?.parse(prepared);
  if (parsed?.content?.length) return parsed;
  return {
    type: 'doc',
    content: markdown
      .split(/\n{2,}/)
      .filter((block) => block.trim())
      .map((block) => ({ type: 'paragraph', content: [{ type: 'text', text: block.trim() }] })),
  };
}

/** The plain-text index used to find quoted passages in the document. */
export function indexDocument(doc: ProseMirrorNode): TextIndex {
  const blocks: TextRun[][] = [];
  doc.descendants((node, pos) => {
    if (!node.isTextblock) return true;
    const runs: TextRun[] = [];
    node.forEach((child, offset) => {
      if (child.isText && child.text) runs.push({ text: child.text, pos: pos + 1 + offset });
      else if (child.type.name === 'hardBreak') runs.push({ text: ' ', pos: pos + 1 + offset });
    });
    blocks.push(runs);
    return false;
  });
  return buildIndex(blocks);
}

/** The document's words as plain text, one block per paragraph. */
export function plainText(doc: ProseMirrorNode): string {
  return doc.textBetween(0, doc.content.size, '\n\n', '');
}
