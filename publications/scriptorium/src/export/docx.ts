import type { JSONContent } from '@tiptap/core';
import {
  AlignmentType,
  BorderStyle,
  Document,
  ExternalHyperlink,
  FootnoteReferenceRun,
  HeadingLevel,
  ImageRun,
  type IParagraphOptions,
  type IRunOptions,
  LevelFormat,
  LineRuleType,
  Packer,
  Paragraph,
  type ParagraphChild,
  ShadingType,
  Table,
  TableCell,
  TableRow,
  TextRun,
  WidthType,
} from 'docx';
import type { PageFont } from '../domain/types';

export interface DocxOptions {
  font: PageFont;
  /** Line spacing as a multiple of single spacing. */
  spacing: 1 | 1.5 | 2;
}

interface Picture {
  data: Uint8Array;
  type: 'jpg' | 'png' | 'gif';
  width: number;
  height: number;
}

interface Context {
  notes: Record<string, { children: Paragraph[] }>;
  noteCount: number;
  listCount: number;
  pictures: Map<string, Picture | null>;
}

/** Where a block sits: how far it is indented and whether it is inside a quotation. */
interface Frame {
  indent: number;
  quote: boolean;
}

const FONTS: Record<PageFont, string> = { serif: 'Times New Roman', sans: 'Calibri', mono: 'Courier New' };
const MONO = 'Consolas';
const PAGE_WIDTH_PX = 624; // 6.5 inches of text on a Letter or A4 page with one-inch margins
const HEADINGS = [HeadingLevel.HEADING_1, HeadingLevel.HEADING_2, HeadingLevel.HEADING_3] as const;

function walk(node: JSONContent, visit: (node: JSONContent) => void): void {
  visit(node);
  for (const child of node.content ?? []) walk(child, visit);
}

/** A colour as the six hex digits Word wants, whatever CSS form it was stored in. */
function hex(value: unknown, onWhite = false): string | undefined {
  if (typeof value !== 'string' || !value) return undefined;
  const short = /^#([0-9a-f])([0-9a-f])([0-9a-f])$/i.exec(value);
  if (short) return (short[1] + short[1] + short[2] + short[2] + short[3] + short[3]).toUpperCase();
  const long = /^#([0-9a-f]{6})$/i.exec(value);
  if (long) return long[1].toUpperCase();
  const rgb = /^rgba?\(\s*(\d+)[,\s]+(\d+)[,\s]+(\d+)(?:[,/\s]+([\d.]+))?\s*\)$/i.exec(value);
  if (!rgb) return undefined;
  const alpha = onWhite && rgb[4] !== undefined ? Number(rgb[4]) : 1;
  // Word has no see-through highlighter, so a translucent colour is mixed with the white page.
  return [rgb[1], rgb[2], rgb[3]]
    .map((part) => Math.round(Number(part) * alpha + 255 * (1 - alpha)).toString(16).padStart(2, '0'))
    .join('')
    .toUpperCase();
}

function dataAddressToBlob(address: string): Blob {
  const [head, body] = address.split(',', 2);
  const type = /^data:([^;,]+)/.exec(head)?.[1] ?? 'application/octet-stream';
  const bytes = Uint8Array.from(atob(body), (char) => char.charCodeAt(0));
  return new Blob([bytes], { type });
}

async function loadPicture(src: string): Promise<Picture | null> {
  try {
    let blob = src.startsWith('data:') ? dataAddressToBlob(src) : await (await fetch(src)).blob();
    const bitmap = await createImageBitmap(blob);
    const { width, height } = bitmap;
    const known: Record<string, Picture['type']> = { 'image/jpeg': 'jpg', 'image/png': 'png', 'image/gif': 'gif' };
    let type: Picture['type'] | undefined = known[blob.type];
    if (!type) {
      // Word cannot read WebP, so such a picture is redrawn as PNG.
      const canvas = document.createElement('canvas');
      canvas.width = width;
      canvas.height = height;
      canvas.getContext('2d')?.drawImage(bitmap, 0, 0);
      const redrawn = await new Promise<Blob | null>((done) => canvas.toBlob(done, 'image/png'));
      if (!redrawn) return null;
      blob = redrawn;
      type = 'png';
    }
    bitmap.close();
    return { data: new Uint8Array(await blob.arrayBuffer()), type, width, height };
  } catch {
    return null;
  }
}

