import type { Editor } from '@tiptap/core';
import { create } from 'zustand';
import type { ChatMessage, DocHead, Quote, Reference, SaveState, Settings } from '../domain/types';
import { defaultSettings } from '../domain/types';

export type DialogName = 'export' | 'versions' | 'shortcuts' | 'trash' | 'reference';
export type RightTab = 'reference' | 'assistant';

export interface Toast {
  id: number;
  text: string;
  action?: { label: string; run(): void };
}

export interface Layout {
  sidebar: boolean;
  reference: boolean;
  assistant: boolean;
  /** Which of the two side panes shows when there is room for only one. */
  rightTab: RightTab;
  sidebarWidth: number;
  referenceWidth: number;
  assistantWidth: number;
}

export const defaultLayout: Layout = {
  sidebar: true,
  reference: true,
  assistant: false,
  rightTab: 'reference',
  sidebarWidth: 248,
  referenceWidth: 460,
  assistantWidth: 380,
};

interface AppState {
  /** False until the first look at storage has finished. */
  ready: boolean;
  heads: DocHead[];
  trashed: DocHead[];
  activeId: string | null;
  saveState: SaveState;
  /** Whether documents also go to the cloud store. `null` while still finding out. */
  cloud: boolean | null;
  /** Whether Claude can be asked in this view. `null` while still finding out. */
  claude: boolean | null;

  editor: Editor | null;
  /** Bumped when the open document's content must be reloaded from storage. */
  reloadToken: number;

  layout: Layout;
  focusMode: boolean;
  settings: Settings;
  dialog: DialogName | null;
  findOpen: boolean;
  toast: Toast | null;

  references: Reference[];
  referenceId: string;
  /** A note of the reference to bring into view, set when its number is clicked. */
  referenceNote: number | null;

  thread: ChatMessage[];
  /** The passage waiting in the Claude box to go out with the next question. */
  pendingQuote: Quote | null;
  asking: boolean;
  /** Bumped to move keyboard focus into the Claude box. */
  composerFocus: number;

  set(partial: Partial<AppState>): void;
  setLayout(partial: Partial<Layout>): void;
  setSettings(partial: Partial<Settings>): void;
  showToast(text: string, action?: Toast['action']): void;
}

let toastCounter = 0;

export const useApp = create<AppState>((set) => ({
  ready: false,
  heads: [],
  trashed: [],
  activeId: null,
  saveState: { kind: 'idle' },
  cloud: null,
  claude: null,

  editor: null,
  reloadToken: 0,

  layout: defaultLayout,
  focusMode: false,
  settings: defaultSettings,
  dialog: null,
  findOpen: false,
  toast: null,

  references: [],
  referenceId: '',
  referenceNote: null,

  thread: [],
  pendingQuote: null,
  asking: false,
  composerFocus: 0,

  set: (partial) => set(partial),
  setLayout: (partial) => set((state) => ({ layout: { ...state.layout, ...partial } })),
  setSettings: (partial) => set((state) => ({ settings: { ...state.settings, ...partial } })),
  showToast: (text, action) => set({ toast: { id: ++toastCounter, text, action } }),
}));

/** The app's state outside React, for code that reacts to events. */
export const app = () => useApp.getState();
