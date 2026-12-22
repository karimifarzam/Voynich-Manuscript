import { describe, expect, it } from 'vitest';
import { buildIndex, locate, plainQuote } from './locate';

/** One paragraph per string, positioned the way ProseMirror would: +1 to enter each block. */
function indexOf(paragraphs: string[]) {
  let pos = 0;
  const blocks = paragraphs.map((text) => {
    const run = [{ text, pos: pos + 1 }];
    pos += text.length + 2;
    return run;
  });
  return buildIndex(blocks);
}

describe('locate', () => {
  const draft = ['There is a small book in a library at Yale that nobody can read.', 'Its 102 calfskin leaves carry plants that no botanist has “securely” named — wheels of stars, and women bathing in green pools.'];
  const index = indexOf(draft);

  it('finds an exact passage and returns document positions', () => {
    const range = locate(index, 'a library at Yale');
    expect(range).not.toBeNull();
    expect(draft[0].slice(range!.from - 1, range!.to - 1)).toBe('a library at Yale');
  });

  it('matches straight quotes and hyphens against curly quotes and dashes', () => {
    const range = locate(index, 'has "securely" named - wheels');
    expect(range).not.toBeNull();
    const offset = draft[0].length + 2;
    expect(draft[1].slice(range!.from - 1 - offset, range!.to - 1 - offset)).toBe('has “securely” named — wheels');
  });

  it('ignores Markdown markers in the quotation', () => {
    expect(locate(index, 'a **small** book in a *library*')).not.toBeNull();
    expect(plainQuote('## The [idea](https://example.com)[^3]')).toBe('the idea');
  });

  it('finds a passage that runs across two paragraphs', () => {
    const range = locate(index, 'nobody can read. Its 102 calfskin leaves');
    expect(range).not.toBeNull();
    expect(range!.from).toBeLessThan(draft[0].length);
    expect(range!.to).toBeGreaterThan(draft[0].length + 2);
  });

  it('accepts a quotation that differs a little in the middle', () => {
    const range = locate(index, 'Its 102 calfskin leaves carry plants which no botanist has "securely" named');
    expect(range).not.toBeNull();
  });

  it('returns null for text that is not in the draft', () => {
    expect(locate(index, 'The manuscript was written in Latin by a monk.')).toBeNull();
    expect(locate(index, '')).toBeNull();
  });
});
