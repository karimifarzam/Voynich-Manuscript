import type { DocHead, DocRecord, SaveState, VersionHead, VersionRecord } from '../domain/types';
import { newId } from '../domain/types';
import { type Backend, headOf } from './backend';
import type { DeviceBackend } from './deviceBackend';

export type RepositoryEvent =
  /** The list of documents, or a title or word count in it, changed. */
  | { type: 'docs' }
  /** A newer copy of this document arrived from another device and replaced the one here. */
  | { type: 'replaced'; id: string }
  /** A newer value for a named item arrived from another device. */
  | { type: 'item'; key: string }
  | { type: 'save' };

interface Stamped<T> {
  at: number;
  value: T;
}

const DEVICE_DELAY = 400;
const CLOUD_DELAY = 1500;
const CLOUD_RETRY = 20_000;
const AUTO_VERSION_EVERY = 10 * 60_000;
const UNNAMED_VERSION_LIMIT = 30;
const TOMBSTONE_LIFE = 90 * 24 * 60 * 60_000;

/**
 * The writer's documents, kept in two places at once.
 *
 * Every change lands in this browser within half a second, so nothing typed is lost
 * to a closed tab or a dropped connection. When the page's cloud store is available
 * the same change follows it there, and that is the copy other devices see. When the
 * two disagree the more recently edited one wins and the other is kept as a version.
 */
export class Repository {
  private docs = new Map<string, DocRecord>();
  private cloud: Backend | null = null;
  private listeners = new Set<(event: RepositoryEvent) => void>();

  /** For each document, the `updatedAt` of the copy known to be in both places. */
  private synced: Record<string, number>;
  /** Documents deleted for good, so another device's copy does not bring them back. */
  private tombstones: Record<string, number>;

  private pendingDevice = new Set<string>();
  private deviceTimer: ReturnType<typeof setTimeout> | undefined;
  private cloudQueue = new Set<string>();
  private cloudItems = new Set<string>();
  private cloudTimer: ReturnType<typeof setTimeout> | undefined;
  private cloudBusy = false;
  private reconciling = false;
  /**
   * True once the cloud has given an answer in this session that is known to be current.
   * Until then nothing is sent up: a copy from a cache may be older than what another
   * device saved, and a write would replace that newer text.
   */
  private trusted = false;
  private reconcileTimer: ReturnType<typeof setTimeout> | undefined;

  /** When each document last got a saved version in this session. */
  private versionedAt = new Map<string, number>();
  /** The copy of each document as it was before this session's first change. */
  private baseline = new Map<string, DocRecord>();

  saveState: SaveState = { kind: 'idle' };

  constructor(
    private device: DeviceBackend,
    private now: () => number = Date.now,
  ) {
    for (const doc of device.listDocsNow()) this.docs.set(doc.id, doc);
    this.synced = device.getItemNow<Record<string, number>>('synced') ?? {};
    this.tombstones = device.getItemNow<Record<string, number>>('tombstones') ?? {};
  }

  // ── Observing ────────────────────────────────────────────────────────────

  subscribe(listener: (event: RepositoryEvent) => void): () => void {
    this.listeners.add(listener);
    return () => void this.listeners.delete(listener);
  }

  private emit(event: RepositoryEvent) {
    for (const listener of this.listeners) listener(event);
  }

  private setSave(state: SaveState) {
    this.saveState = state;
    this.emit({ type: 'save' });
  }

  get connected(): boolean {
    return this.cloud !== null;
  }

  get durable(): boolean {
    return this.cloud !== null || this.device.durable;
  }

  // ── Documents ────────────────────────────────────────────────────────────

  /** Pages in the list, oldest first so the order never jumps while writing. */
  list(): DocHead[] {
    return [...this.docs.values()]
      .filter((doc) => !doc.trashedAt)
      .sort((a, b) => a.createdAt - b.createdAt)
      .map(headOf);
  }

  trashed(): DocHead[] {
    return [...this.docs.values()]
      .filter((doc) => doc.trashedAt)
      .sort((a, b) => (b.trashedAt ?? 0) - (a.trashedAt ?? 0))
      .map(headOf);
  }

  get(id: string): DocRecord | undefined {
    return this.docs.get(id);
  }

