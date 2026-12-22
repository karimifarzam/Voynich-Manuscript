import { capability } from './claude';
import { CloudBackend } from './cloudBackend';

/**
 * Open the writer's private space in the page's cloud store, or `null` when this view
 * has no store or no signed-in identity. Without one, documents stay in this browser.
 */
export async function openCloud(): Promise<CloudBackend | null> {
  const [db, user] = await Promise.all([capability('db'), capability('user')]);
  if (!db || !user) return null;
  const id = await user.id().catch(() => null);
  return id ? new CloudBackend(db, id) : null;
}
