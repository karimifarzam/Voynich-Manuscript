import { capability, hasRuntime } from '../platform/claude';

/** A file name that every system accepts, made from the document's title. */
export function fileName(title: string, extension: string): string {
  const base = title
    .normalize('NFKD')
    .replace(/[^\w\s-]/g, '')
    .trim()
    .replace(/\s+/g, '-')
    .slice(0, 60);
  return `${base || 'untitled'}.${extension}`;
}

export type SaveOutcome = 'saved' | 'declined' | 'unavailable';

/**
 * Hand a file to the reader. Inside Claude the host shows its own save step, which the
 * reader may decline; when the page is opened on its own, the browser's ordinary
 * download is used.
 */
export async function saveFile(filename: string, data: Blob): Promise<SaveOutcome> {
  const downloads = await capability('downloads', 4000);
  if (downloads) {
    try {
      await downloads.save({ filename, data });
      return 'saved';
    } catch {
      return 'declined';
    }
  }
  if (hasRuntime()) return 'unavailable';
  const address = URL.createObjectURL(data);
  const link = document.createElement('a');
  link.href = address;
  link.download = filename;
  document.body.append(link);
  link.click();
  link.remove();
  setTimeout(() => URL.revokeObjectURL(address), 10_000);
  return 'saved';
}
