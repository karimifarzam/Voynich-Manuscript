import type { Editor } from '@tiptap/core';
import { useEditorState } from '@tiptap/react';
import { CloudCheck, CloudOff, Copy, Ellipsis, FileText, HardDrive, LoaderCircle, SquarePen, Trash2 } from 'lucide-react';
import { createDoc, duplicateDoc, openDoc, repository, trashDoc } from './desk';
import { app, useApp } from './store';
import { IconButton, MenuItem, Popover } from './ui';

interface Heading {
  level: number;
  text: string;
  pos: number;
}

function headingsOf(editor: Editor): Heading[] {
  const found: Heading[] = [];
  editor.state.doc.forEach((node, pos) => {
    if (node.type.name === 'heading' && node.textContent.trim()) found.push({ level: Number(node.attrs.level), text: node.textContent, pos });
  });
  return found;
}

function sameHeadings(a: Heading[], b: Heading[] | null): boolean {
  return b !== null && a.length === b.length && a.every((heading, i) => heading.pos === b[i].pos && heading.text === b[i].text && heading.level === b[i].level);
}

/** The open page's headings, as a table of contents that scrolls to each one. */
function Outline({ editor, onPick }: { editor: Editor; onPick(): void }) {
  const headings = useEditorState({ editor, selector: ({ editor: e }) => headingsOf(e), equalityFn: sameHeadings });
  if (!headings.length) return null;
  const top = Math.min(...headings.map((heading) => heading.level));
  return (
    <ul className="outline" aria-label="Headings on this page">
      {headings.map((heading) => (
        <li key={heading.pos}>
          <button
            type="button"
            className="outline-row"
            style={{ paddingInlineStart: 30 + (heading.level - top) * 12 }}
            onClick={() => {
              const element = editor.view.nodeDOM(heading.pos);
              if (element instanceof HTMLElement) element.scrollIntoView({ block: 'start', behavior: 'smooth' });
              editor.commands.setTextSelection(heading.pos + 1);
              onPick();
            }}
          >
            {heading.text}
          </button>
        </li>
      ))}
    </ul>
  );
}

function StorageNote() {
  const cloud = useApp((state) => state.cloud);
  const save = useApp((state) => state.saveState);
  if (cloud && save.kind === 'saved' && save.where === 'device') {
    return (
      <p className="storage-note is-warning" title="The last change could not be sent to your account. It is safe in this browser and will be sent again shortly.">
        <CloudOff size={13} />
        Account unreachable. Saved here for now
      </p>
    );
  }
  if (cloud === null) {
    return (
      <p className="storage-note">
        <LoaderCircle size={13} className="spin" />
        Checking where pages are kept…
      </p>
    );
  }
  if (cloud) {
    return (
      <p className="storage-note" title="Your pages are stored privately with your Claude account and open on any device you sign in on.">
        <CloudCheck size={13} />
        Saved to your account
      </p>
    );
  }
  return repository.durable ? (
    <p className="storage-note" title="Your pages are stored in this browser. Export a copy to keep them elsewhere.">
      <HardDrive size={13} />
      Saved in this browser only
    </p>
  ) : (
    <p className="storage-note is-warning" title="This browser refuses to store anything, so pages last only until the tab closes. Export your work before you leave.">
      <CloudOff size={13} />
      Not being saved. Export before leaving
    </p>
  );
}

/** The list of pages, with the open page's outline and the way to the trash. */
export function Sidebar({ onNavigate, width }: { onNavigate(): void; width?: number }) {
  const heads = useApp((state) => state.heads);
  const trashed = useApp((state) => state.trashed);
  const activeId = useApp((state) => state.activeId);
  const editor = useApp((state) => state.editor);

  return (
    <nav className="sidebar" aria-label="Pages" style={width ? { width } : undefined}>
      <div className="sidebar-head">
        <span className="wordmark">Scriptorium</span>
        <IconButton label="New page" onClick={() => { createDoc(); onNavigate(); }}>
          <SquarePen size={16} />
        </IconButton>
      </div>
      <div className="sidebar-scroll">
        <div className="sidebar-label">Pages</div>
        <ul className="page-list">
          {heads.map((head) => (
            <li key={head.id}>
              <div className={`page-row ${head.id === activeId ? 'is-active' : ''}`}>
                <button
                  type="button"
                  className="page-open"
                  aria-current={head.id === activeId ? 'page' : undefined}
                  onClick={() => {
                    if (head.id !== activeId) openDoc(head.id);
                    onNavigate();
                  }}
                >
                  <FileText size={15} />
                  <span>{head.title || 'Untitled'}</span>
                </button>
                <Popover
                  trigger={({ toggle, ref, open }) => (
                    <IconButton ref={ref} label="Page options" className={`page-more ${open ? 'is-open' : ''}`} onClick={toggle}>
                      <Ellipsis size={15} />
                    </IconButton>
                  )}
                >
                  {(close) => (
                    <>
                      <MenuItem icon={<Copy size={15} />} onClick={() => { duplicateDoc(head.id); close(); }} disabled={!repository.get(head.id)}>
                        Duplicate
                      </MenuItem>
                      <MenuItem icon={<Trash2 size={15} />} danger onClick={() => { trashDoc(head.id); close(); }}>
                        Move to trash
                      </MenuItem>
                    </>
                  )}
                </Popover>
              </div>
              {head.id === activeId && editor && <Outline editor={editor} onPick={onNavigate} />}
            </li>
          ))}
        </ul>
      </div>
      <div className="sidebar-foot">
        <button type="button" className="sidebar-link" onClick={() => app().set({ dialog: 'trash' })}>
          <Trash2 size={15} />
          <span>Trash</span>
          {trashed.length > 0 && <span className="count">{trashed.length}</span>}
        </button>
        <StorageNote />
      </div>
    </nav>
  );
}