  /** A new, empty document. It is stored only once `save` is called with it. */
  blank(title = ''): DocRecord {
    const at = this.now();
    return { id: newId('d'), title, createdAt: at, updatedAt: at, words: 0, content: { type: 'doc', content: [{ type: 'paragraph' }] } };
  }

  /** Store a changed document. Returns at once; the writes follow shortly. */
  save(record: DocRecord): void {
    const before = this.docs.get(record.id);
    if (before && !this.baseline.has(record.id)) this.baseline.set(record.id, before);
    this.docs.set(record.id, record);
    this.pendingDevice.add(record.id);
    this.setSave({ kind: 'saving' });
    clearTimeout(this.deviceTimer);
    this.deviceTimer = setTimeout(() => this.writeDevice(), DEVICE_DELAY);
    if (!before || before.title !== record.title || before.words !== record.words || before.trashedAt !== record.trashedAt) {
      this.emit({ type: 'docs' });
    }
  }

  /** Write everything still waiting to this browser now. Call before the page goes away. */
  flush(): void {
    clearTimeout(this.deviceTimer);
    if (this.pendingDevice.size) this.writeDevice();
  }

  trash(id: string): void {
    const doc = this.docs.get(id);
    if (doc) this.save({ ...doc, trashedAt: this.now(), updatedAt: this.now() });
  }

  restore(id: string): void {
    const doc = this.docs.get(id);
    if (!doc) return;
    const { trashedAt: _trashedAt, ...rest } = doc;
    this.save({ ...rest, updatedAt: this.now() });
  }

  /** Delete a document and its versions for good, everywhere. */
  async purge(id: string): Promise<void> {
    this.docs.delete(id);
    this.pendingDevice.delete(id);
    this.cloudQueue.delete(id);
    delete this.synced[id];
    this.tombstones[id] = this.now();
    this.device.putItemNow('synced', this.synced);
    this.device.putItemNow('tombstones', this.tombstones);
    await this.device.deleteDoc(id);
    this.emit({ type: 'docs' });
    if (this.cloud) {
      try {
        await this.cloud.putItem('tombstones', this.tombstones);
        await this.cloud.deleteDoc(id);
      } catch {
        // The tombstone on this device finishes the job at the next reconcile.
      }
    }
  }

  private writeDevice(): void {
    try {
      for (const id of this.pendingDevice) {
        const doc = this.docs.get(id);
        if (!doc) continue;
        this.device.putDocNow(doc);
        this.cloudQueue.add(id);
        void this.autoVersion(doc);
      }
    } catch {
      this.setSave({ kind: 'error', message: 'This browser is out of storage. Export your work, then clear space.' });
      return;
    }
    this.pendingDevice.clear();
    if (this.cloud) this.scheduleCloud(CLOUD_DELAY);
    else this.setSave({ kind: 'saved', where: 'device', at: this.now() });
  }

  private scheduleCloud(delay: number): void {
    clearTimeout(this.cloudTimer);
    this.cloudTimer = setTimeout(() => void this.pumpCloud(), delay);
  }

  /** Send queued changes to the cloud, one document at a time, newest content only. */
  private async pumpCloud(): Promise<void> {
    if (this.cloudBusy || !this.cloud) return;
    if (!this.trusted) {
      // Safe in this browser; the cloud gets it after the next answer that can be relied on.
      if (!this.pendingDevice.size) this.setSave({ kind: 'saved', where: 'device', at: this.now() });
      this.retryReconcile();
      return;
    }
    this.cloudBusy = true;
    let current: string | undefined;
    try {
      while (this.cloudQueue.size) {
        current = this.cloudQueue.values().next().value as string;
        this.cloudQueue.delete(current);
        const doc = this.docs.get(current);
        if (!doc) continue;
        await this.cloud.putDoc(doc);
        this.synced[current] = doc.updatedAt;
        this.device.putItemNow('synced', this.synced);
      }
      current = undefined;
      while (this.cloudItems.size) {
        const key = this.cloudItems.values().next().value as string;
        this.cloudItems.delete(key);
        const stamped = this.device.getItemNow<Stamped<unknown>>(key);
        if (stamped) await this.cloud.putItem(key, stamped);
      }
      if (!this.pendingDevice.size) this.setSave({ kind: 'saved', where: 'cloud', at: this.now() });
    } catch {
      if (current) this.cloudQueue.add(current);
      // The change is safe in this browser; say so, and try the cloud again shortly.
      if (!this.pendingDevice.size) this.setSave({ kind: 'saved', where: 'device', at: this.now() });
      this.scheduleCloud(CLOUD_RETRY);
    } finally {
      this.cloudBusy = false;
    }
  }

