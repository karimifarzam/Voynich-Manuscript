import type { DocRecord, VersionHead, VersionRecord } from '../domain/types';
import { type Backend, versionHeadOf } from './backend';

const PREFIX = 'scriptorium/v1/';
/** Versions kept per document in this browser, where space is tight. */
const DEVICE_VERSION_LIMIT = 12;

/** A Storage that forgets everything, for browsers that refuse localStorage. */
function memoryStorage(): Storage {
  const map = new Map<string, string>();
  return {
    get length() {
      return map.size;
    },
    clear: () => map.clear(),
    getItem: (key) => map.get(key) ?? null,
    key: (index) => [...map.keys()][index] ?? null,
    removeItem: (key) => void map.delete(key),
    setItem: (key, value) => void map.set(key, value),
  };
}

function openStorage(): { storage: Storage; durable: boolean } {
  try {
    const storage = window.localStorage;
    storage.setItem(PREFIX + 'probe', '1');
    storage.removeItem(PREFIX + 'probe');
    return { storage, durable: true };
  } catch {
    return { storage: memoryStorage(), durable: false };
  }
}

/** Documents kept in this browser's localStorage. Every call completes synchronously. */
export class DeviceBackend implements Backend {
  private storage: Storage;
  /** False when the browser gave no lasting storage and this keeps things only until reload. */
  readonly durable: boolean;

  constructor(storage?: Storage) {
    if (storage) {
      this.storage = storage;
      this.durable = true;
    } else {
      const opened = openStorage();
      this.storage = opened.storage;
      this.durable = opened.durable;
    }
  }

  private read<T>(key: string): T | null {
    try {
      const raw = this.storage.getItem(PREFIX + key);
      return raw === null ? null : (JSON.parse(raw) as T);
    } catch {
      return null;
    }
  }

  /** Write a value; when the browser is out of room, drop old versions and try once more. */
  private write(key: string, value: unknown): void {
    const raw = JSON.stringify(value);
    try {
      this.storage.setItem(PREFIX + key, raw);
    } catch {
      this.dropOldVersions();
      this.storage.setItem(PREFIX + key, raw);
    }
  }

  private dropOldVersions(): void {
    for (const key of this.keys('version/')) this.storage.removeItem(PREFIX + key);
    for (const key of this.keys('versions/')) this.storage.removeItem(PREFIX + key);
  }

  private keys(prefix: string): string[] {
    const found: string[] = [];
    for (let i = 0; i < this.storage.length; i++) {
      const key = this.storage.key(i);
      if (key?.startsWith(PREFIX + prefix)) found.push(key.slice(PREFIX.length));
    }
    return found;
  }

  listDocsNow(): DocRecord[] {
    return this.keys('doc/')
      .map((key) => this.read<DocRecord>(key))
      .filter((doc): doc is DocRecord => Boolean(doc?.id));
  }

  putDocNow(record: DocRecord): void {
    this.write('doc/' + record.id, record);
  }

  getItemNow<T>(key: string): T | null {
    return this.read<T>('item/' + key);
  }

  putItemNow(key: string, value: unknown): void {
    this.write('item/' + key, value);
  }

  async listDocs() {
    return { docs: this.listDocsNow(), confirmed: true };
  }

  async putDoc(record: DocRecord) {
    this.putDocNow(record);
  }

  async deleteDoc(id: string) {
    this.storage.removeItem(PREFIX + 'doc/' + id);
    for (const version of await this.listVersions(id)) await this.deleteVersion(id, version.id);
    this.storage.removeItem(PREFIX + 'versions/' + id);
  }

  async getItem<T>(key: string) {
    return this.getItemNow<T>(key);
  }

  async putItem(key: string, value: unknown) {
    this.putItemNow(key, value);
  }

  async deleteItem(key: string) {
    this.storage.removeItem(PREFIX + 'item/' + key);
  }

  async listVersions(docId: string) {
    return this.read<VersionHead[]>('versions/' + docId) ?? [];
  }

  async getVersion(docId: string, id: string) {
    return this.read<VersionRecord>(`version/${docId}/${id}`);
  }

  async putVersion(version: VersionRecord) {
    const heads = (await this.listVersions(version.docId)).filter((head) => head.id !== version.id);
    heads.push(versionHeadOf(version));
    heads.sort((a, b) => a.savedAt - b.savedAt);
    while (heads.length > DEVICE_VERSION_LIMIT) {
      const oldest = heads.findIndex((head) => !head.named);
      const [removed] = heads.splice(oldest === -1 ? 0 : oldest, 1);
      this.storage.removeItem(PREFIX + `version/${version.docId}/${removed.id}`);
    }
    try {
      this.write(`version/${version.docId}/${version.id}`, version);
      this.write('versions/' + version.docId, heads);
    } catch {
      // A version is a convenience. Running out of room must never block the draft itself.
    }
  }

  async deleteVersion(docId: string, id: string) {
    this.storage.removeItem(PREFIX + `version/${docId}/${id}`);
    const heads = (await this.listVersions(docId)).filter((head) => head.id !== id);
    this.write('versions/' + docId, heads);
  }
}
