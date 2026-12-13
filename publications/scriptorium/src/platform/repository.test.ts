import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import type { DocRecord, VersionHead, VersionRecord } from '../domain/types';
import { type Backend, versionHeadOf } from './backend';
import { DeviceBackend } from './deviceBackend';
import { Repository } from './repository';

/** A browser's storage, held in memory. */
class MemoryStorage implements Storage {
  private map = new Map<string, string>();
  get length() {
    return this.map.size;
  }
  clear() {
    this.map.clear();
  }
  getItem(key: string) {
    return this.map.get(key) ?? null;
  }
  key(index: number) {
    return [...this.map.keys()][index] ?? null;
  }
  removeItem(key: string) {
    this.map.delete(key);
  }
  setItem(key: string, value: string) {
    this.map.set(key, value);
  }
}

/** The cloud store, held in memory, with switches for the ways the real one can misbehave. */
class FakeCloud implements Backend {
  docs = new Map<string, DocRecord>();
  items = new Map<string, unknown>();
  versions = new Map<string, VersionRecord>();
  confirmed = true;
  failWrites = 0;
  writes = 0;

  async listDocs() {
    return { docs: structuredClone([...this.docs.values()]), confirmed: this.confirmed };
  }
  async putDoc(record: DocRecord) {
    if (this.failWrites > 0) {
      this.failWrites--;
      throw new Error('offline');
    }
    this.writes++;
    this.docs.set(record.id, structuredClone(record));
  }
  async deleteDoc(id: string) {
    this.docs.delete(id);
  }
  async getItem<T>(key: string) {
    return (this.items.get(key) as T | undefined) ?? null;
  }
  async putItem(key: string, value: unknown) {
    this.items.set(key, structuredClone(value));
  }
  async deleteItem(key: string) {
    this.items.delete(key);
  }
  async listVersions(docId: string): Promise<VersionHead[]> {
    return [...this.versions.values()].filter((version) => version.docId === docId).map(versionHeadOf);
  }
  async getVersion(_docId: string, id: string) {
    return this.versions.get(id) ?? null;
  }
  async putVersion(version: VersionRecord) {
    this.versions.set(version.id, structuredClone(version));
  }
  async deleteVersion(_docId: string, id: string) {
    this.versions.delete(id);
  }
}

function page(id: string, title: string, updatedAt: number): DocRecord {
  return { id, title, createdAt: 1, updatedAt, words: 2, content: { type: 'doc', content: [{ type: 'paragraph', content: [{ type: 'text', text: title }] }] } };
}

let clock = 1_000_000;
const now = () => clock;

/** One browser: its own storage, and a repository over it. */
function browser(storage = new MemoryStorage()) {
  return { storage, repository: new Repository(new DeviceBackend(storage), now) };
}

beforeEach(() => {
  vi.useFakeTimers();
  clock = 1_000_000;
});

afterEach(() => {
  vi.useRealTimers();
});

describe('saving', () => {
  it('writes a change to this browser, then to the cloud', async () => {
    const cloud = new FakeCloud();
    const { storage, repository } = browser();
    await repository.connect(cloud);

    repository.save(page('a', 'First', clock));
    expect(repository.saveState.kind).toBe('saving');
    await vi.advanceTimersByTimeAsync(500);
    expect(new Repository(new DeviceBackend(storage), now).get('a')?.title).toBe('First');
    expect(cloud.docs.has('a')).toBe(false);

    await vi.advanceTimersByTimeAsync(2000);
    expect(cloud.docs.get('a')?.title).toBe('First');
    expect(repository.saveState).toMatchObject({ kind: 'saved', where: 'cloud' });
  });

  it('keeps the change in this browser when the cloud fails, and sends it later', async () => {
    const cloud = new FakeCloud();
    const { repository } = browser();
    await repository.connect(cloud);
    cloud.failWrites = 1;

    repository.save(page('a', 'First', clock));
    await vi.advanceTimersByTimeAsync(2500);
    expect(repository.saveState).toMatchObject({ kind: 'saved', where: 'device' });
    expect(cloud.docs.has('a')).toBe(false);

    await vi.advanceTimersByTimeAsync(25_000);
    expect(cloud.docs.get('a')?.title).toBe('First');
    expect(repository.saveState).toMatchObject({ kind: 'saved', where: 'cloud' });
  });

  it('sends only the latest text when typing outruns the cloud', async () => {
    const cloud = new FakeCloud();
    const { repository } = browser();
    await repository.connect(cloud);
    for (let i = 1; i <= 5; i++) {
      clock += 100;
      repository.save(page('a', `Draft ${i}`, clock));
      await vi.advanceTimersByTimeAsync(100);
    }
    await vi.advanceTimersByTimeAsync(3000);
    expect(cloud.docs.get('a')?.title).toBe('Draft 5');
    expect(cloud.writes).toBeLessThanOrEqual(2);
  });
});

