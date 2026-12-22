import { Extension } from '@tiptap/core';
import type { Node as ProseMirrorNode } from '@tiptap/pm/model';
import { Plugin, PluginKey } from '@tiptap/pm/state';
import { Decoration, DecorationSet } from '@tiptap/pm/view';

export interface SearchState {
  query: string;
  caseSensitive: boolean;
  matches: { from: number; to: number }[];
  /** Index of the highlighted match, or -1 when there is none. */
  current: number;
}

type SearchMeta = { set: { query: string; caseSensitive: boolean } } | { step: 1 | -1 } | { clear: true };

declare module '@tiptap/core' {
  interface Commands<ReturnType> {
    search: {
      setSearch: (query: string, caseSensitive?: boolean) => ReturnType;
      stepSearch: (direction: 1 | -1) => ReturnType;
      clearSearch: () => ReturnType;
      replaceMatch: (replacement: string) => ReturnType;
      replaceAllMatches: (replacement: string) => ReturnType;
    };
  }
}

export const searchKey = new PluginKey<SearchState>('search');

const EMPTY: SearchState = { query: '', caseSensitive: false, matches: [], current: -1 };

/** Every occurrence of `query` inside a single text block. Matches never span blocks. */
function findMatches(doc: ProseMirrorNode, query: string, caseSensitive: boolean) {
  const matches: { from: number; to: number }[] = [];
  if (!query) return matches;
  const needle = caseSensitive ? query : query.toLowerCase();
  doc.descendants((node, pos) => {
    if (!node.isTextblock) return true;
    // Inline objects count as one position each; the placeholder keeps offsets aligned.
    const raw = node.textBetween(0, node.content.size, undefined, '￼');
    const text = caseSensitive ? raw : raw.toLowerCase();
    for (let at = text.indexOf(needle); at !== -1; at = text.indexOf(needle, at + needle.length)) {
      matches.push({ from: pos + 1 + at, to: pos + 1 + at + needle.length });
    }
    return false;
  });
  return matches;
}

/** Find and replace: highlights every match and tracks the one in focus. */
export const Search = Extension.create({
  name: 'search',

  addCommands() {
    return {
      setSearch:
        (query, caseSensitive = false) =>
        ({ tr, dispatch }) => {
          dispatch?.(tr.setMeta(searchKey, { set: { query, caseSensitive } } satisfies SearchMeta));
          return true;
        },
      stepSearch:
        (direction) =>
        ({ tr, dispatch }) => {
          dispatch?.(tr.setMeta(searchKey, { step: direction } satisfies SearchMeta));
          return true;
        },
      clearSearch:
        () =>
        ({ tr, dispatch }) => {
          dispatch?.(tr.setMeta(searchKey, { clear: true } satisfies SearchMeta));
          return true;
        },
      replaceMatch:
        (replacement) =>
        ({ state, tr, dispatch }) => {
          const search = searchKey.getState(state);
          const match = search?.matches[search.current];
          if (!match) return false;
          if (dispatch) {
            if (replacement) tr.insertText(replacement, match.from, match.to);
            else tr.delete(match.from, match.to);
            dispatch(tr);
          }
          return true;
        },
      replaceAllMatches:
        (replacement) =>
        ({ state, tr, dispatch }) => {
          const search = searchKey.getState(state);
          if (!search?.matches.length) return false;
          if (dispatch) {
            // Last match first, so earlier positions stay valid.
            for (const match of [...search.matches].reverse()) {
              if (replacement) tr.insertText(replacement, match.from, match.to);
              else tr.delete(match.from, match.to);
            }
            dispatch(tr);
          }
          return true;
        },
    };
  },

  addProseMirrorPlugins() {
    return [
      new Plugin<SearchState>({
        key: searchKey,
        state: {
          init: () => EMPTY,
          apply(tr, previous) {
            const meta = tr.getMeta(searchKey) as SearchMeta | undefined;
            if (meta && 'clear' in meta) return EMPTY;
            if (meta && 'set' in meta) {
              const matches = findMatches(tr.doc, meta.set.query, meta.set.caseSensitive);
              // Start from the first match at or after the cursor.
              const cursor = tr.selection.from;
              const next = matches.findIndex((match) => match.to >= cursor);
              return { ...meta.set, matches, current: matches.length ? Math.max(next, 0) : -1 };
            }
            if (meta && 'step' in meta) {
              const count = previous.matches.length;
              if (!count) return previous;
              return { ...previous, current: (previous.current + meta.step + count) % count };
            }
            if (!tr.docChanged || !previous.query) return previous;
            const matches = findMatches(tr.doc, previous.query, previous.caseSensitive);
            return { ...previous, matches, current: matches.length ? Math.min(Math.max(previous.current, 0), matches.length - 1) : -1 };
          },
        },
        props: {
          decorations(state) {
            const search = searchKey.getState(state);
            if (!search?.matches.length) return null;
            return DecorationSet.create(
              state.doc,
              search.matches.map((match, index) =>
                Decoration.inline(match.from, match.to, {
                  class: index === search.current ? 'search-match search-match-current' : 'search-match',
                }),
              ),
            );
          },
        },
      }),
    ];
  },
});
