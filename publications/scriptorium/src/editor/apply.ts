import type { Editor, JSONContent } from '@tiptap/core';
import { locate, type Range } from '../domain/locate';
import type { Proposal } from '../domain/types';
import { addAnchor, anchorRange, removeAnchors } from './anchors';
import { fromMarkdown, indexDocument } from './markdown';

const FLASH_ID = 'flash';
const FLASH_MS = 2200;
let flashTimer: ReturnType<typeof setTimeout> | undefined;

/** Where the passage a proposal refers to is right now, or `null` if it is gone. */
export function findPassage(editor: Editor, proposal: Pick<Proposal, 'find' | 'anchorId'>): Range | null {
  if (!proposal.find && proposal.anchorId) return anchorRange(editor.state, proposal.anchorId);
  if (!proposal.find) return null;
  return locate(indexDocument(editor.state.doc), proposal.find) ?? (proposal.anchorId ? anchorRange(editor.state, proposal.anchorId) : null);
}

/** Scroll a passage into view and light it up for a moment. */
export function flash(editor: Editor, range: Range): void {
  clearTimeout(flashTimer);
  editor.view.dispatch(addAnchor(editor.state.tr, FLASH_ID, range.from, range.to, 'flash'));
  const start = editor.view.domAtPos(range.from).node;
  const element = start instanceof Element ? start : start.parentElement;
  element?.scrollIntoView({ block: 'center', behavior: 'smooth' });
  flashTimer = setTimeout(() => {
    if (!editor.isDestroyed) editor.view.dispatch(removeAnchors(editor.state.tr, [FLASH_ID]));
  }, FLASH_MS);
}

/** Point out the passage a proposal is about. Returns false when it can no longer be found. */
export function showPassage(editor: Editor, proposal: Pick<Proposal, 'find' | 'anchorId'>): boolean {
  const range = findPassage(editor, proposal);
  if (!range) return false;
  flash(editor, range);
  return true;
}

function blocksOf(editor: Editor, markdown: string): JSONContent[] {
  return fromMarkdown(editor, markdown).content ?? [];
}

/**
 * Carry out a proposed change. Returns false when the passage it refers to is no
 * longer in the draft, in which case nothing is changed. Each change is one undo step.
 */
export function applyProposal(editor: Editor, proposal: Proposal): boolean {
  const { doc } = editor.state;
  const blocks = blocksOf(editor, proposal.text);
  if (!blocks.length) return false;

  if (proposal.kind === 'edit') {
    const range = findPassage(editor, proposal);
    if (!range) return false;
    const from = doc.resolve(range.from);
    const to = doc.resolve(range.to);
    // A one-paragraph rewrite inside one block goes in as running text, so a heading
    // stays a heading and a list item stays a list item.
    const inline = from.sameParent(to) && from.parent.isTextblock && blocks.length === 1 && blocks[0].type === 'paragraph';
    const content = inline ? (blocks[0].content ?? []) : blocks;
    editor.chain().focus().insertContentAt(range, content, { updateSelection: true }).run();
    flash(editor, { from: range.from, to: editor.state.selection.to });
    return true;
  }

  if (proposal.kind === 'insert') {
    let at: number;
    let replaceEmpty: Range | null = null;
    if (proposal.find) {
      const range = findPassage(editor, proposal);
      if (!range) return false;
      const end = doc.resolve(range.to);
      at = end.after(end.depth);
    } else {
      const head = editor.state.selection.$to;
      if (head.parent.isTextblock && head.parent.content.size === 0 && head.depth === 1) {
        replaceEmpty = { from: head.before(1), to: head.after(1) };
        at = replaceEmpty.from;
      } else {
        at = head.depth >= 1 ? head.after(1) : doc.content.size;
      }
    }
    editor.chain().focus().insertContentAt(replaceEmpty ?? at, blocks, { updateSelection: true }).run();
    flash(editor, { from: at, to: Math.max(editor.state.selection.to, at + 1) });
    return true;
  }

  return false;
}