describe('two devices', () => {
  it('sends up a page written before the cloud was reachable', async () => {
    const cloud = new FakeCloud();
    const { repository } = browser();
    repository.save(page('a', 'Written offline', clock));
    await vi.advanceTimersByTimeAsync(500);

    await repository.connect(cloud);
    await vi.advanceTimersByTimeAsync(100);
    expect(cloud.docs.get('a')?.title).toBe('Written offline');
  });

  it('opens a page on a device that has never seen it', async () => {
    const cloud = new FakeCloud();
    cloud.docs.set('a', page('a', 'From the other device', clock));
    const { repository } = browser();
    await repository.connect(cloud);
    expect(repository.list().map((head) => head.title)).toEqual(['From the other device']);
  });

  it('takes the newer copy from the cloud and says so', async () => {
    const cloud = new FakeCloud();
    const { repository } = browser();
    await repository.connect(cloud);
    repository.save(page('a', 'Old', clock));
    await vi.advanceTimersByTimeAsync(3000);

    cloud.docs.set('a', page('a', 'Edited elsewhere', clock + 5000));
    const events: string[] = [];
    repository.subscribe((event) => events.push(event.type));
    await repository.reconcile();
    expect(repository.get('a')?.title).toBe('Edited elsewhere');
    expect(events).toContain('replaced');
    // Nothing was lost on either side, so no spare copy is made.
    expect(await repository.listVersions('a')).toHaveLength(0);
  });

  it('keeps the losing copy as a version when both devices changed the page', async () => {
    const cloud = new FakeCloud();
    const { repository } = browser();
    await repository.connect(cloud);
    repository.save(page('a', 'Shared start', clock));
    await vi.advanceTimersByTimeAsync(3000);

    // This device edits while it cannot reach the cloud; the other device edits later.
    cloud.failWrites = 99;
    clock += 1000;
    repository.save(page('a', 'Mine', clock));
    await vi.advanceTimersByTimeAsync(600);
    cloud.docs.set('a', page('a', 'Theirs', clock + 1000));

    await repository.reconcile();
    expect(repository.get('a')?.title).toBe('Theirs');
    const versions = await repository.listVersions('a');
    const kept = versions.find((version) => version.label === 'Copy from this device');
    expect(kept).toBeTruthy();
    expect((await repository.getVersion('a', kept?.id ?? ''))?.title).toBe('Mine');
  });

  it('does not push or drop anything on an answer that may be stale', async () => {
    const cloud = new FakeCloud();
    cloud.confirmed = false;
    const { repository } = browser();
    repository.save(page('a', 'Only here', clock));
    await vi.advanceTimersByTimeAsync(500);

    await repository.connect(cloud);
    await vi.advanceTimersByTimeAsync(5000);
    expect(repository.get('a')?.title).toBe('Only here');
    expect(cloud.docs.size).toBe(0);
    expect(repository.saveState).toMatchObject({ kind: 'saved', where: 'device' });

    // Once the cloud answers for certain, the page goes up.
    cloud.confirmed = true;
    await vi.advanceTimersByTimeAsync(25_000);
    expect(cloud.docs.get('a')?.title).toBe('Only here');
  });

  it('keeps a page deleted for good from coming back from another device', async () => {
    const cloud = new FakeCloud();
    const first = browser();
    const second = browser();
    await first.repository.connect(cloud);
    first.repository.save(page('a', 'Doomed', clock));
    await vi.advanceTimersByTimeAsync(3000);
    await second.repository.connect(cloud);
    expect(second.repository.get('a')).toBeTruthy();

    await first.repository.purge('a');
    expect(cloud.docs.has('a')).toBe(false);

    await second.repository.reconcile();
    await vi.advanceTimersByTimeAsync(3000);
    expect(second.repository.get('a')).toBeUndefined();
    expect(cloud.docs.has('a')).toBe(false);
  });
});

describe('trash', () => {
  it('moves a page out of the list and back', async () => {
    const { repository } = browser();
    repository.save(page('a', 'Keep me', clock));
    repository.trash('a');
    expect(repository.list()).toHaveLength(0);
    expect(repository.trashed().map((head) => head.title)).toEqual(['Keep me']);
    repository.restore('a');
    expect(repository.list().map((head) => head.title)).toEqual(['Keep me']);
    expect(repository.trashed()).toHaveLength(0);
  });
});