  // ── Cloud ────────────────────────────────────────────────────────────────

  /** Start keeping documents in the cloud as well, and bring both sides up to date. */
  async connect(cloud: Backend): Promise<void> {
    this.cloud = cloud;
    await this.reconcile();
    if (this.saveState.kind === 'saved') this.setSave({ ...this.saveState });
  }

  /** Compare this browser's documents with the cloud's and settle every difference. */
  async reconcile(): Promise<void> {
    if (!this.cloud || this.reconciling) return;
    this.reconciling = true;
    try {
      const { docs: remote, confirmed } = await this.cloud.listDocs();
      if (confirmed) this.trusted = true;
      else this.retryReconcile();
      const remoteTombstones = (await this.cloud.getItem<Record<string, number>>('tombstones')) ?? {};
      await this.settleTombstones(remoteTombstones);

      let changed = false;
      const seen = new Set<string>();
      for (const theirs of remote) {
        if (this.tombstones[theirs.id]) continue;
        seen.add(theirs.id);
        const ours = this.docs.get(theirs.id);
        if (!ours) {
          this.adopt(theirs);
          changed = true;
        } else if (theirs.updatedAt === ours.updatedAt) {
          this.synced[theirs.id] = ours.updatedAt;
        } else {
          const known = this.synced[theirs.id];
          const bothChanged = known !== theirs.updatedAt && known !== ours.updatedAt;
          if (theirs.updatedAt > ours.updatedAt) {
            if (bothChanged) await this.keepCopy(ours, 'Copy from this device');
            this.adopt(theirs);
            changed = true;
            // Whoever shows this document must redraw it, or its next keystroke would bring the old text back.
            this.emit({ type: 'replaced', id: theirs.id });
          } else {
            if (bothChanged) await this.keepCopy(theirs, 'Copy from another device');
            this.cloudQueue.add(ours.id);
          }
        }
      }
      // Only a confirmed answer shows that the cloud lacks a document this browser has.
      if (confirmed) {
        for (const ours of this.docs.values()) if (!seen.has(ours.id)) this.cloudQueue.add(ours.id);
      }
      this.device.putItemNow('synced', this.synced);
      if (changed) this.emit({ type: 'docs' });
      if (this.cloudQueue.size) this.scheduleCloud(0);
    } catch {
      // Unreachable for now. This browser's copy stays in charge; the next attempt may succeed.
      this.retryReconcile();
    } finally {
      this.reconciling = false;
    }
  }

  private retryReconcile(): void {
    clearTimeout(this.reconcileTimer);
    this.reconcileTimer = setTimeout(() => void this.reconcile(), CLOUD_RETRY);
  }

  private adopt(record: DocRecord): void {
    this.docs.set(record.id, record);
    this.device.putDocNow(record);
    this.synced[record.id] = record.updatedAt;
    this.cloudQueue.delete(record.id);
  }

  private async settleTombstones(remote: Record<string, number>): Promise<void> {
    const cutoff = this.now() - TOMBSTONE_LIFE;
    const merged: Record<string, number> = {};
    for (const [id, at] of [...Object.entries(remote), ...Object.entries(this.tombstones)]) {
      if (at > cutoff) merged[id] = Math.max(at, merged[id] ?? 0);
    }
    let removed = false;
    for (const id of Object.keys(merged)) {
      if (this.docs.has(id)) {
        this.docs.delete(id);
        await this.device.deleteDoc(id);
        removed = true;
      }
      if (!(id in remote) && this.cloud) await this.cloud.deleteDoc(id).catch(() => undefined);
    }
    const sameAsRemote = Object.keys(merged).length === Object.keys(remote).length && Object.keys(merged).every((id) => id in remote);
    this.tombstones = merged;
    this.device.putItemNow('tombstones', merged);
    if (!sameAsRemote && this.cloud) await this.cloud.putItem('tombstones', merged).catch(() => undefined);
    if (removed) this.emit({ type: 'docs' });
  }

