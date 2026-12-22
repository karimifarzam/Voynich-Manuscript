import { BookOpenText, CircleAlert, Download, Ellipsis, Focus, History, Keyboard, PanelLeft, Search, Sparkles, Trash2 } from 'lucide-react';
import type { ReactNode } from 'react';
import type { PageFont, ThemeChoice } from '../domain/types';
import { changeLayout, changeSettings, repository } from './desk';
import { type Fit, shownPanes, togglePane } from './panes';
import { app, useApp } from './store';
import { IconButton, MenuItem, MOD, Popover } from './ui';

declare module 'react' {
  // The platform's own Share, Comment and who-is-here controls. They draw themselves and hide when not offered.
  namespace JSX {
    interface IntrinsicElements {
      'claude-share': React.HTMLAttributes<HTMLElement>;
      'claude-comment': React.HTMLAttributes<HTMLElement>;
      'claude-people': React.HTMLAttributes<HTMLElement>;
    }
  }
}

function Segmented<T extends string>({ label, value, options, onChange }: { label: string; value: T; options: { value: T; label: string }[]; onChange(value: T): void }) {
  return (
    <div className="menu-field">
      <span className="menu-field-label">{label}</span>
      <div className="segmented" role="radiogroup" aria-label={label}>
        {options.map((option) => (
          <button key={option.value} type="button" role="radio" aria-checked={option.value === value} onClick={() => onChange(option.value)}>
            {option.label}
          </button>
        ))}
      </div>
    </div>
  );
}

function Switch({ checked, onChange, children }: { checked: boolean; onChange(next: boolean): void; children: ReactNode }) {
  return (
    <button type="button" className="menu-item" role="menuitemcheckbox" aria-checked={checked} onClick={() => onChange(!checked)}>
      <span className="menu-text">{children}</span>
      <span className={`switch ${checked ? 'is-on' : ''}`} aria-hidden="true" />
    </button>
  );
}

function SaveStatus() {
  const save = useApp((state) => state.saveState);
  if (save.kind === 'saving') return <span className="save-status">Saving…</span>;
  if (save.kind === 'error') {
    return (
      <button type="button" className="save-status is-error" title={`${save.message} Click to try again.`} onClick={() => repository.flush()}>
        <CircleAlert size={13} />
        Not saved
      </button>
    );
  }
  if (save.kind === 'saved') {
    const time = new Date(save.at).toLocaleTimeString([], { hour: 'numeric', minute: '2-digit' });
    return (
      <span className="save-status" title={save.where === 'cloud' ? `Saved to your account at ${time}` : `Saved in this browser at ${time}`}>
        {save.where === 'cloud' ? 'Saved' : 'Saved on this device'}
      </span>
    );
  }
  return null;
}

const FONTS: { value: PageFont; label: string }[] = [
  { value: 'serif', label: 'Serif' },
  { value: 'sans', label: 'Sans' },
  { value: 'mono', label: 'Mono' },
];

const THEMES: { value: ThemeChoice; label: string }[] = [
  { value: 'system', label: 'Auto' },
  { value: 'light', label: 'Light' },
  { value: 'dark', label: 'Dark' },
];

/** The bar across the top: where you are, whether it is saved, and what is open beside the page. */
export function TopBar({ fit }: { fit: Fit }) {
  const layout = useApp((state) => state.layout);
  const settings = useApp((state) => state.settings);
  const title = useApp((state) => state.heads.find((head) => head.id === state.activeId)?.title);
  const shown = shownPanes(layout, fit);

  return (
    <header className="top-bar">
      <IconButton label={`${layout.sidebar ? 'Hide' : 'Show'} pages (${MOD}+\\)`} active={layout.sidebar} onClick={() => changeLayout({ sidebar: !layout.sidebar })}>
        <PanelLeft size={17} />
      </IconButton>
      <div className="top-title">
        <span className="top-name">{title || 'Untitled'}</span>
        <SaveStatus />
      </div>
      <span className="top-space" />
      <IconButton label={`Find and replace (${MOD}+F)`} onClick={() => app().set({ findOpen: true })}>
        <Search size={17} />
      </IconButton>
      <button
        type="button"
        className={`pane-toggle ${shown.includes('reference') ? 'is-active' : ''}`}
        aria-pressed={shown.includes('reference')}
        title={`Reference beside the page (${MOD}+Shift+\\)`}
        onClick={() => togglePane('reference', fit)}
      >
        <BookOpenText size={16} />
        <span>Reference</span>
      </button>
      <button
        type="button"
        className={`pane-toggle is-claude ${shown.includes('assistant') ? 'is-active' : ''}`}
        aria-pressed={shown.includes('assistant')}
        title={`Ask Claude (${MOD}+J)`}
        onClick={() => togglePane('assistant', fit)}
      >
        <Sparkles size={16} />
        <span>Claude</span>
      </button>
      <span className="platform-tools">
        <claude-people />
        <claude-comment />
        <claude-share />
      </span>
      <Popover
        placement="bottom-end"
        className="menu menu-wide"
        trigger={({ toggle, ref }) => (
          <IconButton ref={ref} label="More" onClick={toggle}>
            <Ellipsis size={17} />
          </IconButton>
        )}
      >
        {(close) => (
          <>
            <MenuItem icon={<Download size={15} />} onClick={() => { app().set({ dialog: 'export' }); close(); }}>
              Export
            </MenuItem>
            <MenuItem icon={<History size={15} />} onClick={() => { app().set({ dialog: 'versions' }); close(); }}>
              Version history
            </MenuItem>
            <div className="menu-rule" />
            <Segmented label="Page font" value={settings.font} options={FONTS} onChange={(font) => changeSettings({ font })} />
            <Switch checked={settings.smallText} onChange={(smallText) => changeSettings({ smallText })}>
              Small text
            </Switch>
            <Switch checked={settings.fullWidth} onChange={(fullWidth) => changeSettings({ fullWidth })}>
              Full width
            </Switch>
            <Switch checked={settings.toolbar} onChange={(toolbar) => changeSettings({ toolbar })}>
              Formatting toolbar
            </Switch>
            <Switch checked={settings.spellcheck} onChange={(spellcheck) => changeSettings({ spellcheck })}>
              Check spelling
            </Switch>
            <div className="menu-rule" />
            <Segmented label="Theme" value={settings.theme} options={THEMES} onChange={(theme) => changeSettings({ theme })} />
            <MenuItem icon={<Focus size={15} />} hint={`${MOD} .`} onClick={() => { app().set({ focusMode: true }); close(); }}>
              Focus mode
            </MenuItem>
            <MenuItem icon={<Keyboard size={15} />} hint={`${MOD} /`} onClick={() => { app().set({ dialog: 'shortcuts' }); close(); }}>
              Keyboard shortcuts
            </MenuItem>
            <div className="menu-rule" />
            <MenuItem icon={<Trash2 size={15} />} onClick={() => { app().set({ dialog: 'trash' }); close(); }}>
              Trash
            </MenuItem>
          </>
        )}
      </Popover>
    </header>
  );
}
