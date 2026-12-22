import type { Node as ProseMirrorNode } from '@tiptap/pm/model';
import { EditorContent, useEditor } from '@tiptap/react';
import { ListTree, Sparkles } from 'lucide-react';
import { useEffect, useMemo, useRef, useState } from 'react';
import { starterActions } from '../assistant/prompt';
import { ask, openAssistant } from '../assistant/session';
import { countWords } from '../domain/stats';
import { activeRecord, activeReference, onFlush, updateDoc } from '../shell/desk';
import { app, useApp } from '../shell/store';
import { BlockHandle } from './BlockHandle';
import { editorExtensions } from './extensions';
import { FindBar } from './FindBar';
import { imageFiles, insertImageFile } from './images';
import { LinkEditor } from './LinkEditor';
import { plainText } from './markdown';
import { Notes } from './Notes';
import { askAboutSelection, SelectionBubble } from './SelectionBubble';
import { StatusBar } from './StatusBar';
import { Toolbar } from './Toolbar';

const SAVE_DELAY = 300;

/** The page being written: title, body, footnotes, and the controls around them. */
export function EditorPane() {
  const activeId = useApp((state) => state.activeId);
  const reloadToken = useApp((state) => state.reloadToken);
  const settings = useApp((state) => state.settings);
  const findOpen = useApp((state) => state.findOpen);
  const claude = useApp((state) => state.claude);

  const [title, setTitle] = useState('');
  const [isEmpty, setIsEmpty] = useState(true);
  const [linking, setLinking] = useState(false);
  const scroller = useRef<HTMLDivElement>(null);
  const titleField = useRef<HTMLTextAreaElement>(null);
  const filePicker = useRef<HTMLInputElement>(null);
  const pending = useRef<{ id: string; doc: ProseMirrorNode } | null>(null);
  const saveTimer = useRef<ReturnType<typeof setTimeout>>(undefined);

  const flush = () => {
    clearTimeout(saveTimer.current);
    const waiting = pending.current;
    if (!waiting) return;
    pending.current = null;
    updateDoc(waiting.id, { content: waiting.doc.toJSON(), words: countWords(plainText(waiting.doc)) });
  };

  const extensions = useMemo(
    () => editorExtensions({ askClaude: openAssistant, insertImage: () => filePicker.current?.click() }),
    [],
  );

  // A fresh editor for each document, so undo never reaches into another page.
  const editor = useEditor(
    {
      extensions,
      injectCSS: false,
      content: activeRecord()?.content ?? '',
      editorProps: {
        attributes: { class: 'page-body', 'aria-label': 'Essay text', spellcheck: String(settings.spellcheck) },
        handleClickOn(_view, _pos, node) {
          if (node.type.name !== 'footnote') return false;
          document.querySelector<HTMLTextAreaElement>(`[data-note="${node.attrs.id}"]`)?.focus();
          return true;
        },
        handlePaste(_view, event) {
          const files = imageFiles(event.clipboardData);
          if (!files.length || !editorRef.current) return false;
          for (const file of files) void insertImageFile(editorRef.current, file).catch((error: Error) => app().showToast(error.message));
          return true;
        },
        handleDrop(view, event, _slice, moved) {
          const files = imageFiles(event.dataTransfer);
          if (moved || !files.length || !editorRef.current) return false;
          const at = view.posAtCoords({ left: event.clientX, top: event.clientY })?.pos;
          for (const file of files) void insertImageFile(editorRef.current, file, at).catch((error: Error) => app().showToast(error.message));
          return true;
        },
      },
      onUpdate({ editor: current }) {
        if (!activeId) return;
        pending.current = { id: activeId, doc: current.state.doc };
        setIsEmpty(current.isEmpty);
        clearTimeout(saveTimer.current);
        saveTimer.current = setTimeout(flush, SAVE_DELAY);
      },
      shouldRerenderOnTransaction: false,
    },
    [activeId, reloadToken],
  );
  const editorRef = useRef(editor);
  editorRef.current = editor;

  useEffect(() => {
    const record = activeRecord();
    setTitle(record?.title ?? '');
    setIsEmpty(editor?.isEmpty ?? true);
    app().set({ editor });
    return () => {
      flush();
      app().set({ editor: null });
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [editor]);

  useEffect(
    () =>
      onFlush(flush, () => {
        clearTimeout(saveTimer.current);
        pending.current = null;
      }),
    // eslint-disable-next-line react-hooks/exhaustive-deps
    [],
  );

  useEffect(() => {
    editor?.view.dom.setAttribute('spellcheck', String(settings.spellcheck));
  }, [editor, settings.spellcheck]);

  // Grow the title field with its text, and again whenever the column changes width and the title rewraps.
  useEffect(() => {
    const field = titleField.current;
    if (!field) return;
    const fit = () => {
      field.style.height = 'auto';
      field.style.height = `${field.scrollHeight}px`;
    };
    fit();
    const watcher = new ResizeObserver(fit);
    if (field.parentElement) watcher.observe(field.parentElement);
    void document.fonts?.ready.then(fit);
    return () => watcher.disconnect();
  }, [title, settings.font, settings.smallText, settings.fullWidth, editor]);

  // Shortcuts that belong to the page as a whole.
  useEffect(() => {
    const onKey = (event: KeyboardEvent) => {
      const mod = event.metaKey || event.ctrlKey;
      if (!mod || event.altKey) return;
      const key = event.key.toLowerCase();
      if (key === 'f' && !event.shiftKey) {
        event.preventDefault();
        app().set({ findOpen: true });
      } else if (key === 'k' && editor?.isFocused) {
        event.preventDefault();
        setLinking(true);
      } else if (key === 'j') {
        event.preventDefault();
        if (!editor || !askAboutSelection(editor)) openAssistant();
      }
    };
    document.addEventListener('keydown', onKey);
    return () => document.removeEventListener('keydown', onKey);
  }, [editor]);

  if (!editor || !activeId) return <div className="editor-pane" />;

  const useOutline = () => {
    const reference = activeReference();
    const headings = [...(reference?.markdown.matchAll(/^## (.+)$/gm) ?? [])].map((match) => match[1].replace(/^\d+\.\s*/, ''));
    if (!headings.length) return;
    editor
      .chain()
      .focus()
      .setContent(headings.flatMap((text) => [{ type: 'heading', attrs: { level: 2 }, content: [{ type: 'text', text }] }, { type: 'paragraph' }]))
      .setTextSelection(headings[0].length + 3)
      .run();
  };

  return (
    <div className="editor-pane">
      {settings.toolbar && <Toolbar editor={editor} onLink={() => setLinking(true)} onImage={() => filePicker.current?.click()} />}
      <div
        className="page-scroll"
        ref={scroller}
        onMouseDown={(event) => {
          const target = event.target as HTMLElement;
          if (target !== event.currentTarget && !target.matches('article.page')) return;
          event.preventDefault();
          editor.commands.focus('end');
        }}
      >
        {findOpen && <FindBar editor={editor} onClose={() => app().set({ findOpen: false })} />}
        <article className={`page font-${settings.font} ${settings.smallText ? 'is-small' : ''} ${settings.fullWidth ? 'is-wide' : ''}`}>
          <textarea
            ref={titleField}
            id="page-title"
            className="page-title"
            rows={1}
            placeholder="Untitled"
            aria-label="Title"
            value={title}
            onChange={(event) => {
              const next = event.target.value.replace(/\n/g, ' ');
              setTitle(next);
              updateDoc(activeId, { title: next });
            }}
            onKeyDown={(event) => {
              if (event.key === 'Enter' || event.key === 'ArrowDown') {
                event.preventDefault();
                editor.commands.focus('start');
                editor.view.focus();
              }
            }}
          />
          <EditorContent editor={editor} />
          {isEmpty && (
            <div className="page-starters">
              <button type="button" className="chip" onClick={useOutline}>
                <ListTree size={14} />
                Start from the reference's headings
              </button>
              {claude !== false && (
                <button type="button" className="chip" onClick={() => void ask(starterActions[3].question)}>
                  <Sparkles size={14} />
                  Ask Claude for an outline
                </button>
              )}
              <p>Or paste a draft from Word or Google Docs. Its formatting comes with it.</p>
            </div>
          )}
          <Notes editor={editor} />
        </article>
        <BlockHandle editor={editor} container={scroller} />
      </div>
      <StatusBar editor={editor} />
      <SelectionBubble editor={editor} onLink={() => setLinking(true)} hidden={linking} />
      {linking && <LinkEditor editor={editor} onClose={() => setLinking(false)} />}
      <input
        ref={filePicker}
        id="image-file"
        type="file"
        accept="image/png,image/jpeg,image/gif,image/webp"
        hidden
        onChange={(event) => {
          const file = event.target.files?.[0];
          event.target.value = '';
          if (file) void insertImageFile(editor, file).catch((error: Error) => app().showToast(error.message));
        }}
      />
    </div>
  );
}
