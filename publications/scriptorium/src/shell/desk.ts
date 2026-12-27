/**
 * The desk: what happens to documents, settings and references when the writer acts.
 * Components call these functions and read the results from the store; none of them
 * talks to storage directly.
 */
import type { JSONContent } from '@tiptap/core';
import builtInReference from '../generated/reference.json';
import type { ChatMessage, DocRecord, Reference, Settings } from '../domain/types';
import { defaultSettings, newId } from '../domain/types';
import { headOf } from '../platform/backend';
import { capability } from '../platform/claude';
import { openCloud } from '../platform/connect';
import { DeviceBackend } from '../platform/deviceBackend';
import { Repository } from '../platform/repository';
import { app, defaultLayout, type Layout, useApp } from './store';

const device = new DeviceBackend();
export const repository = new Repository(device);

/** A new page that has not been written in yet. It is stored on its first change. */
let unsaved: DocRecord | null = null;

const BUILT_IN: Reference = {
  id: builtInReference.id,
  title: builtInReference.title,
  subtitle: builtInReference.subtitle,
  origin: 'the AI-written research report in this repository',
  markdown: builtInReference.markdown,
  notes: builtInReference.notes,
  builtIn: true,
};

function refreshLists(): void {
  const heads = repository.list();
  if (unsaved) heads.push(headOf(unsaved));
  app().set({ heads, trashed: repository.trashed() });
}

function loadThread(id: string): void {
  app().set({ thread: repository.readItem<ChatMessage[]>(`thread:${id}`) ?? [], pendingQuote: null });
  void repository.refreshItem(`thread:${id}`);
}

function loadReferences(): void {
  const added = repository.readItem<Reference[]>('references') ?? [];
  const references = [BUILT_IN, ...added];
  const wanted = device.getItemNow<string>('referenceId');
  app().set({ references, referenceId: references.some((r) => r.id === wanted) ? (wanted as string) : BUILT_IN.id });
}

function loadSettings(): void {
  app().set({ settings: { ...defaultSettings, ...(repository.readItem<Partial<Settings>>('settings') ?? {}) } });
}

/** Read what this browser holds, show it, then bring in the cloud copy when it answers. */
export async function boot(): Promise<void> {
  const state = app();
  loadSettings();
  loadReferences();
  const layout = { ...defaultLayout, ...(device.getItemNow<Partial<Layout>>('layout') ?? {}) };
  // The first visit on a narrow screen starts with the page list tucked away.
  if (!device.getItemNow('layout') && window.innerWidth < 1180) layout.sidebar = false;
  // On a phone a side pane would cover the page, so the first visit starts on the page itself.
  if (!device.getItemNow('layout') && window.innerWidth < 860) layout.reference = false;
  state.set({ layout });

  repository.subscribe((event) => {
    if (event.type === 'docs') refreshLists();
    if (event.type === 'save') app().set({ saveState: repository.saveState });
    if (event.type === 'replaced' && event.id === app().activeId) {
      // Keystrokes not yet stored belong to the text that was just replaced. Saving them
      // now would put that older text back on top of the newer one, so they are let go.
      for (const discard of discarders) discard();
      app().set({ reloadToken: app().reloadToken + 1 });
      app().showToast('This page was updated from another device.');
    }
    if (event.type === 'item') {
      if (event.key === 'settings') loadSettings();
      if (event.key === 'references') loadReferences();
      if (event.key === `thread:${app().activeId}` && !app().asking) {
        app().set({ thread: repository.readItem<ChatMessage[]>(event.key) ?? [] });
      }
    }
  });

  void capability('sample', 15_000).then((sample) => app().set({ claude: sample !== null }));

  const connecting = openCloud().then(async (cloud) => {
    if (!cloud) {
      app().set({ cloud: false });
      return;
    }
    await repository.connect(cloud);
    app().set({ cloud: true });
    for (const key of ['settings', 'references']) void repository.refreshItem(key);
  });

  // With nothing stored here, give the cloud a few seconds before offering a blank page.
  if (!repository.list().length) {
    await Promise.race([connecting, new Promise((done) => setTimeout(done, 4000))]);
  }
  const heads = repository.list();
  const last = device.getItemNow<string>('lastOpen');
  const first = heads.find((head) => head.id === last) ?? heads[heads.length - 1];
  if (first) openDoc(first.id);
  else createDoc();
  app().set({ ready: true });

  // Pick up changes made on another device whenever the writer comes back to this one.
  document.addEventListener('visibilitychange', () => {
    if (document.visibilityState === 'hidden') flushAll();
    else void repository.reconcile();
  });
  window.addEventListener('pagehide', flushAll);
  // Keep the unsaved state through a republish of the page.
  window.claude?.hot?.snapshot?.(() => {
    flushAll();
    return {};
  });
}

