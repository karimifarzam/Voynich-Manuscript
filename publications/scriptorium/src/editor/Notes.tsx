import type { Editor } from '@tiptap/core';
import { useEditorState } from '@tiptap/react';
import { X } from 'lucide-react';
import { useEffect, useRef } from 'react';
import { IconButton } from '../shell/ui';
import { flash } from './apply';

interface NoteEntry {
  pos: number;
  id: string;
  text: string;
}

function collect(editor: Editor): NoteEntry[] {
  const notes: NoteEntry[] = [];
  editor.state.doc.descendants((node, pos) => {
    if (node.type.name === 'footnote') notes.push({ pos, id: String(node.attrs.id ?? pos), text: String(node.attrs.text ?? '') });
  });
  return notes;
}

function sameNotes(a: NoteEntry[], b: NoteEntry[] | null): boolean {
  return b !== null && a.length === b.length && a.every((note, i) => note.pos === b[i].pos && note.id === b[i].id && note.text === b[i].text);
}

function NoteField({ editor, note, number }: { editor: Editor; note: NoteEntry; number: number }) {
  const field = useRef<HTMLTextAreaElement>(null);

  // Grow with the text, like a line on the page.
  useEffect(() => {
    const element = field.current;
    if (!element) return;
    element.style.height = 'auto';
    element.style.height = `${element.scrollHeight}px`;
  }, [note.text]);

  // A note that was just inserted gets the cursor, so the writer can type it straight away.
  useEffect(() => {
    if (editor.storage.footnote.justInserted === note.id) {
      editor.storage.footnote.justInserted = null;
      field.current?.focus();
      field.current?.scrollIntoView({ block: 'nearest' });
    }
  }, [editor, note.id]);

  const change = (text: string) => {
    const node = editor.state.doc.nodeAt(note.pos);
    if (node?.type.name === 'footnote') editor.view.dispatch(editor.state.tr.setNodeAttribute(note.pos, 'text', text));
  };

  return (
    <li>
      <button type="button" className="note-number" title="Show in text" onClick={() => flash(editor, { from: note.pos, to: note.pos + 1 })}>
        {number}
      </button>
      <textarea
        ref={field}
        id={`note-${note.id}`}
        data-note={note.id}
        rows={1}
        placeholder="Source or note"
        aria-label={`Footnote ${number}`}
        value={note.text}
        onChange={(event) => change(event.target.value)}
        onKeyDown={(event) => {
          if (event.key === 'Enter' && !event.shiftKey) {
            event.preventDefault();
            editor.chain().focus(note.pos + 1).run();
            editor.view.focus();
          }
        }}
      />
      <IconButton label="Delete footnote" onClick={() => editor.view.dispatch(editor.state.tr.delete(note.pos, note.pos + 1))}>
        <X size={14} />
      </IconButton>
    </li>
  );
}

/** The footnotes, listed under the page in the order their markers appear in the text. */
export function Notes({ editor }: { editor: Editor }) {
  const notes = useEditorState({ editor, selector: ({ editor: e }) => collect(e), equalityFn: sameNotes });
  if (!notes.length) return null;
  return (
    <section className="notes" aria-label="Footnotes">
      <h2>Notes</h2>
      <ol>
        {notes.map((note, index) => (
          <NoteField key={note.id} editor={editor} note={note} number={index + 1} />
        ))}
      </ol>
    </section>
  );
}
