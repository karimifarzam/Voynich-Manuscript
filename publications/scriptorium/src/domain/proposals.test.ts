import { describe, expect, it } from 'vitest';
import { parseReply } from './proposals';

describe('parseReply', () => {
  it('returns prose alone when there are no blocks', () => {
    const { segments, proposals } = parseReply('The claim is in section 2.\n\nSee note 8.');
    expect(proposals).toEqual([]);
    expect(segments).toEqual([{ type: 'text', text: 'The claim is in section 2.\n\nSee note 8.' }]);
  });

  it('reads edits, inserts and comments in order, with prose between', () => {
    const reply = [
      'Two things.',
      '<edit>\n<find>nobody can read</find>\n<replace>no one has read</replace>\n<why>Tighter.</why>\n</edit>',
      'And:',
      '<comment><quote>102 calfskin leaves</quote><note>Give the source for the count.</note></comment>',
      '<insert><text>A new closing line.</text></insert>',
    ].join('\n\n');
    const { segments, proposals } = parseReply(reply);
    expect(proposals).toEqual([
      { kind: 'edit', find: 'nobody can read', text: 'no one has read', note: 'Tighter.' },
      { kind: 'comment', find: '102 calfskin leaves', text: '', note: 'Give the source for the count.' },
      { kind: 'insert', find: '', text: 'A new closing line.', note: '' },
    ]);
    expect(segments.map((segment) => segment.type)).toEqual(['text', 'proposal', 'text', 'proposal', 'proposal']);
  });

  it('lets an edit leave out <find> to mean the attached passage', () => {
    const { proposals } = parseReply('<edit><replace>Shorter.</replace></edit>');
    expect(proposals[0]).toMatchObject({ kind: 'edit', find: '', text: 'Shorter.' });
  });

  it('drops a block that has nothing to apply', () => {
    const { segments, proposals } = parseReply('Before <edit><find>x</find></edit> after');
    expect(proposals).toEqual([]);
    expect(segments).toEqual([
      { type: 'text', text: 'Before' },
      { type: 'text', text: 'after' },
    ]);
  });

  it('holds back an unfinished block while the reply is arriving', () => {
    const { segments, proposals } = parseReply('Here is a tighter version.\n\n<edit>\n<find>nobody can', true);
    expect(proposals).toEqual([]);
    expect(segments).toEqual([{ type: 'text', text: 'Here is a tighter version.' }, { type: 'pending' }]);
  });

  it('hides a half-typed tag at the very end while arriving', () => {
    expect(parseReply('Almost there <ed', true).segments).toEqual([{ type: 'text', text: 'Almost there' }]);
    expect(parseReply('Use a < b here', true).segments).toEqual([{ type: 'text', text: 'Use a < b here' }]);
  });

  it('keeps finished blocks while a later one is still open', () => {
    const reply = '<comment><quote>a</quote><note>b</note></comment>\n<edit><find>c';
    const { segments, proposals } = parseReply(reply, true);
    expect(proposals).toHaveLength(1);
    expect(segments.map((segment) => segment.type)).toEqual(['proposal', 'pending']);
  });
});
