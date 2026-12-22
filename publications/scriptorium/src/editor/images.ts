import type { Editor } from '@tiptap/core';
import { capability } from '../platform/claude';

const MAX_EDGE = 1400;

/** Shrink a picture to a sensible size for a page and return it as a JPEG data address. */
async function downscale(file: Blob): Promise<string> {
  const bitmap = await createImageBitmap(file);
  const scale = Math.min(1, MAX_EDGE / Math.max(bitmap.width, bitmap.height));
  const canvas = document.createElement('canvas');
  canvas.width = Math.round(bitmap.width * scale);
  canvas.height = Math.round(bitmap.height * scale);
  canvas.getContext('2d')?.drawImage(bitmap, 0, 0, canvas.width, canvas.height);
  bitmap.close();
  return canvas.toDataURL('image/jpeg', 0.84);
}

/**
 * Put a picture into the document at the cursor. Where the page can store files, the
 * picture is uploaded and the document keeps only its address; otherwise a reduced
 * copy is kept inside the document itself.
 */
export async function insertImageFile(editor: Editor, file: File, at?: number): Promise<void> {
  if (!/^image\/(png|jpeg|gif|webp)$/.test(file.type)) throw new Error('Use a PNG, JPEG, GIF or WebP picture.');
  let src: string;
  const assets = await capability('assets', 1500);
  if (assets) {
    try {
      src = `/_blob/${(await assets.upload(file)).id}`;
    } catch {
      src = await downscale(file);
    }
  } else {
    src = await downscale(file);
  }
  const node = { type: 'image', attrs: { src, alt: file.name.replace(/\.[^.]+$/, '') } };
  if (at === undefined) editor.chain().focus().insertContent(node).run();
  else editor.chain().focus().insertContentAt(at, node).run();
}

/** The picture files in a paste or drop, if any. */
export function imageFiles(data: DataTransfer | null): File[] {
  return [...(data?.files ?? [])].filter((file) => file.type.startsWith('image/'));
}