function inline(nodes: JSONContent[] | undefined, context: Context, base: IRunOptions = {}): ParagraphChild[] {
  const children: ParagraphChild[] = [];
  for (const node of nodes ?? []) {
    if (node.type === 'hardBreak') {
      children.push(new TextRun({ ...base, break: 1 }));
    } else if (node.type === 'footnote') {
      const number = ++context.noteCount;
      context.notes[String(number)] = { children: [new Paragraph({ children: [new TextRun(String(node.attrs?.text ?? ''))] })] };
      children.push(new FootnoteReferenceRun(number));
    } else if (node.type === 'text') {
      const options: { -readonly [K in keyof IRunOptions]: IRunOptions[K] } = { ...base, text: node.text ?? '' };
      let link = '';
      for (const mark of node.marks ?? []) {
        if (mark.type === 'bold') options.bold = true;
        else if (mark.type === 'italic') options.italics = true;
        else if (mark.type === 'underline') options.underline = {};
        else if (mark.type === 'strike') options.strike = true;
        else if (mark.type === 'subscript') options.subScript = true;
        else if (mark.type === 'superscript') options.superScript = true;
        else if (mark.type === 'code') {
          options.font = MONO;
          options.shading = { type: ShadingType.CLEAR, fill: 'ECEFED', color: 'auto' };
        } else if (mark.type === 'textStyle') {
          options.color = hex(mark.attrs?.color) ?? options.color;
        } else if (mark.type === 'highlight') {
          options.shading = { type: ShadingType.CLEAR, fill: hex(mark.attrs?.color, true) ?? 'FFF1A6', color: 'auto' };
        } else if (mark.type === 'link' && typeof mark.attrs?.href === 'string') {
          link = mark.attrs.href;
        }
      }
      if (link) children.push(new ExternalHyperlink({ link, children: [new TextRun({ ...options, style: 'Hyperlink' })] }));
      else children.push(new TextRun(options));
    }
  }
  return children;
}

function alignment(value: unknown): IParagraphOptions['alignment'] {
  if (value === 'center') return AlignmentType.CENTER;
  if (value === 'right') return AlignmentType.RIGHT;
  if (value === 'justify') return AlignmentType.JUSTIFIED;
  return undefined;
}

function framed(frame: Frame, extra: IParagraphOptions = {}): IParagraphOptions {
  const left = frame.indent + (frame.quote ? 540 : 0);
  return {
    ...(left ? { indent: { left } } : {}),
    ...(frame.quote ? { border: { left: { style: BorderStyle.SINGLE, size: 12, color: 'A9B3AF', space: 10 } } } : {}),
    ...extra,
  };
}

function listItems(list: JSONContent, context: Context, frame: Frame, level: number): (Paragraph | Table)[] {
  const out: (Paragraph | Table)[] = [];
  const ordered = list.type === 'orderedList';
  const instance = ordered ? ++context.listCount : 0;
  for (const item of list.content ?? []) {
    let first = true;
    for (const child of item.content ?? []) {
      if (child.type === 'bulletList' || child.type === 'orderedList' || child.type === 'taskList') {
        out.push(...listItems(child, context, frame, level + 1));
      } else if (child.type === 'paragraph' && first) {
        first = false;
        if (list.type === 'taskList') {
          const box = new TextRun({ text: item.attrs?.checked ? '☑ ' : '☐ ' });
          const hanging = 360;
          out.push(new Paragraph({ children: [box, ...inline(child.content, context)], indent: { left: frame.indent + 360 * (level + 1), hanging } }));
        } else if (ordered) {
          out.push(new Paragraph({ children: inline(child.content, context), numbering: { reference: 'numbered', level: Math.min(level, 5), instance } }));
        } else {
          out.push(new Paragraph({ children: inline(child.content, context), bullet: { level: Math.min(level, 5) } }));
        }
      } else {
        out.push(...blocks([child], context, { ...frame, indent: frame.indent + 720 * (level + 1) }));
      }
    }
  }
  return out;
}

function table(node: JSONContent, context: Context): Table {
  const rows = (node.content ?? []).map(
    (row) =>
      new TableRow({
        children: (row.content ?? []).map((cell) => {
          const header = cell.type === 'tableHeader';
          const content = blocks(cell.content ?? [], context, { indent: 0, quote: false }, header ? { bold: true } : {});
          return new TableCell({
            children: content.length ? content : [new Paragraph({})],
            columnSpan: Number(cell.attrs?.colspan) > 1 ? Number(cell.attrs?.colspan) : undefined,
            rowSpan: Number(cell.attrs?.rowspan) > 1 ? Number(cell.attrs?.rowspan) : undefined,
            shading: header ? { type: ShadingType.CLEAR, fill: 'EEF1EF', color: 'auto' } : undefined,
            margins: { top: 60, bottom: 60, left: 100, right: 100 },
          });
        }),
      }),
  );
  return new Table({ rows, width: { size: 100, type: WidthType.PERCENTAGE } });
}

