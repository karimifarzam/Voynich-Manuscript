import type { Editor } from '@tiptap/core';
import { useEditorState } from '@tiptap/react';
import { CaseSensitive, ChevronDown, ChevronUp, X } from 'lucide-react';
import { useEffect, useRef, useState } from 'react';
import { IconButton } from '../shell/ui';
import { searchKey } from './search';

/** Find and replace, docked at the top of the page. */
export function FindBar({ editor, onClose }: { editor: Editor; onClose(): void }) {
  const [query, setQuery] = useState(() => {
    const { from, to } = editor.state.selection;
    const selected = editor.state.doc.textBetween(from, to, ' ');
    return selected.length <= 80 ? selected : '';
  });
  const [replacement, setReplacement] = useState('');
  const [caseSensitive, setCaseSensitive] = useState(false);
  const input = useRef<HTMLInputElement>(null);
  const search = useEditorState({
    editor,
    selector: ({ editor: e }) => {
      const state = searchKey.getState(e.state);
      return { count: state?.matches.length ?? 0, current: state?.current ?? -1 };
    },
  });

  useEffect(() => {
    input.current?.focus();
    input.current?.select();
    return () => {
      if (!editor.isDestroyed) editor.commands.clearSearch();
    };
  }, [editor]);

  useEffect(() => {
    editor.commands.setSearch(query, caseSensitive);
  }, [editor, query, caseSensitive]);

  // Bring the match in focus into view whenever it changes.
  useEffect(() => {
    const match = searchKey.getState(editor.state)?.matches[search.current];
    if (!match) return;
    const node = editor.view.domAtPos(match.from).node;
    (node instanceof Element ? node : node.parentElement)?.scrollIntoView({ block: 'center' });
  }, [editor, search.current, search.count]);

  const close = () => {
    onClose();
    editor.commands.focus();
  };

  return (
    <div
      className="find-bar"
      role="search"
      onKeyDown={(event) => {
        if (event.key === 'Escape') close();
      }}
    >
      <div className="find-row">
        <input
          ref={input}
          id="find-query"
          type="text"
          placeholder="Find in page"
          aria-label="Find"
          value={query}
          onChange={(event) => setQuery(event.target.value)}
          onKeyDown={(event) => {
            if (event.key === 'Enter') editor.commands.stepSearch(event.shiftKey ? -1 : 1);
          }}
        />
        <span className="find-count" aria-live="polite">
          {query ? (search.count ? `${search.current + 1} of ${search.count}` : 'No results') : ''}
        </span>
        <IconButton label="Match case" active={caseSensitive} onClick={() => setCaseSensitive((value) => !value)}>
          <CaseSensitive size={16} />
        </IconButton>
        <IconButton label="Previous (Shift+Enter)" disabled={!search.count} onClick={() => editor.commands.stepSearch(-1)}>
          <ChevronUp size={16} />
        </IconButton>
        <IconButton label="Next (Enter)" disabled={!search.count} onClick={() => editor.commands.stepSearch(1)}>
          <ChevronDown size={16} />
        </IconButton>
        <IconButton label="Close (Esc)" onClick={close}>
          <X size={16} />
        </IconButton>
      </div>
      <div className="find-row">
        <input
          id="find-replacement"
          type="text"
          placeholder="Replace with"
          aria-label="Replace with"
          value={replacement}
          onChange={(event) => setReplacement(event.target.value)}
          onKeyDown={(event) => {
            if (event.key === 'Enter') editor.commands.replaceMatch(replacement);
          }}
        />
        <button type="button" className="button" disabled={!search.count} onClick={() => editor.commands.replaceMatch(replacement)}>
          Replace
        </button>
        <button type="button" className="button" disabled={!search.count} onClick={() => editor.commands.replaceAllMatches(replacement)}>
          All
        </button>
      </div>
    </div>
  );
}
