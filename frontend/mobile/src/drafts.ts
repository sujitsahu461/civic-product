import { files } from './api/storage';
import type { NewComplaint } from './api/types';

/**
 * Offline drafts. A draft is only removed after the server confirms the complaint.
 * UNKNOWN means the request may or may not have reached the server (timeout or lost connection).
 * The backend has no duplicate-request protection yet, so an UNKNOWN draft is never resent automatically.
 */
export type DraftState = 'PENDING' | 'FAILED' | 'UNKNOWN';
export type Draft = { id: string; owner: string; state: DraftState; note: string; updatedAt: string; data: NewComplaint };

const FILE = 'civicsetu-drafts.json';

async function readAll(): Promise<Draft[]> {
  const raw = await files.read(FILE);
  if (raw === null) return [];
  const data = JSON.parse(raw);
  if (!Array.isArray(data) || !data.every(d =>
    d && typeof d.id === 'string' && typeof d.owner === 'string' &&
    typeof d.updatedAt === 'string' && ['UNKNOWN', 'FAILED', 'PENDING'].includes(d.state) &&
    typeof d.data?.title === 'string' && typeof d.data?.description === 'string'
  )) throw new Error('Cannot read saved drafts.');
  return data;
}

// Serialize the whole read/modify/write operation, including across account changes.
let pending = Promise.resolve();
function update(change: (all: Draft[]) => Draft[]) {
  const write = pending.then(async () => {
    const all = await readAll();
    await files.write(FILE, JSON.stringify(change(all)));
  });
  pending = write.catch(() => undefined);
  return write;
}

export async function listDrafts(owner: string): Promise<Draft[]> {
  await pending;
  return (await readAll()).filter((d) => d.owner === owner).sort((a, b) => b.updatedAt.localeCompare(a.updatedAt));
}

export async function saveDraft(owner: string, data: NewComplaint, state: DraftState, note: string, id?: string): Promise<Draft> {
  const draft: Draft = {
    id: id ?? `draft_${Date.now()}_${Math.random().toString(36).slice(2, 8)}`,
    owner, state, note, updatedAt: new Date().toISOString(), data,
  };
  await update(all => [...all.filter(d => d.owner !== owner || d.id !== draft.id), draft]);
  return draft;
}

export async function deleteDraft(owner: string, id: string): Promise<void> {
  await update(all => all.filter(d => d.owner !== owner || d.id !== id));
}
