/**
 * The one place that touches `window.claude`, the runtime a published page gets from
 * its host. Everything else asks this module for a capability and receives either a
 * working object or `null`, so every feature is built to run without it.
 *
 * Shapes follow runtime contract 0.2.x and declare only the members this app uses.
 */

export interface SampleMessage {
  role: 'user' | 'assistant';
  content: string;
}

export type ModelTier = 'quick' | 'default' | 'complex';

export interface SampleOptions {
  onText?: (update: { text: string; delta: string }) => void;
  signal?: AbortSignal;
  modelTier?: ModelTier;
  cache?: boolean;
}

export interface SampleResult {
  text: string;
  truncated: boolean;
}

export interface SampleError {
  code: string;
  message: string;
  text?: string;
  reason?: string;
}

export type Sample = (input: string | SampleMessage[], options?: SampleOptions) => Promise<SampleResult>;

export interface DbSnapshot {
  id: string;
  exists: boolean;
  data(): Record<string, unknown> | undefined;
  metadata: { fromCache: boolean; hasPendingWrites: boolean };
}

export interface DbQuerySnapshot {
  docs: DbSnapshot[];
  metadata: { fromCache: boolean; hasPendingWrites: boolean };
}

export interface DbDocRef {
  get(): Promise<DbSnapshot>;
  /** Replaces the whole document. */
  set(data: Record<string, unknown>): Promise<void>;
  delete(): Promise<void>;
}

export interface DbCollectionRef {
  get(): Promise<DbQuerySnapshot>;
}

export interface Db {
  doc(path: string): DbDocRef;
  collection(path: string): DbCollectionRef;
}

export interface User {
  id(): Promise<string | null>;
}

export interface Downloads {
  /** Resolves when the file was handed over; rejects when the viewer declines or the host refuses. */
  save(request: { filename: string; data: string | Blob | ArrayBuffer }): Promise<unknown>;
}

export interface Assets {
  upload(blob: Blob, options?: { type?: string }): Promise<{ id: string; url: string }>;
}

interface CapabilityMap {
  sample: Sample;
  db: Db;
  user: User;
  downloads: Downloads;
  assets: Assets;
}

interface ClaudeRuntime {
  use<K extends keyof CapabilityMap>(name: K): Promise<CapabilityMap[K] | null>;
  hot?: {
    snapshot?(take: () => unknown): void;
  };
}

declare global {
  interface Window {
    claude?: ClaudeRuntime;
  }
}

/**
 * Resolve a capability, or `null` when this view cannot run it. `use()` may take a
 * minute to answer `null` when no host is listening, so callers that must not wait
 * pass a time limit; the capability can still be picked up later by asking again.
 */
export function capability<K extends keyof CapabilityMap>(
  name: K,
  timeoutMs?: number,
): Promise<CapabilityMap[K] | null> {
  const runtime = typeof window === 'undefined' ? undefined : window.claude;
  if (!runtime?.use) return Promise.resolve(null);
  const asked = runtime.use(name).catch(() => null);
  if (!timeoutMs) return asked;
  return Promise.race([asked, new Promise<null>((done) => setTimeout(() => done(null), timeoutMs))]);
}

/** True when the page runs inside a host that offers capabilities at all. */
export function hasRuntime(): boolean {
  return typeof window !== 'undefined' && Boolean(window.claude?.use);
}
