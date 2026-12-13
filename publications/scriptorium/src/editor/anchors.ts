import { Extension } from '@tiptap/core';
import type { EditorState, Transaction } from '@tiptap/pm/state';
import { Plugin, PluginKey } from '@tiptap/pm/state';
import { Decoration, DecorationSet } from '@tiptap/pm/view';

/**
 * Anchors mark passages the conversation with Claude refers to. An anchor moves with
 * its text as the draft is edited around it, so "replace the passage I asked about"
 * still knows where that passage is a minute and twenty keystrokes later.
 *
 *   quote  the passage attached to the question being written, underlined so it can be seen
 *   held   the passage of a question already asked; still tracked, no longer drawn
 *   flash  a passage being pointed out; set, then removed after a moment
 */
export type AnchorKind = 'quote' | 'held' | 'flash';

type AnchorMeta =
  | { add: { id: string; from: number; to: number; kind: AnchorKind } }
  | { remove: string[] }
  | { clear: true };

export const anchorsKey = new PluginKey<DecorationSet>('anchors');

export function addAnchor(tr: Transaction, id: string, from: number, to: number, kind: AnchorKind): Transaction {
  return tr.setMeta(anchorsKey, { add: { id, from, to, kind } } satisfies AnchorMeta);
}

export function removeAnchors(tr: Transaction, ids: string[]): Transaction {
  return tr.setMeta(anchorsKey, { remove: ids } satisfies AnchorMeta);
}

export function clearAnchors(tr: Transaction): Transaction {
  return tr.setMeta(anchorsKey, { clear: true } satisfies AnchorMeta);
}

/** Where an anchor's passage is now, or `null` once its text has been deleted. */
export function anchorRange(state: EditorState, id: string): { from: number; to: number } | null {
  const found = anchorsKey.getState(state)?.find(undefined, undefined, (spec) => spec.id === id) ?? [];
  if (!found.length) return null;
  return { from: Math.min(...found.map((d) => d.from)), to: Math.max(...found.map((d) => d.to)) };
}

export const Anchors = Extension.create({
  name: 'anchors',

  addProseMirrorPlugins() {
    return [
      new Plugin<DecorationSet>({
        key: anchorsKey,
        state: {
          init: () => DecorationSet.empty,
          apply(tr, set) {
            let next = set.map(tr.mapping, tr.doc);
            const meta = tr.getMeta(anchorsKey) as AnchorMeta | undefined;
            if (!meta) return next;
            if ('clear' in meta) return DecorationSet.empty;
            if ('remove' in meta) {
              return next.remove(next.find(undefined, undefined, (spec) => meta.remove.includes(spec.id)));
            }
            const { id, from, to, kind } = meta.add;
            next = next.remove(next.find(undefined, undefined, (spec) => spec.id === id));
            if (to <= from) return next;
            return next.add(tr.doc, [Decoration.inline(from, to, { class: `anchor anchor-${kind}` }, { id, kind })]);
          },
        },
        props: {
          decorations: (state) => anchorsKey.getState(state),
        },
      }),
    ];
  },
});
