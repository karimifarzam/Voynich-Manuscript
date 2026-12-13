import { BookOpenText, ChevronDown, Copy, ListTree, Plus, Sparkles, TextQuote, Trash2, X } from 'lucide-react';
import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { createPortal } from 'react-dom';
import { referenceActions } from '../assistant/prompt';
import { ask, attachQuote } from '../assistant/session';
import { countWords, formatCount } from '../domain/stats';
import { chooseReference, removeReference } from '../shell/desk';
import { app, useApp } from '../shell/store';
import { IconButton, MenuItem, Popover, useFloating } from '../shell/ui';
import { headingId, Markdown } from './Markdown';

interface Picked {
  text: string;
  rect: DOMRect;
}

/** The bar that appears over text selected in the reference. */
function ReferenceBubble({ picked, onDone }: { picked: Picked; onDone(): void }) {
  const box = useRef<HTMLDivElement>(null);
  const anchor = useMemo(() => ({ getBoundingClientRect: () => picked.rect }), [picked]);
  const claude = useApp((state) => state.claude);
  useFloating(anchor, box, true, 'top');

  const quoteInDraft = () => {
    const { editor } = app();
    if (!editor) return;
    const paragraphs = picked.text.split(/\n{2,}/).map((text) => ({ type: 'paragraph', content: [{ type: 'text', text: text.replace(/\s+/g, ' ').trim() }] }));
    const at = editor.state.selection.$to;
    editor.chain().focus().insertContentAt(at.depth ? at.after(1) : editor.state.doc.content.size, { type: 'blockquote', content: paragraphs }).run();
    onDone();
  };

  const copy = () => {
    navigator.clipboard.writeText(picked.text).then(
      () => app().showToast('Copied.'),
      () => app().showToast('Copying is blocked here. Use your keyboard shortcut instead.'),
    );
    onDone();
  };

  return createPortal(
    <div ref={box} className="floating bubble" style={{ visibility: 'hidden' }} onMouseDown={(event) => event.preventDefault()}>
      {claude !== false && (
        <>
          <button type="button" className="bubble-ask" onClick={() => { attachQuote('reference', picked.text); onDone(); }}>
            <Sparkles size={14} />
            <span>Ask Claude</span>
          </button>
          <Popover
            trigger={({ toggle, ref }) => (
              <IconButton ref={ref} label="Quick requests" className="bubble-more" onClick={toggle}>
                <ChevronDown size={14} />
              </IconButton>
            )}
          >
            {(close) =>
              referenceActions.map((action) => (
                <MenuItem
                  key={action.label}
                  onMouseDown={(event) => event.preventDefault()}
                  onClick={() => {
                    close();
                    attachQuote('reference', picked.text);
                    void ask(action.question);
                    onDone();
                  }}
                >
                  {action.label}
                </MenuItem>
              ))
            }
          </Popover>
          <span className="toolbar-rule" />
        </>
      )}
      <button type="button" className="bubble-text" onClick={quoteInDraft} title="Add this passage to your draft as a quotation">
        <TextQuote size={14} />
        <span>Quote in draft</span>
      </button>
      <IconButton label="Copy" onClick={copy}>
        <Copy size={14} />
      </IconButton>
    </div>,
    document.body,
  );
}

