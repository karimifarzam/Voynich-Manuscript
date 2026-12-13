import type { JSONContent } from '@tiptap/core';

/** What the page list shows for a document, without its body. */
export interface DocHead {
  id: string;
  title: string;
  createdAt: number;
  updatedAt: number;
  words: number;
  /** Set when the page is in the trash; it can still be restored. */
  trashedAt?: number;
}

export interface DocRecord extends DocHead {
  content: JSONContent;
}

/** A saved copy of a document at one moment. */
export interface VersionHead {
  id: string;
  docId: string;
  savedAt: number;
  words: number;
  /** Why the copy exists: a name the writer gave it, or the automatic reason. */
  label: string;
  named: boolean;
}

export interface VersionRecord extends VersionHead {
  title: string;
  content: JSONContent;
}

/** A text shown beside the draft to write from. */
export interface Reference {
  id: string;
  title: string;
  subtitle?: string;
  /** Where the text comes from, shown under the title. */
  origin: string;
  markdown: string;
  notes: { number: number; markdown: string }[];
  /** Built into the app (true) or added by the writer (false). */
  builtIn: boolean;
  addedAt?: number;
}

export type SelectionSource = 'draft' | 'reference';

/** A passage the writer attached to a question. */
export interface Quote {
  source: SelectionSource;
  text: string;
  /** For draft passages: the anchor that tracks the passage as the draft changes. */
  anchorId?: string;
}

export type ProposalKind = 'edit' | 'insert' | 'comment';
export type ProposalState = 'open' | 'applied' | 'dismissed' | 'stale';

/** One change or remark Claude proposed; the writer decides what happens to it. */
export interface Proposal {
  id: string;
  kind: ProposalKind;
  /** Passage in the draft this is about. Empty for inserts. */
  find: string;
  /** Replacement or new text, as Markdown. Empty for comments. */
  text: string;
  note: string;
  /** For edits of the passage the writer selected, the anchor to replace. */
  anchorId?: string;
  state: ProposalState;
}

export interface ChatMessage {
  id: string;
  role: 'user' | 'assistant';
  /** For the writer: the question. For Claude: the full reply as written. */
  text: string;
  quote?: Quote;
  proposals?: Proposal[];
  /** Set while the reply is still arriving, or when it ended early. */
  status?: 'streaming' | 'stopped' | 'error';
  error?: string;
  at: number;
}

export type ThemeChoice = 'system' | 'light' | 'dark';
export type PageFont = 'serif' | 'sans' | 'mono';

export interface Settings {
  theme: ThemeChoice;
  font: PageFont;
  smallText: boolean;
  fullWidth: boolean;
  toolbar: boolean;
  spellcheck: boolean;
  /** Target length in words, or 0 for none. */
  wordGoal: number;
  tier: 'quick' | 'default' | 'complex';
}

export const defaultSettings: Settings = {
  theme: 'system',
  font: 'serif',
  smallText: false,
  fullWidth: false,
  toolbar: true,
  spellcheck: true,
  wordGoal: 0,
  tier: 'default',
};

export type SaveState =
  | { kind: 'idle' }
  | { kind: 'saving' }
  | { kind: 'saved'; where: 'cloud' | 'device'; at: number }
  | { kind: 'error'; message: string };

export function newId(prefix: string): string {
  const random = Math.random().toString(36).slice(2, 10);
  return `${prefix}${Date.now().toString(36)}${random}`;
}
