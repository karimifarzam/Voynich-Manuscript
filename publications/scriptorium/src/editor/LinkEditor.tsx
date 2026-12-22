import { type Editor, posToDOMRect } from '@tiptap/core';
import { ExternalLink, Unlink } from 'lucide-react';
import { useEffect, useMemo, useRef, useState } from 'react';
import { createPortal } from 'react-dom';
import { IconButton, useFloating } from '../shell/ui';

/** Make what the writer typed a usable address: "example.com" gains https://. */
function normalizeUrl(value: string): string {
  const trimmed = value.trim();
  if (!trimmed) return '';
  if (/^(https?:\/\/|mailto:)/i.test(trimmed)) return trimmed;
  if (/^[\w.+-]+@[\w-]+\.[\w.-]+$/.test(trimmed)) return `mailto:${trimmed}`;
  return `https://${trimmed}`;
}

/** A small box at the selection for adding, changing or removing a link. */
export function LinkEditor({ editor, onClose }: { editor: Editor; onClose(): void }) {
  const current = (editor.getAttributes('link').href as string | undefined) ?? '';
  const [url, setUrl] = useState(current);
  const box = useRef<HTMLFormElement>(null);
  const input = useRef<HTMLInputElement>(null);
  const anchor = useMemo(
    () => ({ getBoundingClientRect: () => posToDOMRect(editor.view, editor.state.selection.from, editor.state.selection.to) }),
    [editor],
  );
  useFloating(anchor, box, true, 'bottom');

  useEffect(() => {
    input.current?.focus();
    input.current?.select();
    const onDown = (event: PointerEvent) => {
      if (!box.current?.contains(event.target as Node)) onClose();
    };
    document.addEventListener('pointerdown', onDown, true);
    return () => document.removeEventListener('pointerdown', onDown, true);
  }, [onClose]);

  const apply = () => {
    const href = normalizeUrl(url);
    const chain = editor.chain().focus().extendMarkRange('link');
    if (href) chain.setLink({ href }).run();
    else chain.unsetLink().run();
    onClose();
  };

  return createPortal(
    <form
      ref={box}
      className="floating link-editor"
      style={{ visibility: 'hidden' }}
      onSubmit={(event) => {
        event.preventDefault();
        apply();
      }}
      onKeyDown={(event) => {
        if (event.key === 'Escape') {
          onClose();
          editor.commands.focus();
        }
      }}
    >
      <input
        ref={input}
        id="link-url"
        type="text"
        inputMode="url"
        placeholder="Paste or type a link"
        aria-label="Link address"
        value={url}
        onChange={(event) => setUrl(event.target.value)}
      />
      <button type="submit" className="button is-primary">
        {current ? 'Update' : 'Link'}
      </button>
      {current && (
        <>
          <a className="icon-button" href={current} target="_blank" rel="noopener noreferrer" title="Open link" aria-label="Open link">
            <ExternalLink size={15} />
          </a>
          <IconButton
            label="Remove link"
            onClick={() => {
              editor.chain().focus().extendMarkRange('link').unsetLink().run();
              onClose();
            }}
          >
            <Unlink size={15} />
          </IconButton>
        </>
      )}
    </form>,
    document.body,
  );
}
