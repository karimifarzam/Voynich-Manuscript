import { FileCode2, FileText, FileType2, Hash, RotateCcw, Trash2, Upload } from 'lucide-react';
import { type ReactNode, useEffect, useMemo, useRef, useState } from 'react';
import { countWords, formatCount, formatWhen } from '../domain/stats';
import type { VersionHead, VersionRecord } from '../domain/types';
import { toMarkdown } from '../editor/markdown';
import { exportHtml, exportMarkdown, exportText } from '../export/formats';
import { fileName, saveFile } from '../export/save';
import { Markdown } from '../reference/Markdown';
import { activeRecord, addReference, purgeDoc, repository, restoreDoc, restoreVersion } from './desk';
import { app, useApp } from './store';
import { Dialog, MOD } from './ui';

type Format = 'docx' | 'md' | 'html' | 'txt';

const FORMATS: { value: Format; label: string; detail: string; icon: ReactNode }[] = [
  { value: 'docx', label: 'Word', detail: '.docx, for Word, Pages or Google Docs', icon: <FileType2 size={18} /> },
  { value: 'md', label: 'Markdown', detail: '.md, plain text with formatting marks', icon: <Hash size={18} /> },
  { value: 'html', label: 'Web page', detail: '.html, opens in any browser', icon: <FileCode2 size={18} /> },
  { value: 'txt', label: 'Plain text', detail: '.txt, words only', icon: <FileText size={18} /> },
];

const MIME: Record<Format, string> = {
  docx: 'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
  md: 'text/markdown',
  html: 'text/html',
  txt: 'text/plain',
};

function ExportDialog({ onClose }: { onClose(): void }) {
  const font = useApp((state) => state.settings.font);
  const [format, setFormat] = useState<Format>('docx');
  const [spacing, setSpacing] = useState<1 | 1.5 | 2>(1.5);
  const [busy, setBusy] = useState(false);
  const [problem, setProblem] = useState('');

  const build = async (): Promise<Blob | null> => {
    const { editor } = app();
    const record = activeRecord();
    if (!editor || !record) return null;
    const title = record.title.trim();
    const content = editor.getJSON();
    if (format === 'docx') {
      // The Word writer is large, so it is fetched only when a Word file is asked for.
      const { toDocx } = await import('../export/docx');
      return toDocx(title, content, { font, spacing });
    }
    const text = format === 'md' ? exportMarkdown(editor, title) : format === 'html' ? await exportHtml(editor, title, font) : exportText(title, content);
    return new Blob([text], { type: `${MIME[format]};charset=utf-8` });
  };

  const download = async () => {
    setBusy(true);
    setProblem('');
    try {
      const blob = await build();
      if (!blob) return;
      const name = fileName(activeRecord()?.title ?? '', format);
      const outcome = await saveFile(name, blob);
      if (outcome === 'saved') {
        app().showToast(`Exported ${name}.`);
        onClose();
      } else if (outcome === 'declined') {
        setProblem(format === 'docx' ? 'The download did not go through. Try again when you are ready.' : 'The download did not go through. Try again, or use Copy.');
      } else {
        setProblem(format === 'docx' ? 'Downloads are not available in this view. Open the page in Claude and try again.' : 'Downloads are not available in this view. Use Copy instead and paste the text where you need it.');
      }
    } catch (error) {
      setProblem(`The file could not be made: ${(error as Error).message || 'unknown error'}.`);
    } finally {
      setBusy(false);
    }
  };

  const copy = async () => {
    setProblem('');
    try {
      const blob = await build();
      if (!blob) return;
      await navigator.clipboard.writeText(await blob.text());
      app().showToast('Copied.');
      onClose();
    } catch {
      setProblem('Copying is blocked in this view.');
    }
  };

  return (
    <Dialog title="Export" onClose={onClose}>
      <div className="choice-list" role="radiogroup" aria-label="Format">
        {FORMATS.map((option) => (
          <button key={option.value} type="button" role="radio" aria-checked={format === option.value} className="choice" onClick={() => setFormat(option.value)}>
            <span className="choice-icon">{option.icon}</span>
            <span>
              <strong>{option.label}</strong>
              <small>{option.detail}</small>
            </span>
          </button>
        ))}
      </div>
      {format === 'docx' && (
        <div className="field-row">
          <label htmlFor="export-spacing">Line spacing</label>
          <select id="export-spacing" className="select" value={spacing} onChange={(event) => setSpacing(Number(event.target.value) as 1 | 1.5 | 2)}>
            <option value={1}>Single</option>
            <option value={1.5}>1.5 lines</option>
            <option value={2}>Double</option>
          </select>
        </div>
      )}
      <p className="dialog-note">
        {format === 'docx'
          ? 'Headings, lists, tables, pictures and footnotes become real Word ones, set in 12-point type with one-inch margins.'
          : format === 'md'
            ? 'Footnotes are written as [^1] with the notes listed at the end.'
            : format === 'html'
              ? 'One file with its pictures inside and footnotes linked both ways.'
              : 'Formatting is dropped. Footnotes are numbered in square brackets.'}
      </p>
      {problem && <p className="dialog-problem">{problem}</p>}
      <div className="dialog-actions">
        {format !== 'docx' && (
          <button type="button" className="button" onClick={() => void copy()} disabled={busy}>
            Copy
          </button>
        )}
        <button type="button" className="button is-primary" onClick={() => void download()} disabled={busy}>
          {busy ? 'Preparing…' : 'Download'}
        </button>
      </div>
    </Dialog>
  );
}

