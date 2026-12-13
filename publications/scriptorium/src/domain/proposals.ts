import type { ProposalKind } from './types';

/** A change block as Claude wrote it, before the app attaches state to it. */
export interface ParsedProposal {
  kind: ProposalKind;
  find: string;
  text: string;
  note: string;
}

/** A reply cut into the pieces the conversation draws, in order. */
export type ReplySegment =
  | { type: 'text'; text: string }
  | { type: 'proposal'; index: number }
  /** A change block Claude has started writing and not yet closed. */
  | { type: 'pending' };

const BLOCK = /<(edit|insert|comment)>([\s\S]*?)<\/\1>/g;
const OPEN_BLOCK = /<(edit|insert|comment)>(?![\s\S]*<\/\1>)[\s\S]*$/;
const PARTIAL_TAG = /<\/?[a-z]{0,8}$/;

function child(body: string, tag: string): string {
  const match = body.match(new RegExp(`<${tag}>([\\s\\S]*?)</${tag}>`));
  return match ? match[1].trim() : '';
}

function parseBlock(kind: ProposalKind, body: string): ParsedProposal | null {
  if (kind === 'edit') {
    const text = child(body, 'replace');
    return text ? { kind, find: child(body, 'find'), text, note: child(body, 'why') } : null;
  }
  if (kind === 'insert') {
    const text = child(body, 'text');
    return text ? { kind, find: child(body, 'after'), text, note: child(body, 'why') } : null;
  }
  const find = child(body, 'quote');
  const note = child(body, 'note');
  return find && note ? { kind, find, text: '', note } : null;
}

/**
 * Split a reply into prose and change blocks. While the reply is still arriving
 * (`streaming`), a block that has been opened but not closed is held back and shown
 * as pending, so half-written tags never reach the screen.
 */
export function parseReply(reply: string, streaming = false): { segments: ReplySegment[]; proposals: ParsedProposal[] } {
  let text = reply;
  let pending = false;
  if (streaming) {
    const open = text.match(OPEN_BLOCK);
    if (open && open.index !== undefined) {
      text = text.slice(0, open.index);
      pending = true;
    } else {
      text = text.replace(PARTIAL_TAG, '');
    }
  }

  const segments: ReplySegment[] = [];
  const proposals: ParsedProposal[] = [];
  const pushText = (piece: string) => {
    const trimmed = piece.trim();
    if (trimmed) segments.push({ type: 'text', text: trimmed });
  };

  let last = 0;
  for (const match of text.matchAll(BLOCK)) {
    pushText(text.slice(last, match.index));
    last = (match.index ?? 0) + match[0].length;
    const parsed = parseBlock(match[1] as ProposalKind, match[2]);
    if (parsed) {
      segments.push({ type: 'proposal', index: proposals.length });
      proposals.push(parsed);
    }
  }
  pushText(text.slice(last));
  if (pending) segments.push({ type: 'pending' });
  return { segments, proposals };
}