/** The document on screen. */
export function activeRecord(): DocRecord | null {
  const id = app().activeId;
  if (!id) return null;
  return repository.get(id) ?? (unsaved?.id === id ? unsaved : null);
}

export function openDoc(id: string): void {
  flushAll();
  if (unsaved && unsaved.id !== id) unsaved = null;
  device.putItemNow('lastOpen', id);
  app().set({ activeId: id, reloadToken: app().reloadToken + 1 });
  loadThread(id);
  refreshLists();
}

export function createDoc(): void {
  flushAll();
  unsaved = repository.blank();
  app().set({ activeId: unsaved.id, reloadToken: app().reloadToken + 1, thread: [], pendingQuote: null });
  refreshLists();
}

/** Things to write out before the page changes or goes away, such as the editor's last keystrokes. */
const flushers = new Set<() => void>();

/** Ways to forget changes that are still waiting, used when a newer copy of the page arrives. */
const discarders = new Set<() => void>();

/** Register how to write out what is waiting, and how to forget it. Returns the way to unregister. */
export function onFlush(flusher: () => void, discard?: () => void): () => void {
  flushers.add(flusher);
  if (discard) discarders.add(discard);
  return () => {
    flushers.delete(flusher);
    if (discard) discarders.delete(discard);
  };
}

function flushAll(): void {
  for (const flusher of flushers) flusher();
  repository.flush();
}

/** Record a change to a document: its title, its body, or both. */
export function updateDoc(id: string, change: { title?: string; content?: JSONContent; words?: number }): void {
  const current = repository.get(id) ?? (unsaved?.id === id ? unsaved : null);
  if (!current) return;
  const next: DocRecord = { ...current, ...change, updatedAt: Date.now() };
  if (unsaved?.id === id) unsaved = null;
  repository.save(next);
}

export function duplicateDoc(id: string): void {
  const source = repository.get(id);
  if (!source) return;
  const copy: DocRecord = { ...repository.blank(), title: `${source.title || 'Untitled'} (copy)`, content: source.content, words: source.words };
  repository.save(copy);
  openDoc(copy.id);
}

export function trashDoc(id: string): void {
  const wasActive = app().activeId === id;
  if (unsaved?.id === id) unsaved = null;
  else repository.trash(id);
  if (wasActive) {
    const next = repository.list().at(-1);
    if (next) openDoc(next.id);
    else createDoc();
  }
  refreshLists();
  if (repository.get(id)) {
    app().showToast('Moved to trash.', { label: 'Undo', run: () => restoreDoc(id) });
  }
}

export function restoreDoc(id: string): void {
  repository.restore(id);
  openDoc(id);
}

export async function purgeDoc(id: string): Promise<void> {
  await repository.purge(id);
  refreshLists();
}

/** Put back a saved version of the open document. The current text is kept as a version first. */
export async function restoreVersion(versionId: string): Promise<void> {
  const current = activeRecord();
  if (!current) return;
  const version = await repository.getVersion(current.id, versionId);
  if (!version) {
    app().showToast('That version could not be loaded.');
    return;
  }
  flushAll();
  if (current.words > 0) await repository.saveVersion(current.id, 'Before restoring an older version', false);
  repository.save({ ...current, title: version.title, content: version.content, words: version.words, updatedAt: Date.now() });
  app().set({ reloadToken: app().reloadToken + 1, dialog: null });
  app().showToast('Version restored.');
}

export function changeSettings(change: Partial<Settings>): void {
  app().setSettings(change);
  repository.writeItem('settings', app().settings);
}

export function changeLayout(change: Partial<Layout>, persist = true): void {
  app().setLayout(change);
  if (persist) device.putItemNow('layout', app().layout);
}

export function saveThread(): void {
  const id = app().activeId;
  if (!id) return;
  const kept = app().thread.filter((message) => message.status !== 'streaming').slice(-40);
  repository.writeItem(`thread:${id}`, kept);
}

export function chooseReference(id: string): void {
  device.putItemNow('referenceId', id);
  app().set({ referenceId: id, referenceNote: null });
}

export function addReference(title: string, markdown: string): void {
  const reference: Reference = {
    id: newId('r'),
    title: title.trim() || 'Untitled reference',
    origin: 'added by you',
    markdown,
    notes: [],
    builtIn: false,
    addedAt: Date.now(),
  };
  const added = [...app().references.filter((r) => !r.builtIn), reference];
  repository.writeItem('references', added);
  loadReferences();
  chooseReference(reference.id);
}

export function removeReference(id: string): void {
  repository.writeItem('references', app().references.filter((r) => !r.builtIn && r.id !== id));
  loadReferences();
}

export function activeReference(): Reference | null {
  const state = useApp.getState();
  return state.references.find((reference) => reference.id === state.referenceId) ?? null;
}
