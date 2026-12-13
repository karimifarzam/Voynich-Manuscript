/**
 * Finding a quoted passage in the draft.
 *
 * Claude refers to the draft by quoting it. The quote rarely matches byte for byte:
 * the draft has curly quotes where the quote has straight ones, a footnote marker sits
 * in the middle of the sentence, or the quote carries Markdown emphasis. So both sides
 * are reduced to the same plain form before comparing, and each plain character keeps
 * a pointer back to where it sits in the document.
 */

/** A run of text with a document position for each character. */
export interface TextRun {
  text: string;
  /** Document position of the first character. */
  pos: number;
}

export interface TextIndex {
  /** The document's text in plain form, blocks joined by single spaces. */
  text: string;
  /** For each character of `text`, its position in the document. */
  positions: number[];
}

export interface Range {
  from: number;
  to: number;
}

const FOLD: Record<string, string> = {
  '‘': "'",
  '’': "'",
  '‚': "'",
  '“': '"',
  '”': '"',
  '„': '"',
  '–': '-',
  '—': '-',
  '‑': '-',
  '…': '...',
  ' ': ' ',
  ' ': ' ',
};

function fold(char: string): string {
  return FOLD[char] ?? char.toLowerCase();
}

/**
 * Build the plain-text index of a document from its text runs. `blocks` is a list of
 * blocks, each a list of runs in order; inline objects that are not text are left out
 * by the caller, so a sentence reads straight through a footnote marker.
 */
export function buildIndex(blocks: TextRun[][]): TextIndex {
  let text = '';
  const positions: number[] = [];
  const push = (char: string, pos: number) => {
    for (const folded of fold(char)) {
      if (/\s/.test(folded)) {
        if (text.endsWith(' ') || text === '') continue;
        text += ' ';
      } else {
        text += folded;
      }
      positions.push(pos);
    }
  };
  for (const runs of blocks) {
    if (!runs.length) continue;
    for (const run of runs) {
      let offset = 0;
      for (const char of run.text) {
        push(char, run.pos + offset);
        offset += char.length;
      }
    }
    // A block boundary reads as one space, placed at the last character before it.
    if (positions.length) push(' ', positions[positions.length - 1]);
  }
  return { text, positions };
}

/** Reduce a quotation to the plain form used by the index, dropping Markdown markers. */
export function plainQuote(quote: string): string {
  let text = quote
    .replace(/\[\^[^\]]*\]/g, '') // footnote markers
    .replace(/!?\[([^\]]*)\]\([^)]*\)/g, '$1') // links and images keep their text
    .replace(/^\s{0,3}(#{1,6}|>|[-*+]|\d+[.)])\s+/gm, '') // heading, quote and list prefixes
    .replace(/(\*\*|__|~~|`)/g, '')
    .replace(/(^|[\s(])[*_](?=\S)/g, '$1')
    .replace(/(?<=\S)[*_](?=$|[\s).,;:!?])/g, '')
    .replace(/\\([\\`*_{}[\]()#+\-.!>~|])/g, '$1');
  let out = '';
  for (const char of text) {
    for (const folded of fold(char)) {
      if (/\s/.test(folded)) {
        if (!out.endsWith(' ') && out !== '') out += ' ';
      } else {
        out += folded;
      }
    }
  }
  return out.trim();
}

/** Shortest piece of a quote worth matching on its own when the whole quote is not found. */
const MIN_PIECE = 16;

/**
 * Locate `quote` in the index. Tries the whole quote first. Failing that, it finds the
 * longest opening and closing pieces that do occur and accepts the span between them
 * when it is about as long as the quote, which absorbs a small difference in the middle.
 */
export function locate(index: TextIndex, quote: string): Range | null {
  const needle = plainQuote(quote);
  if (!needle) return null;
  const toRange = (start: number, end: number): Range => ({
    from: index.positions[start],
    to: index.positions[end - 1] + 1,
  });

  const exact = index.text.indexOf(needle);
  if (exact !== -1) return toRange(exact, exact + needle.length);
  if (needle.length < MIN_PIECE * 2) return null;

  for (let head = Math.floor(needle.length / 2); head >= MIN_PIECE; head = Math.floor(head * 0.8)) {
    const start = index.text.indexOf(needle.slice(0, head));
    if (start === -1) continue;
    for (let tail = Math.floor(needle.length / 2); tail >= MIN_PIECE; tail = Math.floor(tail * 0.8)) {
      const piece = needle.slice(needle.length - tail);
      const found = index.text.indexOf(piece, start + head);
      if (found === -1) continue;
      const end = found + piece.length;
      const span = end - start;
      if (span >= needle.length * 0.6 && span <= needle.length * 1.6) return toRange(start, end);
    }
  }
  return null;
}