  // ── Named items ──────────────────────────────────────────────────────────

  /** Read a small named value from this browser. */
  readItem<T>(key: string): T | null {
    return this.device.getItemNow<Stamped<T>>(key)?.value ?? null;
  }

  writeItem(key: string, value: unknown): void {
    this.device.putItemNow(key, { at: this.now(), value } satisfies Stamped<unknown>);
    if (this.cloud) {
      this.cloudItems.add(key);
      this.scheduleCloud(CLOUD_DELAY);
    }
  }

  /**
   * Check the cloud for a newer copy of a named value than this browser holds, and
   * announce it with an `item` event. If this browser's copy is the newer one, send it.
   */
  async refreshItem(key: string): Promise<void> {
    if (!this.cloud) return;
    try {
      const theirs = await this.cloud.getItem<Stamped<unknown>>(key);
      const ours = this.device.getItemNow<Stamped<unknown>>(key);
      if (theirs && (!ours || theirs.at > ours.at)) {
        this.device.putItemNow(key, theirs);
        this.emit({ type: 'item', key });
      } else if (ours && (!theirs || ours.at > theirs.at)) {
        this.cloudItems.add(key);
        this.scheduleCloud(CLOUD_DELAY);
      }
    } catch {
      // Keep this browser's value.
    }
  }

  // ── Versions ─────────────────────────────────────────────────────────────

  private get versionStore(): Backend {
    return this.cloud ?? this.device;
  }

  async listVersions(docId: string): Promise<VersionHead[]> {
    const lists = await Promise.all(
      [this.device, this.cloud].map((store) => (store ? store.listVersions(docId).catch(() => []) : [])),
    );
    const byId = new Map<string, VersionHead>();
    for (const head of lists.flat()) byId.set(head.id, head);
    return [...byId.values()].sort((a, b) => b.savedAt - a.savedAt);
  }

  async getVersion(docId: string, id: string): Promise<VersionRecord | null> {
    for (const store of [this.cloud, this.device]) {
      const found = store ? await store.getVersion(docId, id).catch(() => null) : null;
      if (found) return found;
    }
    return null;
  }

  /** Keep a copy of a document as it stands. `named` copies are never pruned. */
  async saveVersion(docId: string, label: string, named: boolean): Promise<void> {
    const doc = this.docs.get(docId);
    if (doc) await this.keepCopy(doc, label, named);
  }

  async deleteVersion(docId: string, id: string): Promise<void> {
    await Promise.all([this.device, this.cloud].map((store) => store?.deleteVersion(docId, id).catch(() => undefined)));
  }

  private async keepCopy(doc: DocRecord, label: string, named = false): Promise<void> {
    const version: VersionRecord = {
      id: newId('v'),
      docId: doc.id,
      savedAt: this.now(),
      words: doc.words,
      label,
      named,
      title: doc.title,
      content: doc.content,
    };
    this.versionedAt.set(doc.id, version.savedAt);
    try {
      await this.versionStore.putVersion(version);
      await this.pruneVersions(doc.id);
    } catch {
      await this.device.putVersion(version);
    }
  }

  private async pruneVersions(docId: string): Promise<void> {
    const unnamed = (await this.versionStore.listVersions(docId)).filter((head) => !head.named);
    unnamed.sort((a, b) => a.savedAt - b.savedAt);
    for (const head of unnamed.slice(0, Math.max(0, unnamed.length - UNNAMED_VERSION_LIMIT))) {
      await this.versionStore.deleteVersion(docId, head.id);
    }
  }

  /**
   * Keep a version without being asked: the document as it stood before this
   * session's first change, then one every ten minutes of writing.
   */
  private async autoVersion(doc: DocRecord): Promise<void> {
    const last = this.versionedAt.get(doc.id);
    if (last === undefined) {
      const before = this.baseline.get(doc.id);
      this.versionedAt.set(doc.id, this.now());
      if (before && before.words > 0) await this.keepCopy(before, 'Before this session');
      return;
    }
    if (this.now() - last >= AUTO_VERSION_EVERY && doc.words > 0) await this.keepCopy(doc, 'Autosave');
  }
}
