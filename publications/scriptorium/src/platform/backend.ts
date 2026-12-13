import type { DocHead, DocRecord, VersionHead, VersionRecord } from '../domain/types';

/**
 * A place documents can be kept. Two exist: this browser (always there, instant) and
 * the page's cloud store (durable, follows the writer between devices). The
 * repository writes to both and decides which copy wins.
 */
export interface Backend {
  /**
   * Every document, with its body. `confirmed` is false when the answer may be an
   * older cached copy; such an answer is never used to decide that something is gone.
   */
  listDocs(): Promise<{ docs: DocRecord[]; confirmed: boolean }>;
  putDoc(record: DocRecord): Promise<void>;
  deleteDoc(id: string): Promise<void>;

  /** Small named values: settings, the conversation for a page, added references. */
  getItem<T>(key: string): Promise<T | null>;
  putItem(key: string, value: unknown): Promise<void>;
  deleteItem(key: string): Promise<void>;

  listVersions(docId: string): Promise<VersionHead[]>;
  getVersion(docId: string, id: string): Promise<VersionRecord | null>;
  putVersion(version: VersionRecord): Promise<void>;
  deleteVersion(docId: string, id: string): Promise<void>;
}

export function headOf(record: DocRecord): DocHead {
  const { content: _content, ...head } = record;
  return head;
}

export function versionHeadOf(version: VersionRecord): VersionHead {
  const { content: _content, title: _title, ...head } = version;
  return head;
}

/** Split a long string into pieces that each fit comfortably in one stored document. */
export function splitText(text: string, size: number): string[] {
  const parts: string[] = [];
  for (let at = 0; at < text.length; at += size) parts.push(text.slice(at, at + size));
  return parts.length ? parts : [''];
}