function VersionsDialog({ onClose }: { onClose(): void }) {
  const docId = useApp((state) => state.activeId);
  const [versions, setVersions] = useState<VersionHead[] | null>(null);
  const [selected, setSelected] = useState<VersionRecord | null>(null);
  const [name, setName] = useState('');

  const refresh = async () => {
    if (!docId) return;
    const list = await repository.listVersions(docId);
    setVersions(list);
    return list;
  };

  const pick = async (id: string) => {
    if (docId) setSelected(await repository.getVersion(docId, id));
  };

  useEffect(() => {
    void refresh().then((list) => {
      if (list?.length) void pick(list[0].id);
    });
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [docId]);

  const preview = useMemo(() => {
    if (!selected) return '';
    const { editor } = app();
    return editor ? toMarkdown(editor, selected.content) : exportText('', selected.content);
  }, [selected]);

  const keep = async () => {
    if (!docId) return;
    await repository.saveVersion(docId, name.trim() || 'Saved by you', true);
    setName('');
    const list = await refresh();
    if (list?.length) void pick(list[0].id);
  };

  const remove = async (id: string) => {
    if (!docId) return;
    await repository.deleteVersion(docId, id);
    if (selected?.id === id) setSelected(null);
    void refresh();
  };

  return (
    <Dialog title="Version history" onClose={onClose} wide>
      <form
        className="field-row"
        onSubmit={(event) => {
          event.preventDefault();
          void keep();
        }}
      >
        <input id="version-name" className="input" placeholder="Name this version, e.g. First full draft" aria-label="Name for a new version" value={name} onChange={(event) => setName(event.target.value)} />
        <button type="submit" className="button is-primary">
          Save version
        </button>
      </form>
      {versions === null ? (
        <p className="dialog-note">Loading…</p>
      ) : versions.length === 0 ? (
        <p className="dialog-note">No versions yet. A copy is kept automatically every ten minutes while you write, and you can save one by name at any time.</p>
      ) : (
        <div className="versions">
          <ul className="version-list">
            {versions.map((version) => (
              <li key={version.id}>
                <button type="button" className={`version-row ${selected?.id === version.id ? 'is-active' : ''}`} onClick={() => void pick(version.id)}>
                  <strong>{version.label}</strong>
                  <small>
                    {formatWhen(version.savedAt)} · {formatCount(version.words)} words
                  </small>
                </button>
              </li>
            ))}
          </ul>
          <div className="version-view">
            {selected ? (
              <>
                <div className="version-actions">
                  <button type="button" className="button is-primary" onClick={() => void restoreVersion(selected.id)}>
                    <RotateCcw size={14} /> Restore this version
                  </button>
                  <button type="button" className="button is-quiet" onClick={() => void remove(selected.id)}>
                    Delete
                  </button>
                </div>
                <div className="version-preview prose">
                  {selected.title && <h1>{selected.title}</h1>}
                  <Markdown text={preview} />
                </div>
              </>
            ) : (
              <p className="dialog-note">Choose a version to read it.</p>
            )}
          </div>
        </div>
      )}
    </Dialog>
  );
}

function TrashDialog({ onClose }: { onClose(): void }) {
  const trashed = useApp((state) => state.trashed);
  const [confirming, setConfirming] = useState<string | null>(null);
  return (
    <Dialog title="Trash" onClose={onClose}>
      {trashed.length === 0 ? (
        <p className="dialog-note">The trash is empty.</p>
      ) : (
        <ul className="trash-list">
          {trashed.map((head) => (
            <li key={head.id}>
              <span className="trash-title">
                <strong>{head.title || 'Untitled'}</strong>
                <small>
                  {formatCount(head.words)} words · trashed {formatWhen(head.trashedAt ?? head.updatedAt)}
                </small>
              </span>
              <button type="button" className="button" onClick={() => { restoreDoc(head.id); onClose(); }}>
                Restore
              </button>
              {confirming === head.id ? (
                <button type="button" className="button is-danger" onClick={() => { void purgeDoc(head.id); setConfirming(null); }}>
                  Delete for good
                </button>
              ) : (
                <button type="button" className="button is-quiet" aria-label={`Delete “${head.title || 'Untitled'}” forever`} title="Delete forever" onClick={() => setConfirming(head.id)}>
                  <Trash2 size={14} />
                </button>
              )}
            </li>
          ))}
        </ul>
      )}
    </Dialog>
  );
}

function ReferenceDialog({ onClose }: { onClose(): void }) {
  const [title, setTitle] = useState('');
  const [text, setText] = useState('');
  const [problem, setProblem] = useState('');
  const picker = useRef<HTMLInputElement>(null);
  const words = countWords(text);

  const load = async (file: File) => {
    if (file.size > 400_000) return setProblem('That file is too long to keep as a reference. Paste the part you need instead.');
    setText(await file.text());
    setTitle((current) => current || file.name.replace(/\.[^.]+$/, ''));
    setProblem('');
  };

  return (
    <Dialog title="Add a reference" onClose={onClose}>
      <form
        className="form"
        onSubmit={(event) => {
          event.preventDefault();
          if (!text.trim()) return setProblem('Paste some text first.');
          if (text.length > 200_000) return setProblem('That is too long to keep as a reference. Paste the part you need.');
          addReference(title, text);
          onClose();
        }}
      >
        <label htmlFor="reference-title">Title</label>
        <input id="reference-title" className="input" value={title} onChange={(event) => setTitle(event.target.value)} placeholder="e.g. Notes from my tutor" />
        <label htmlFor="reference-text">Text</label>
        <textarea id="reference-text" className="input is-area" rows={9} value={text} onChange={(event) => setText(event.target.value)} placeholder="Paste text or Markdown here" />
        <div className="field-row">
          <button type="button" className="button" onClick={() => picker.current?.click()}>
            <Upload size={14} /> Load a .md or .txt file
          </button>
          <span className="dialog-note">{words > 0 ? `${formatCount(words)} words` : ''}</span>
        </div>
        <input
          ref={picker}
          id="reference-file"
          type="file"
          accept=".md,.markdown,.txt,text/plain,text/markdown"
          hidden
          onChange={(event) => {
            const file = event.target.files?.[0];
            event.target.value = '';
            if (file) void load(file);
          }}
        />
        <p className="dialog-note">It opens beside your page, and Claude reads it along with your draft when you ask a question.</p>
        {problem && <p className="dialog-problem">{problem}</p>}
        <div className="dialog-actions">
          <button type="submit" className="button is-primary">
            Add reference
          </button>
        </div>
      </form>
    </Dialog>
  );
}

const SHORTCUTS: { group: string; rows: [string, string][] }[] = [
  {
    group: 'Writing',
    rows: [
      ['Open the block menu', '/'],
      ['Bold, italic, underline', `${MOD} B, ${MOD} I, ${MOD} U`],
      ['Heading 1, 2, 3', `${MOD} Alt 1, 2, 3`],
      ['Bulleted, numbered, to-do list', `${MOD} Shift 8, 7, 9`],
      ['Quote', `${MOD} Shift B`],
      ['Link', `${MOD} K`],
      ['Footnote', `${MOD} Alt F`],
      ['Undo, redo', `${MOD} Z, ${MOD} Shift Z`],
      ['Find and replace', `${MOD} F`],
    ],
  },
  {
    group: 'Typing shortcuts',
    rows: [
      ['Heading', '# then space (## and ### for smaller)'],
      ['Bulleted list', '- then space'],
      ['Numbered list', '1. then space'],
      ['To-do', '[ ] then space'],
      ['Quote', '> then space'],
      ['Divider', '---'],
    ],
  },
  {
    group: 'Around the page',
    rows: [
      ['Ask Claude, with the selection if there is one', `${MOD} J`],
      ['Show or hide pages', `${MOD} \\`],
      ['Show or hide the reference', `${MOD} Shift \\`],
      ['Focus mode', `${MOD} .`],
      ['This list', `${MOD} /`],
    ],
  },
];

function ShortcutsDialog({ onClose }: { onClose(): void }) {
  return (
    <Dialog title="Keyboard shortcuts" onClose={onClose}>
      {SHORTCUTS.map((section) => (
        <section key={section.group} className="shortcut-group">
          <h3>{section.group}</h3>
          <dl>
            {section.rows.map(([what, keys]) => (
              <div key={what}>
                <dt>{what}</dt>
                <dd>{keys}</dd>
              </div>
            ))}
          </dl>
        </section>
      ))}
    </Dialog>
  );
}

/** Whichever dialog is open, if any. */
export function Dialogs() {
  const dialog = useApp((state) => state.dialog);
  const close = useMemo(() => () => app().set({ dialog: null }), []);
  if (dialog === 'export') return <ExportDialog onClose={close} />;
  if (dialog === 'versions') return <VersionsDialog onClose={close} />;
  if (dialog === 'trash') return <TrashDialog onClose={close} />;
  if (dialog === 'reference') return <ReferenceDialog onClose={close} />;
  if (dialog === 'shortcuts') return <ShortcutsDialog onClose={close} />;
  return null;
}
