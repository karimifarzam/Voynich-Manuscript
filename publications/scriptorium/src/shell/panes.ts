import { useSyncExternalStore } from 'react';
import { changeLayout } from './desk';
import { app, type Layout, type RightTab, useApp } from './store';

/** What the window has room for. */
export interface Fit {
  /** Too narrow for two columns: a side pane covers the page instead of sitting beside it. */
  narrow: boolean;
  /** Wide enough for the reference and Claude to sit side by side next to the page. */
  both: boolean;
}

/** The narrowest the page and a side pane may get. The style sheet enforces the same two numbers. */
const MIN_PAGE = 440;
const MIN_PANE = 320;
const NARROW_BELOW = 860;

export function fitFor(width: number, layout: Layout): Fit {
  const narrow = width < NARROW_BELOW;
  const room = width - (layout.sidebar && !narrow ? layout.sidebarWidth : 0);
  return { narrow, both: !narrow && room >= MIN_PAGE + 2 * MIN_PANE };
}

function onResize(notify: () => void): () => void {
  window.addEventListener('resize', notify);
  return () => window.removeEventListener('resize', notify);
}

export function useFit(): Fit {
  const width = useSyncExternalStore(onResize, () => window.innerWidth);
  const layout = useApp((state) => state.layout);
  return fitFor(width, layout);
}

/** The side panes on screen. Where only one fits, the one last asked for wins. */
export function shownPanes(layout: Layout, fit: Fit): RightTab[] {
  const on: RightTab[] = [];
  if (layout.reference) on.push('reference');
  if (layout.assistant) on.push('assistant');
  if (fit.both || on.length < 2) return on;
  return [layout.rightTab];
}

/**
 * Bring a side pane into view. If the other pane is open and the two only fit beside the
 * page without the page list, the page list is tucked away: the page, the reference and
 * Claude are what the writer is working with.
 */
export function showPane(tab: RightTab): void {
  changeLayout(tab === 'reference' ? { reference: true, rightTab: tab } : { assistant: true, rightTab: tab });
  const { layout } = app();
  if (!layout.reference || !layout.assistant || !layout.sidebar) return;
  const width = window.innerWidth;
  if (!fitFor(width, layout).both && fitFor(width, { ...layout, sidebar: false }).both) changeLayout({ sidebar: false });
}

/** Show or hide a side pane, as its button in the top bar does. */
export function togglePane(tab: RightTab, fit: Fit): void {
  const { layout } = app();
  const shown = shownPanes(layout, fit).includes(tab);
  if (shown && fit.both) changeLayout(tab === 'reference' ? { reference: false } : { assistant: false });
  else if (shown) changeLayout({ reference: false, assistant: false });
  else showPane(tab);
  if (tab === 'assistant' && !shown) app().set({ composerFocus: app().composerFocus + 1 });
}
