import type { DocRecord, VersionHead, VersionRecord } from '../domain/types';
import { type Backend, splitText } from './backend';
import type { Db, DbSnapshot } from './claude';

/**
 * Characters per stored piece. A stored document may hold 256 KiB once serialized,
 * and one character can take three bytes, so 60,000 characters always fit.
 */
const PART_SIZE = 60_000;

type Fields = Record<string, unknown>;

/**
 * Documents kept in the page's cloud store, under the signed-in writer's private
 * subtree (`data/users/<id>/…`), which nobody else can read, the page's owner included.
 *
 * Layout, all below `data/users/<id>/desk`:
 *   docs/<docId>                      head fields, and the body when it is short
 *   docs/<docId>/parts/<n>            the body in pieces when it is long
 *   docs/<docId>/versions/<verId>     saved copies, same shape (parts below each)
 *   items/<key>                       small named values, same shape
 */
export class CloudBackend implements Backend {
  constructor(
    private db: Db,
    private userId: string,
  ) {}

  private get root(): string {
    return `data/users/${this.userId}/desk`;
  }

  // Every address is written out in full and handed to `db.doc` or `db.collection`,
  // the two calls the store documents. A document sits at an even number of segments.
  private docPath(id: string): string {
    return `${this.root}/docs/${id}`;
  }

  private itemPath(key: string): string {
    return `${this.root}/items/${key.replace(/[^A-Za-z0-9_-]/g, '_')}`;
  }

  private versionPath(docId: string, id: string): string {
    return `${this.docPath(docId)}/versions/${id}`;
  }

  private async deleteParts(path: string): Promise<void> {
    for (const part of (await this.db.collection(`${path}/parts`).get()).docs) {
      await this.db.doc(`${path}/parts/${part.id}`).delete();
    }
  }

  /** Store `fields` at `path` with `body` beside them, in pieces when it is long. */
  private async writeBody(path: string, fields: Fields, body: string): Promise<void> {
    const ref = this.db.doc(path);
    const stamp = `${Date.now().toString(36)}${Math.random().toString(36).slice(2, 6)}`;
    if (body.length <= PART_SIZE) {
      await ref.set({ ...fields, body, parts: 0, stamp });
      return;
    }
    const pieces = splitText(body, PART_SIZE);
    // Pieces first, head last: a reader sees the old document until the new one is whole.
    for (let index = 0; index < pieces.length; index++) {
      await this.db.doc(`${path}/parts/${index}`).set({ index, stamp, text: pieces[index] });
    }
    await ref.set({ ...fields, parts: pieces.length, stamp });
  }

  /** Read the body stored with `snapshot`, or `null` when its pieces are not all there. */
  private async readBody(path: string, snapshot: DbSnapshot): Promise<string | null> {
    const data = snapshot.data() ?? {};
    const count = Number(data.parts ?? 0);
    if (!count) return typeof data.body === 'string' ? data.body : null;
    const found = await this.db.collection(`${path}/parts`).get();
    const pieces = found.docs
      .map((doc) => doc.data() ?? {})
      .filter((part) => part.stamp === data.stamp)
      .sort((a, b) => Number(a.index) - Number(b.index));
    if (pieces.length !== count) return null;
    return pieces.map((part) => String(part.text ?? '')).join('');
  }

  private async toRecord(path: string, snapshot: DbSnapshot): Promise<DocRecord | null> {
    const data = snapshot.data();
    if (!snapshot.exists || !data) return null;
    const body = await this.readBody(path, snapshot);
    if (body === null) return null;
    try {
      return {
        id: snapshot.id,
        title: String(data.title ?? ''),
        createdAt: Number(data.createdAt ?? 0),
        updatedAt: Number(data.updatedAt ?? 0),
        words: Number(data.words ?? 0),
        ...(data.trashedAt ? { trashedAt: Number(data.trashedAt) } : {}),
        content: JSON.parse(body),
      };
    } catch {
      return null;
    }
  }

  async listDocs() {
    const found = await this.db.collection(`${this.root}/docs`).get();
    const docs: DocRecord[] = [];
    let complete = true;
    for (const snapshot of found.docs) {
      const record = await this.toRecord(this.docPath(snapshot.id), snapshot);
      if (record) docs.push(record);
      else complete = false;
    }
    return { docs, confirmed: complete && !found.metadata.fromCache };
  }

  async putDoc(record: DocRecord) {
    const { content, id, ...head } = record;
    await this.writeBody(this.docPath(id), head, JSON.stringify(content));
  }

  async deleteDoc(id: string) {
    const path = this.docPath(id);
    // Nested documents outlive their parent, so remove them by hand.
    for (const version of await this.listVersions(id)) await this.deleteVersion(id, version.id);
    await this.deleteParts(path);
    await this.db.doc(path).delete();
  }

  async getItem<T>(key: string) {
    const path = this.itemPath(key);
    const snapshot = await this.db.doc(path).get();
    if (!snapshot.exists) return null;
    const body = await this.readBody(path, snapshot);
    if (body === null) return null;
    try {
      return JSON.parse(body) as T;
    } catch {
      return null;
    }
  }

  async putItem(key: string, value: unknown) {
    await this.writeBody(this.itemPath(key), { updatedAt: Date.now() }, JSON.stringify(value));
  }

  async deleteItem(key: string) {
    await this.db.doc(this.itemPath(key)).delete();
  }

  async listVersions(docId: string): Promise<VersionHead[]> {
    const found = await this.db.collection(`${this.docPath(docId)}/versions`).get();
    return found.docs
      .map((snapshot) => {
        const data = snapshot.data() ?? {};
        return {
          id: snapshot.id,
          docId,
          savedAt: Number(data.savedAt ?? 0),
          words: Number(data.words ?? 0),
          label: String(data.label ?? ''),
          named: Boolean(data.named),
        };
      })
      .sort((a, b) => a.savedAt - b.savedAt);
  }

  async getVersion(docId: string, id: string): Promise<VersionRecord | null> {
    const path = this.versionPath(docId, id);
    const snapshot = await this.db.doc(path).get();
    const data = snapshot.data();
    if (!snapshot.exists || !data) return null;
    const body = await this.readBody(path, snapshot);
    if (body === null) return null;
    try {
      return {
        id,
        docId,
        savedAt: Number(data.savedAt ?? 0),
        words: Number(data.words ?? 0),
        label: String(data.label ?? ''),
        named: Boolean(data.named),
        title: String(data.title ?? ''),
        content: JSON.parse(body),
      };
    } catch {
      return null;
    }
  }

  async putVersion(version: VersionRecord) {
    const { content, id, docId, ...head } = version;
    await this.writeBody(this.versionPath(docId, id), head, JSON.stringify(content));
  }

  async deleteVersion(docId: string, id: string) {
    const path = this.versionPath(docId, id);
    await this.deleteParts(path);
    await this.db.doc(path).delete();
  }
}