/** The text the writer keeps open beside the draft. It can be read, searched by section and quoted, never edited. */
export function ReferencePane() {
  const references = useApp((state) => state.references);
  const referenceId = useApp((state) => state.referenceId);
  const noteNumber = useApp((state) => state.referenceNote);
  const reference = references.find((candidate) => candidate.id === referenceId) ?? references[0];
  const body = useRef<HTMLDivElement>(null);
  const [picked, setPicked] = useState<Picked | null>(null);

  const sections = useMemo(() => [...(reference?.markdown.matchAll(/^## (.+)$/gm) ?? [])].map((match) => match[1]), [reference]);
  const words = useMemo(() => (reference ? countWords(reference.markdown) : 0), [reference]);
  const note = reference?.notes.find((candidate) => candidate.number === noteNumber);
  const showNote = useCallback((number: number) => app().set({ referenceNote: number }), []);

  // Offer the bubble once a selection inside the reference text settles.
  useEffect(() => {
    const read = () => {
      const selection = document.getSelection();
      const container = body.current;
      if (!selection || selection.isCollapsed || !container || !selection.rangeCount) return setPicked(null);
      const range = selection.getRangeAt(0);
      if (!container.contains(range.commonAncestorContainer)) return setPicked(null);
      const text = selection.toString().trim();
      setPicked(text ? { text, rect: range.getBoundingClientRect() } : null);
    };
    const onUp = () => setTimeout(read, 0);
    const onChange = () => {
      if (document.getSelection()?.isCollapsed) setPicked(null);
    };
    document.addEventListener('mouseup', onUp);
    document.addEventListener('keyup', onUp);
    document.addEventListener('selectionchange', onChange);
    return () => {
      document.removeEventListener('mouseup', onUp);
      document.removeEventListener('keyup', onUp);
      document.removeEventListener('selectionchange', onChange);
    };
  }, []);

  useEffect(() => {
    body.current?.scrollTo({ top: 0 });
    setPicked(null);
  }, [referenceId]);

  if (!reference) return null;

  const jump = (section: string) => body.current?.querySelector(`#${CSS.escape(headingId(section))}`)?.scrollIntoView({ block: 'start', behavior: 'smooth' });

  return (
    <section className="side-pane reference-pane" aria-label="Reference">
      <header className="pane-head">
        <BookOpenText size={16} className="pane-glyph" />
        <Popover
          trigger={({ toggle, ref }) => (
            <button ref={ref} type="button" className="pane-title" onClick={toggle} title="Choose a reference">
              <span>{reference.title}</span>
              <ChevronDown size={14} />
            </button>
          )}
        >
          {(close) => (
            <>
              <div className="menu-label">References</div>
              {references.map((candidate) => (
                <div key={candidate.id} className="menu-row">
                  <MenuItem checked={candidate.id === reference.id} onClick={() => { chooseReference(candidate.id); close(); }}>
                    {candidate.title}
                  </MenuItem>
                  {!candidate.builtIn && (
                    <IconButton label={`Remove “${candidate.title}”`} onClick={() => removeReference(candidate.id)}>
                      <Trash2 size={14} />
                    </IconButton>
                  )}
                </div>
              ))}
              <div className="menu-rule" />
              <MenuItem icon={<Plus size={15} />} onClick={() => { app().set({ dialog: 'reference' }); close(); }}>
                Add a reference
              </MenuItem>
            </>
          )}
        </Popover>
        <span className="pane-space" />
        {sections.length > 0 && (
          <Popover
            placement="bottom-end"
            trigger={({ toggle, ref }) => (
              <IconButton ref={ref} label="Jump to a section" onClick={toggle}>
                <ListTree size={16} />
              </IconButton>
            )}
          >
            {(close) => (
              <>
                <div className="menu-label">Sections</div>
                {sections.map((section) => (
                  <MenuItem key={section} onClick={() => { jump(section); close(); }}>
                    {section}
                  </MenuItem>
                ))}
              </>
            )}
          </Popover>
        )}
      </header>
      <div className="reference-scroll" ref={body}>
        <p className="reference-origin">
          Reference, {reference.origin}. {formatCount(words)} words. Read-only.
        </p>
        <div className="prose reference-text">
          <Markdown text={reference.markdown} images={reference.builtIn} headingIds onNote={reference.notes.length ? showNote : undefined} />
        </div>
      </div>
      {note && (
        <aside className="reference-note" aria-label={`Note ${note.number}`}>
          <span className="note-ref is-static">{note.number}</span>
          <div className="prose">
            <Markdown text={note.markdown} />
          </div>
          <IconButton label="Close note" onClick={() => app().set({ referenceNote: null })}>
            <X size={14} />
          </IconButton>
        </aside>
      )}
      {picked && <ReferenceBubble picked={picked} onDone={() => { document.getSelection()?.removeAllRanges(); setPicked(null); }} />}
    </section>
  );
}