function blocks(nodes: JSONContent[], context: Context, frame: Frame, run: IRunOptions = {}): (Paragraph | Table)[] {
  const out: (Paragraph | Table)[] = [];
  for (const node of nodes) {
    switch (node.type) {
      case 'paragraph':
        out.push(new Paragraph(framed(frame, { children: inline(node.content, context, run), alignment: alignment(node.attrs?.textAlign) })));
        break;
      case 'heading':
        out.push(
          new Paragraph(
            framed(frame, {
              children: inline(node.content, context, run),
              heading: HEADINGS[Math.min(Math.max(Number(node.attrs?.level) || 1, 1), 3) - 1],
              alignment: alignment(node.attrs?.textAlign),
            }),
          ),
        );
        break;
      case 'bulletList':
      case 'orderedList':
      case 'taskList':
        out.push(...listItems(node, context, frame, 0));
        break;
      case 'blockquote':
        out.push(...blocks(node.content ?? [], context, { ...frame, quote: true }, run));
        break;
      case 'codeBlock': {
        const lines = (node.content ?? []).map((child) => child.text ?? '').join('').split('\n');
        out.push(
          new Paragraph(
            framed(frame, {
              children: lines.map((line, index) => new TextRun({ text: line, font: MONO, size: 20, break: index ? 1 : undefined })),
              shading: { type: ShadingType.CLEAR, fill: 'F1F3F2', color: 'auto' },
              spacing: { line: 276, lineRule: LineRuleType.AUTO },
            }),
          ),
        );
        break;
      }
      case 'horizontalRule':
        out.push(new Paragraph({ border: { bottom: { style: BorderStyle.SINGLE, size: 6, color: 'B4BCB8', space: 1 } } }));
        break;
      case 'image': {
        const picture = context.pictures.get(String(node.attrs?.src ?? ''));
        if (picture) {
          const scale = Math.min(1, PAGE_WIDTH_PX / picture.width);
          out.push(
            new Paragraph({
              alignment: AlignmentType.CENTER,
              children: [
                new ImageRun({
                  data: picture.data,
                  type: picture.type,
                  transformation: { width: Math.round(picture.width * scale), height: Math.round(picture.height * scale) },
                  altText: node.attrs?.alt ? { name: String(node.attrs.alt), description: String(node.attrs.alt), title: String(node.attrs.alt) } : undefined,
                }),
              ],
            }),
          );
        } else {
          out.push(new Paragraph({ children: [new TextRun({ text: `[Picture${node.attrs?.alt ? `: ${node.attrs.alt}` : ''}]`, italics: true })] }));
        }
        break;
      }
      case 'table':
        out.push(table(node, context));
        // Word joins two tables that touch, and needs a paragraph after a table that ends a cell or the page.
        out.push(new Paragraph({}));
        break;
      default:
        if (node.content) out.push(...blocks(node.content, context, frame, run));
    }
  }
  return out;
}

/** The document as a Word file: real headings, lists, footnotes, tables and pictures, not a picture of the page. */
export async function toDocx(title: string, content: JSONContent, options: DocxOptions): Promise<Blob> {
  const sources = new Set<string>();
  walk(content, (node) => {
    if (node.type === 'image' && node.attrs?.src) sources.add(String(node.attrs.src));
  });
  const pictures = new Map<string, Picture | null>();
  await Promise.all([...sources].map(async (src) => pictures.set(src, await loadPicture(src))));

  const context: Context = { notes: {}, noteCount: 0, listCount: 0, pictures };
  const body = blocks(content.content ?? [], context, { indent: 0, quote: false });
  const font = FONTS[options.font];
  const heading = (size: number, before: number) => ({
    run: { font, size, bold: true, color: '1B1F1D' },
    paragraph: { spacing: { before, after: 120, line: 276, lineRule: LineRuleType.AUTO }, keepNext: true },
  });

  const document = new Document({
    creator: 'Scriptorium',
    title: title || 'Untitled',
    styles: {
      default: {
        document: {
          run: { font, size: 24 },
          paragraph: { spacing: { line: Math.round(240 * options.spacing), lineRule: LineRuleType.AUTO, after: options.spacing === 2 ? 0 : 160 } },
        },
        title: { run: { font, size: 44, bold: true, color: '1B1F1D' }, paragraph: { spacing: { after: 240, line: 276, lineRule: LineRuleType.AUTO } } },
        heading1: heading(34, 360),
        heading2: heading(28, 300),
        heading3: heading(24, 240),
      },
    },
    numbering: {
      config: [
        {
          reference: 'numbered',
          levels: [0, 1, 2, 3, 4, 5].map((level) => ({
            level,
            format: [LevelFormat.DECIMAL, LevelFormat.LOWER_LETTER, LevelFormat.LOWER_ROMAN][level % 3],
            text: `%${level + 1}.`,
            alignment: AlignmentType.START,
            style: { paragraph: { indent: { left: 720 * (level + 1), hanging: 360 } } },
          })),
        },
      ],
    },
    footnotes: context.notes,
    sections: [
      {
        properties: { page: { margin: { top: 1440, right: 1440, bottom: 1440, left: 1440 } } },
        children: [...(title ? [new Paragraph({ heading: HeadingLevel.TITLE, children: [new TextRun(title)] })] : []), ...body],
      },
    ],
  });
  return Packer.toBlob(document);
}
