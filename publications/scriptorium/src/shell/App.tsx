import { Minimize2 } from 'lucide-react';
import { Fragment, type KeyboardEvent as ReactKeyboardEvent, type PointerEvent as ReactPointerEvent, useEffect, useRef } from 'react';
import { AssistantPane } from '../assistant/AssistantPane';
import { EditorPane } from '../editor/EditorPane';
import { ReferencePane } from '../reference/ReferencePane';
import { changeLayout, repository } from './desk';
import { Dialogs } from './Dialogs';
import { shownPanes, togglePane, useFit } from './panes';
import { Sidebar } from './Sidebar';
import { app, defaultLayout, type Layout, useApp } from './store';
import { TopBar } from './TopBar';

type WidthKey = 'sidebarWidth' | 'referenceWidth' | 'assistantWidth';

const LIMITS: Record<WidthKey, [number, number]> = {
  sidebarWidth: [200, 380],
  referenceWidth: [300, 760],
  assistantWidth: [300, 620],
};

/** The line between two columns. Drag it, or focus it and use the arrow keys, to resize. */
function Splitter({ target, label, growsLeft }: { target: WidthKey; label: string; growsLeft?: boolean }) {
  const value = useApp((state) => state.layout[target]);
  const start = useRef<{ x: number; value: number } | null>(null);
  const [min, max] = LIMITS[target];
  const set = (next: number, persist: boolean) => changeLayout({ [target]: Math.round(Math.min(max, Math.max(min, next))) } as Partial<Layout>, persist);

  const onDown = (event: ReactPointerEvent<HTMLDivElement>) => {
    event.preventDefault();
    event.currentTarget.setPointerCapture(event.pointerId);
    start.current = { x: event.clientX, value };
    document.body.classList.add('is-resizing');
  };
  const onMove = (event: ReactPointerEvent<HTMLDivElement>) => {
    if (!start.current) return;
    const moved = event.clientX - start.current.x;
    set(start.current.value + (growsLeft ? -moved : moved), false);
  };
  const onUp = () => {
    if (!start.current) return;
    start.current = null;
    document.body.classList.remove('is-resizing');
    changeLayout({}, true);
  };
  const onKey = (event: ReactKeyboardEvent<HTMLDivElement>) => {
    if (event.key !== 'ArrowLeft' && event.key !== 'ArrowRight') return;
    event.preventDefault();
    const step = (event.key === 'ArrowRight' ? 24 : -24) * (growsLeft ? -1 : 1);
    set(value + step, true);
  };

  return (
    <div
      className="splitter"
      role="separator"
      aria-orientation="vertical"
      aria-label={label}
      aria-valuenow={value}
      aria-valuemin={min}
      aria-valuemax={max}
      tabIndex={0}
      onPointerDown={onDown}
      onPointerMove={onMove}
      onPointerUp={onUp}
      onPointerCancel={onUp}
      onDoubleClick={() => set(defaultLayout[target], true)}
      onKeyDown={onKey}
    />
  );
}

function ToastView() {
  const toast = useApp((state) => state.toast);
  useEffect(() => {
    if (!toast) return;
    const timer = setTimeout(() => app().set({ toast: null }), toast.action ? 8000 : 4200);
    return () => clearTimeout(timer);
  }, [toast]);
  if (!toast) return null;
  return (
    <div className="toast" role="status">
      <span>{toast.text}</span>
      {toast.action && (
        <button
          type="button"
          onClick={() => {
            toast.action?.run();
            app().set({ toast: null });
          }}
        >
          {toast.action.label}
        </button>
      )}
    </div>
  );
}

/** The whole window: pages on the left, the page in the middle, the reference and Claude on the right. */
export function App() {
  const ready = useApp((state) => state.ready);
  const layout = useApp((state) => state.layout);
  const focusMode = useApp((state) => state.focusMode);
  const theme = useApp((state) => state.settings.theme);
  const fit = useFit();
  const fitRef = useRef(fit);
  fitRef.current = fit;

  useEffect(() => {
    if (theme === 'system') delete document.documentElement.dataset.appTheme;
    else document.documentElement.dataset.appTheme = theme;
  }, [theme]);

  useEffect(() => {
    const onKey = (event: KeyboardEvent) => {
      if (event.key === 'Escape' && app().focusMode && !app().dialog && !app().findOpen) {
        app().set({ focusMode: false });
        return;
      }
      if (!(event.metaKey || event.ctrlKey) || event.altKey) return;
      if (event.code === 'Backslash') {
        event.preventDefault();
        if (event.shiftKey) togglePane('reference', fitRef.current);
        else changeLayout({ sidebar: !app().layout.sidebar });
      } else if (event.key === '.') {
        event.preventDefault();
        app().set({ focusMode: !app().focusMode });
      } else if (event.key === '/') {
        event.preventDefault();
        app().set({ dialog: app().dialog === 'shortcuts' ? null : 'shortcuts' });
      } else if (event.key.toLowerCase() === 's' && !event.shiftKey) {
        // Nothing to do but reassure: the page is saved as it is typed.
        event.preventDefault();
        repository.flush();
        app().showToast('Saved. Your pages are saved as you type.');
      }
    };
    document.addEventListener('keydown', onKey);
    return () => document.removeEventListener('keydown', onKey);
  }, []);

  const panes = focusMode ? [] : shownPanes(layout, fit);
  const sidebar = layout.sidebar && !focusMode;
  const covered = fit.narrow && panes.length > 0;
  const closeDrawer = () => {
    if (fitRef.current.narrow) changeLayout({ sidebar: false });
  };

  return (
    <div className={`app ${focusMode ? 'is-focus' : ''} ${fit.narrow ? 'is-narrow' : ''}`}>
      {!focusMode && <TopBar fit={fit} />}
      <div className="workspace">
        {sidebar &&
          (fit.narrow ? (
            <>
              <div className="scrim" onClick={() => changeLayout({ sidebar: false })} />
              <Sidebar onNavigate={closeDrawer} />
            </>
          ) : (
            <>
              <Sidebar onNavigate={closeDrawer} width={layout.sidebarWidth} />
              <Splitter target="sidebarWidth" label="Resize the page list" />
            </>
          ))}
        <main className={`center ${covered ? 'is-covered' : ''}`}>{ready ? <EditorPane /> : <p className="loading">Opening your pages…</p>}</main>
        {panes.map((tab) => (
          <Fragment key={tab}>
            {!fit.narrow && <Splitter target={tab === 'reference' ? 'referenceWidth' : 'assistantWidth'} label={tab === 'reference' ? 'Resize the reference' : 'Resize the Claude pane'} growsLeft />}
            <div className={`dock dock-${tab}`} style={fit.narrow ? undefined : { width: tab === 'reference' ? layout.referenceWidth : layout.assistantWidth }}>
              {tab === 'reference' ? <ReferencePane /> : <AssistantPane />}
            </div>
          </Fragment>
        ))}
      </div>
      {focusMode && (
        <button type="button" className="focus-exit" onClick={() => app().set({ focusMode: false })} title="Leave focus mode (Esc)">
          <Minimize2 size={14} />
          Exit focus
        </button>
      )}
      <Dialogs />
      <ToastView />
    </div>
  );
}
